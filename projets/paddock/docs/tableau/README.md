# Centre de commande F1

> Ce module fait partie de [Paddock](../../README.md), le hub F1 de ce portfolio. Il est né comme un projet séparé, puis a rejoint le hub. Les chemins cités partent de la racine de Paddock (`projets/paddock/`).

Un tableau de bord qui rejoue quatre Grands Prix 2025 tour par tour : positions, écarts, météo, pneus et enseignements de stratégie. Chaque chiffre s'affiche avec son incertitude, et le tableau de bord dit quand les données ne suffisent pas.

## Pourquoi ce projet

Dans les projets [Moteur de stratégie F1](../strategie/README.md) et [Risque d'undercut F1](../undercut/README.md), j'ai construit des modèles : dégradation des pneus, simulateur 1 contre 2 arrêts, Monte Carlo d'un undercut. Leurs résultats tiennent dans des CSV et quelques graphiques fixes. Il me manquait l'étape où quelqu'un s'en sert pour lire une course : passer d'un tour à l'autre, comparer deux pilotes, voir si la météo bouge le rythme.

Je voulais aussi un vrai pipeline ETL, avec ce que ça demande : des sources qui ne s'alignent pas d'elles-mêmes (une mesure météo par minute, des tours d'environ 90 secondes), des trous, des contrôles de cohérence. Et je voulais tenir une règle que j'applique dans mon métier : pas de conclusion sans les chiffres qui la fondent. Si les données sont trop minces, l'outil doit le dire au lieu de recommander quelque chose.

**C'est un rejeu, pas du temps réel.** OpenF1 donne les données historiques gratuitement et sans compte, mais le direct demande un abonnement payant (formule Sponsor, 9,90 € par mois à la date du projet). Je n'ai pas cherché à simuler un faux direct : le curseur « tour courant » arrête les vues à un tour donné, mais les modèles sont estimés sur toute la course.

## Ce que j'ai fait

**Ce qui vient du Moteur de stratégie F1 et du Risque d'undercut F1.** Je réutilise leur code tel quel :
- du moteur de stratégie (`paddock.strategie`, dont le socle commun `paddock.socle` est issu) : le client OpenF1 avec cache, l'ingestion complète d'une course, le nettoyage des tours (safety cars, trafic, tours aberrants), la correction carburant, le schéma SQL, le modèle de dégradation et le simulateur 1 contre 2 arrêts ;
- du projet Risque d'undercut F1 (`paddock.undercut`) : le filtre des relais incohérents, l'estimation des paramètres d'un circuit et le simulateur d'undercut.

Le tableau de bord lit la base Paddock et propose toutes les courses chargées, saison par saison. Chaque page travaille sur une copie en mémoire de la seule course affichée : le code repris des autres modules suppose une course par circuit, il tourne donc sans modification. Il lit aussi deux CSV versionnés du projet Risque d'undercut F1 (`docs/undercut/results/season_parameters.csv` et `neutralised_pit_losses.csv`), qui contiennent les taux de safety car et le coût de l'air sale estimés sur les 24 courses de 2025. Quatre courses ne suffiraient pas à les estimer.

**Les données.** Le tableau rejoue n'importe quelle course chargée. Les résultats de cette page portent sur quatre courses de 2025, choisies pour leurs conditions :
- Bahreïn (Sakhir), Hongrie (Hungaroring) et Italie (Monza), déjà étudiées dans le moteur de stratégie, ce qui permet de vérifier que je retrouve les mêmes pentes ;
- Grande-Bretagne (Silverstone), une course sous la pluie, pour voir comment l'outil réagit quand les modèles ne tiennent plus.

Elles représentent 4 301 tours, dont 1 959 propres, 593 mesures météo et environ 24 800 points de télémétrie. Les endpoints OpenF1 utilisés sont `sessions`, `drivers`, `laps`, `stints`, `pit`, `race_control`, `intervals`, `car_data` (moteur de stratégie), plus `weather` et `session_result`. Cela fait 112 réponses et 22 Mo en cache. OpenF1 n'a pas d'endpoint d'état de la piste : je le reconstruis à partir des messages de la direction de course (code du moteur de stratégie) et de la température de piste.

**L'ETL** (`python -m paddock charger`, qui fait ces étapes pour chaque course chargée dans Paddock) :

```
OpenF1 ──► extraction ──► transformation ──► chargement (SQLite)
           (cache disque)

1. Code du moteur de stratégie : tours, relais, arrêts, direction de course, pilotes,
   télémétrie du tour le plus rapide, nettoyage des tours
                                      ──► sessions, drivers, laps, stints,
                                          pit_stops, race_control, telemetry
2. Météo et classement officiel (weather, session_result)
3. Transformation propre au centre de commande (transform.py) :
   - validation de la météo (doublons, valeurs hors plage physique)
   - correction des heures de début de tour isolément fausses
   - fin de chaque tour = début du tour suivant, sinon début + durée
   - position et écart au leader recalculés aux passages sur la ligne
   - météo rattachée au milieu de chaque tour
   - contrôles de cohérence
                                      ──► weather, results, lap_conditions,
                                          etl_checks (sql/schema.sql)
```

Le rattachement de la météo suit trois cas, et chaque tour garde l'étiquette du cas qui s'applique :
- `measured` : une mesure à moins de 90 s du milieu du tour ;
- `interpolated` : pas de mesure assez proche, mais deux voisines espacées de 5 minutes au plus, entre lesquelles j'interpole linéairement ;
- `missing` : sinon, la valeur reste vide, sans extrapolation.

Un tour compte comme pluvieux si une mesure prise pendant ce tour signale de la pluie.

Avant de calculer positions et écarts, je contrôle chaque heure de début de tour. Elle doit tomber à la fois sur le début du tour précédent plus sa durée, et sur le début du tour suivant moins la durée du tour. Quand ces deux estimations s'accordent à 2 s près mais que l'heure publiée s'écarte des deux, c'est elle qui est fausse : je la remplace et je marque le tour (`timing_repaired`). La table `laps` du moteur de stratégie reste brute. Les tables ont des clés primaires et étrangères vers les tables du moteur de stratégie, et des contraintes `CHECK` sur les plages physiques et les états autorisés.

Les contrôles de cohérence, affichés sur une page du tableau de bord :
- heures de début de tour corrigées ;
- couverture météo des tours ;
- part de météo interpolée ;
- valeurs hors plage ;
- tours annoncés par le classement mais absents ;
- durée du tour comparée à l'écart entre deux passages sur la ligne ;
- classement recalculé comparé au classement officiel ;
- part de tours propres.

**Ce que « lap delta » veut dire ici.** J'ai retenu quatre calculs, du moins au plus coûteux en données :

| Calcul | Définition | Données |
|---|---|---|
| A. Écart au leader | heure de passage du pilote à la fin du tour n moins celle du leader | tours seulement |
| B. Duel | différence de temps au tour entre A et B, son cumul, et l'écart réel sur la ligne | tours seulement |
| C. Écart à une référence | temps corrigé du carburant moins le temps prédit par le modèle de dégradation du moteur de stratégie | tours seulement |
| D. Delta le long du tour | temps cumulé en fonction de la position dans le tour, sur le tour le plus rapide de chacun | télémétrie, limitée au tour le plus rapide de chaque pilote |

Pour D, la distance OpenF1 est intégrée depuis la vitesse et sort de 1 à 1,5 % trop courte, différemment selon le tour. Je la ramène en pourcentage du tour avant de comparer. C'est une lecture descriptive : les deux tours n'ont pas les mêmes pneus ni lieu au même moment de la course.

**Le modèle d'analyse** (`analysis.py`, `strategy.py`) :
- dégradation par gomme avec les modèles A et B du moteur de stratégie, plus une pente par relais (régression dans le relais, intervalle de Student), affichée seulement à partir de 8 tours propres ;
- lien entre température de piste et rythme : le modèle du moteur de stratégie auquel j'ajoute la température, puis la même chose avec un terme en numéro de tour. Le résultat n'est déclaré concluant que si la température varie d'au moins 2 °C, si sa corrélation avec le numéro de tour reste sous 0,7, et si les deux intervalles excluent 0 avec le même signe ;
- fenêtre d'arrêt : le simulateur du moteur de stratégie, relancé sur 1 000 tirages des paramètres de la régression. La fenêtre est l'intervalle à 80 % des premiers arrêts optimaux ;
- undercut : le simulateur d'undercut, appliqué aux écarts réellement observés entre deux pilotes dans la fenêtre d'arrêt habituelle du circuit.

**La règle des enseignements.** Une phrase d'enseignement est construite avec ses chiffres : effectifs, intervalle, nombre de tirages. Elle n'apparaît que si les seuils sont tenus :
- 30 tours propres et 3 relais par gomme, comme dans le moteur de stratégie ;
- 5 arrêts mesurés ;
- une régression identifiable ;
- un écart de 0 à 3 s pour l'undercut, le domaine validé dans le simulateur d'undercut.

Sinon, la page affiche « Données insuffisantes » avec la raison. Un tour d'arrêt n'est désigné comme meilleur que s'il dépasse le suivant à la fois de plus que le bruit Monte Carlo et d'au moins 5 points. Une pente de dégradation négative et significative bloque le simulateur : elle signale une piste qui sèche, pas un pneu qui rajeunit.

## Ce que ça donne

Le tableau de bord a six pages. La course et le tour courant se choisissent dans la barre latérale.

| Page | Ce qu'elle montre |
|---|---|
| Vue d'ensemble | la course en bref (vainqueur, écart du 2e, stratégie du vainqueur, neutralisations), carte du circuit colorée par la vitesse, classement au tour courant, positions et écart au leader tour par tour, safety cars et VSC |
| Rythme et pneus | relais de chaque pilote, rythme sur tours propres, pentes de dégradation par gomme et par relais avec IC 95 % |
| Météo et piste | air, piste, humidité, vent et pluie, puis l'effet de la température de piste sur le rythme et son verdict |
| Duel | écart sur la ligne et cumul des écarts au tour, écart de rythme moyen sur tours propres, delta le long du tour le plus rapide |
| Stratégie | 1 ou 2 arrêts et fenêtre du premier arrêt (moteur de stratégie), probabilité de réussite d'un undercut par tour (simulateur d'undercut) |
| Qualité des données | contrôles de l'ETL, motifs d'exclusion des tours, source de la météo |

Ces captures datent d'avant le style commun de Paddock (3 décembre 2026). Les gommes y ont encore les anciennes couleurs (tendre en bleu, medium en orange, dur en vert), et il y manque le résumé de la course, la carte du circuit et les couleurs des écuries. Le tableau de bord utilise maintenant les couleurs des figures (tendre rouge, medium ocre, dur bleu) et celle de l'écurie de chaque pilote, avec un coéquipier en plus foncé et en pointillé.

![Vue d'ensemble, Hongrie](vue_ensemble.png)

![Rythme et pneus, Bahreïn](rythme_pneus.png)

![Météo et piste, Monza](meteo_piste.png)

![Duel, Hongrie](duel.png)

![Stratégie, Hongrie](strategie.png)

![Données insuffisantes, Silverstone](silverstone_insuffisant.png)

### Les données

| Course | Tours | Tours propres | Mesures météo | Pluie signalée | Piste (°C) |
|---|---|---|---|---|---|
| Bahreïn | 1 129 | 495 (44 %) | 158 | 0 | 30,2 à 34,8 |
| Hongrie | 1 369 | 814 (59 %) | 136 | 0 | 30,6 à 36,5 |
| Monza | 976 | 549 (56 %) | 144 | 0 | 39,8 à 45,9 |
| Silverstone | 827 | 101 (12 %) | 155 | 28 | 20,0 à 29,6 |

La colonne « Piste » couvre toutes les mesures de la séance, y compris celles d'avant le départ. Pendant les tours de course, la plage est plus étroite : de 30,6 à 32,3 °C en Hongrie, par exemple. La météo couvre 100 % des tours des quatre courses, sans interpolation. Les pentes de dégradation de Bahreïn, de la Hongrie et de Monza recoupent celles du moteur de stratégie à 0,0018 s/tour près (test `test_consistency.py`). C'est le même écart que celui déjà constaté dans le projet Risque d'undercut F1, dû à une révision des données OpenF1.

**Des heures de passage fausses dans OpenF1.** En relisant le tableau de bord, j'ai vu Russell tomber à la 20e place à Bahreïn au tour 37, avec 70 s de retard, puis revenir 2e au tour suivant. C'était un artefact : OpenF1 publie un début de tour 38 décalé de 70 s, alors que les durées des tours 37 et 38 s'enchaînent à 0,5 s près avec le début du tour 39. La correction décrite plus haut traite ce cas, et 7 autres à Silverstone (décalages de 3 à 12 s, dont 6 pilotes sur le même tour 47, sans doute un défaut ponctuel du flux). La Vue d'ensemble signale les tours corrigés.

Deux autres contrôles restent « à vérifier » sur toutes les courses, et je les laisse ainsi :
- **La durée du tour et l'écart entre deux passages sur la ligne diffèrent de 0,05 à 0,06 s en médiane.** OpenF1 calcule les deux de façon un peu différente. L'écart au leader (A) et le cumul des écarts au tour (B) ne racontent donc pas exactement la même chose, même sans tour manquant.
- **Le classement recalculé diffère du classement officiel pour 2 à 3 pilotes** à Bahreïn, en Hongrie et à Monza. J'ai vérifié à Bahreïn : Hülkenberg est disqualifié, ce qui décalait toute la fin du classement avant que je ne compare que les pilotes classés. Il reste des pénalités en temps ajoutées au classement, comme les 10 s de Gasly en Hongrie pour un accrochage, d'après les messages de la direction de course. Je n'ai pas vérifié chaque écart un par un.

### Température et rythme : non concluant

| Course | Verdict | Pourquoi |
|---|---|---|
| Bahreïn | données insuffisantes | sur les tours propres, la piste ne varie que de 1,8 °C |
| Hongrie | données insuffisantes | 1,7 °C de variation |
| Silverstone | données insuffisantes | 1,2 °C sur les tours propres, qui sont presque tous en fin de course |
| Monza | non concluant | +0,014 s par °C [−0,009 ; 0,037] sans tendance, +0,022 [−0,08 ; 0,13] avec, et une corrélation de −0,95 entre température et numéro de tour |

Je m'y attendais en partie, mais pas à ce point. Sur une course, la température de piste suit l'heure. Elle évolue donc avec le carburant brûlé et la gomme déposée, et une seule course ne permet pas de séparer ces effets. Monza est le seul cas où la température varie assez, et elle y baisse presque en ligne droite pendant la course. Aucun des deux intervalles n'exclut 0. Avant la correction, le chiffre sans tendance semblait significatif (+0,025 s par °C [0,007 ; 0,043]), mais il disparaissait dès qu'on laissait le modèle estimer la tendance. Depuis que l'écart de 0 donné par OpenF1 au leader n'est plus compté comme du trafic, il n'est plus significatif non plus. La page le dit en clair.

### Stratégie : le modèle et la course divergent souvent

| Course | Verdict du modèle (moteur de stratégie) | Fenêtre du 1er arrêt (80 % des tirages) | 1er arrêt médian en course |
|---|---|---|---|
| Bahreïn | 2 arrêts dans 100 % des tirages | tours 18 à 21 | tour 12 |
| Hongrie | ne tranche pas : 2 arrêts dans 68 % des tirages | pas de fenêtre affichée | tour 20 |
| Monza | 1 arrêt dans 100 % des tirages | tours 19 à 24 | tour 33 |
| Silverstone | pas de simulation (pente négative, piste qui sèche) | | |

Pour la Hongrie, ces 68 % viennent de la simulation du centre de commande (1 000 tirages). Le [Moteur de stratégie F1](../strategie/README.md) annonce 69 % (2 000 tirages) : ce sont deux simulations différentes du même modèle. La page ne désigne ni un nombre d'arrêts ni une fenêtre : les deux familles de stratégies sont trop proches pour que le modèle tranche.

Là où le modèle tranche, à Bahreïn et à Monza, le nombre d'arrêts correspond à ce qui s'est passé, comme dans le moteur de stratégie. Le moment de l'arrêt, lui, ne correspond nulle part. À Bahreïn, les pilotes se sont arrêtés de six à neuf tours plus tôt que le modèle ne l'aurait voulu. À Monza, ils se sont arrêtés dix tours plus tard. Le modèle ne connaît ni la chute brutale du pneu, ni la position en piste, ni les safety cars, et à Monza la dégradation est si faible que le moment de l'arrêt n'y change presque rien. La page signale ce désaccord au lieu de présenter la fenêtre du modèle comme le bon moment.

Pour l'undercut, la page choisit par défaut la paire de pilotes qui a passé le plus de tours de la fenêtre d'arrêt à moins de 3 s l'un de l'autre. Sur les trois courses sèches, la probabilité de réussite varie peu d'un tour à l'autre. Avec les paires proposées par défaut, aucun tour ne se détache du suivant de plus de 5 points. Le tableau de bord n'en désigne donc aucun.

## Ce que j'en retiens

- **Le plus long a été de rendre les chiffres honnêtes.** La règle « pas d'enseignement sans base chiffrée » m'a obligé à écrire autant de code pour les cas insuffisants que pour les cas normaux. C'est aussi ce qui m'a montré que l'undercut ne permettait jamais de désigner un tour.
- **Réutiliser le code des projets précédents a été rentable, à condition de lire ce qu'un module fait à son importation.** Ils écrivent par défaut dans leurs propres dossiers : une simple importation du projet Risque d'undercut F1 aurait placé le cache de matplotlib dans son dossier. Dans Paddock, le socle règle ce point une fois pour toutes.
- **Les contrôles de cohérence m'ont appris quelque chose sur les données.** Je pensais que la durée d'un tour et l'écart entre deux passages sur la ligne étaient la même mesure. Ils diffèrent de 0,05 à 0,06 s en médiane selon la course, de façon systématique.
- **Silverstone casse les modèles.** Le modèle du moteur de stratégie y trouve une pente de −0,47 s par tour en medium : la piste séchait plus vite que les pneus ne s'usaient. Sans le contrôle des pentes négatives, le simulateur aurait cru à un pneu qui rajeunit.
- Si je recommençais, j'aurais choisi des courses où la température varie au milieu de la course (une course de jour qui se couvre, par exemple) pour la question de la météo. Avec ces quatre courses, elle ne pouvait pas trouver de réponse.

## Limites

- **Rejeu, pas temps réel.** Le direct d'OpenF1 est payant. Surtout, tout est calculé a posteriori : les modèles utilisent la course entière, y compris les tours qui suivent le tour courant. Le tableau de bord montre ce qu'on peut comprendre après coup, pas ce que le muret savait en direct.
- **Quatre courses.** Une seule course par circuit, une seule course sous la pluie. Les seuils de suffisance (30 tours, 3 relais, 5 arrêts, 2 °C, corrélation de 0,7, 5 points) sont des choix de ma part, pas des valeurs tirées d'une théorie.
- **Qualité et trous des données OpenF1.**
  - La météo n'arrive qu'une fois par minute, et la pluie n'est qu'un indicateur oui ou non, sans quantité. Il n'y a pas de mesure de l'état de la piste : je la déduis des messages de la direction de course, qui sont du texte.
  - Les écarts au leader viennent des heures de passage, qui diffèrent de la durée des tours de 0,05 à 0,06 s par tour en médiane, avec quelques tours au-delà d'une seconde (9 à Bahreïn, 14 à Silverstone).
  - Certaines heures de début de tour sont fausses (1 à Bahreïn, 7 à Silverstone). Je les corrige quand les deux tours voisins concordent. Une erreur sur deux tours de suite, ou un tour voisin sans durée, passerait sans correction et fausserait la position et l'écart de ce tour. Le moteur de stratégie et la validation du projet Risque d'undercut F1 utilisent ces heures brutes : je ne les ai pas modifiés, mais ce défaut peut les toucher aussi.
  - La télémétrie est échantillonnée à environ 3,7 Hz, et sa distance est approximative.
  - Je n'ai pas de quoi recouper les âges des pneus et les durées d'arrêt.
- **Hypothèses héritées du moteur de stratégie.** La correction carburant (0,03 s par kg, débit constant, 100 kg au départ en 2025 et 70 kg estimés en 2026, voir le README de Paddock) pèse directement sur les pentes et sur le résidu de rythme (calcul C). La dégradation est linéaire, sans falaise. Les règles de tour propre, notamment le seuil de trafic de 1,5 s mesuré à la voiture précédente au classement (le 0 qu'OpenF1 donne au leader compte comme de l'air libre), écartent de 41 à 56 % des tours sur piste sèche et 88 % à Silverstone. Le simulateur suppose des pneus neufs, aucune safety car et ignore la position en piste.
- **Hypothèses héritées du simulateur d'undercut.** Le rival répond au tour suivant. Les deux voitures ont le même rythme propre. Les paramètres de safety car sont des moyennes de saison. Sa validation sur 36 vraies tentatives ne contredit pas le modèle, mais ne prouve pas qu'il prédit bien (score de Brier de 0,225 contre 0,249 pour une probabilité constante). Ici, les paramètres du circuit sont estimés sur la course étudiée, pilotes concernés compris : c'est plus optimiste encore que la validation du simulateur d'undercut.
- **Limites des calculs d'écart.**
  - Le cumul des écarts au tour (B) saute les tours sans temps et ne compte pas l'écart sur la grille. Il peut donc s'éloigner de l'écart réel sur la ligne.
  - L'écart de rythme moyen entre deux pilotes compare des tours où les pneus ne sont pas forcément les mêmes, et son intervalle est un peu trop étroit parce que des tours consécutifs ne sont pas indépendants.
  - Le delta le long du tour (D) compare deux tours différents, avec une distance normalisée qui aligne mal les points précis comme les freinages.
  - Le résidu de rythme (C) dépend entièrement du modèle de dégradation.
- **Pas d'inspection visuelle automatisée.** Les tests vérifient que chaque page se charge sans erreur, pas que les graphiques sont lisibles ni que les étiquettes ne se chevauchent pas.

## Lancer le projet

L'installation et le chargement des courses sont décrits dans le [README de Paddock](../../README.md#lancer-le-projet). On lance le tableau de bord depuis `projets/paddock/` :

```bash
python -m paddock tableau
```

Il faut ensuite ouvrir http://localhost:8501 dans un navigateur, puis arrêter avec Ctrl+C. Streamlit lit `.streamlit/config.toml` dans le dossier d'où on le lance : il n'écoute que sur `localhost`, n'ouvre pas le navigateur tout seul et n'envoie pas de statistiques d'usage.

La barre latérale propose toutes les courses de la base : on choisit la saison, puis la course (la dernière de la saison par défaut). Une course chargée pendant que le tableau tourne apparaît dans la liste au clic suivant. En revanche, une course déjà affichée puis rechargée reste en cache : il faut relancer le tableau pour voir la nouvelle version. La page Duel a besoin de la télémétrie, que `python -m paddock charger` télécharge sauf avec `--sans-telemetrie`. Sans elle, la page le dit et donne la commande à lancer.

Le tableau de bord a un thème clair et un thème sombre, au choix dans le menu ⋮ → Settings (par défaut, celui du système). Les couleurs des graphiques pensées pour le fond clair passent à leur équivalent sombre (`SOMBRE` dans `ui.py`). Les tests ne passent que par le thème clair.

Sur les 46 courses chargées (24 en 2025, 22 en 2026), chaque page s'ouvre sans erreur (test `test_app.py`). Quand un modèle ne tient pas, la page affiche « données insuffisantes » avec la raison. Par exemple : la pluie à Melbourne, à Silverstone et à Spa en 2025 ; trop peu d'arrêts sous drapeau vert à Zandvoort 2025, ou à Monza et Las Vegas 2026, où presque tous les arrêts ont eu lieu sous safety car ou sous VSC ; Miami 2025, où les données OpenF1 commencent au 25e tour.

Sans la base Paddock, `pytest` saute 7 tests du tableau : les pages sur les vraies courses et la cohérence avec le moteur de stratégie. Les autres tournent sur une course fictive construite à la main dans `tests/tableau/conftest.py`.

```
src/paddock/tableau/
├── config.py      # chemins, noms des circuits, seuils
├── etl.py         # enrichissement d'une course chargée (météo, classement, contrôles)
├── transform.py   # validation météo, alignement sur les tours, positions, contrôles
├── analysis.py    # écarts A à D, dégradation, température et rythme
├── strategy.py    # fenêtre d'arrêt (moteur de stratégie) et undercut (simulateur d'undercut)
├── data.py        # lectures de la base pour le tableau de bord
├── ui.py          # copie de la course affichée, cache Streamlit, barre latérale, couleurs
├── app.py         # navigation
└── pages/         # une page par vue
```

## Stack

- Python 3.14
- OpenF1 (API publique)
- SQLite via SQLAlchemy
- pandas et numpy pour la transformation
- statsmodels et scipy pour les régressions et les intervalles
- Streamlit pour le tableau de bord, avec son cache et `streamlit.testing.v1.AppTest` pour les tests de pages
- Plotly pour les graphiques interactifs
- pytest
- Code d'ingestion, de nettoyage, de dégradation et de simulation repris du moteur de stratégie (`paddock.strategie`, `paddock.socle`) et du projet Risque d'undercut F1 (`paddock.undercut`)

## Statut

Terminé (v1). Pistes pour la suite : un mode « ce que le muret savait », où les modèles ne sont estimés que sur les tours déjà courus, des courses où la température varie pendant la course, pour donner une vraie chance à la question météo, et un passage au direct si je prends l'abonnement OpenF1.

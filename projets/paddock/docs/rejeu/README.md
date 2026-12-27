# Rejeu : et si l'arrêt avait eu lieu plus tôt ?

> Ce module fait partie de [Paddock](../../README.md), le hub F1 de ce portfolio. Les chemins cités partent de la racine de Paddock (`projets/paddock/`).

Je reprends une vraie course, je déplace l'arrêt d'un pilote, et je calcule où il aurait fini si les autres n'avaient rien changé. Cette page dit surtout jusqu'où on peut croire la réponse : j'ai testé le moteur sur 739 vrais arrêts, avec des critères écrits avant de lancer le test. Il prévoit mieux que les deux calculs simples auxquels je le compare, mais ses intervalles sont trop étroits. **Le critère de réussite n'est donc pas atteint.**

![Erreur du moteur et des deux repères, et couverture de l'intervalle](validation.png)

## Pourquoi ce projet

À Suzuka en 2025, Norris s'arrête au même tour que Verstappen et finit deuxième, à 1,3 s. McLaren a été critiquée pour ne pas l'avoir arrêté avant. Tout le monde a un avis, mais personne ne donne la marge d'erreur du sien.

Mon premier prototype répondait que Norris gagnait dans 62 % des simulations en s'arrêtant au tour 17. Ce chiffre dépendait d'un seuil de dépassement choisi à la main. Je voulais un calcul dont chaque pièce soit mesurée, puis savoir s'il mérite qu'on le montre.

## Ce que j'ai fait

**Le moteur.** Il ne simule pas une course théorique : il part des vrais tours et ne change que ce que la stratégie change.

```
tour rejoué = tour de référence + (pneus choisis - pneus de référence) + air sale + arrêt + duels
```

- L'usure des pneus vient du modèle B du [moteur de stratégie](../strategie/README.md). Ses pentes ne dépendent pas de l'hypothèse de carburant.
- La perte aux stands est tirée parmi les arrêts mesurés de la course.
- Derrière une safety car, seule la place dans la file compte. Un arrêt sous drapeau rouge est gratuit.
- Chaque résultat repose sur 1 000 tirages : usure, perte aux stands, niveau de chaque train de pneus, dépassements.

Avec le vrai plan de pneus, le moteur recalcule tout et redonne la course exacte des 563 pilotes modifiables. C'est un contrôle de cohérence, pas une preuve qu'il prévoit bien.

**Le dépassement.** J'ai relevé 8 145 tours où une voiture suit la précédente à moins d'une seconde, dont 1 101 dépassements. La chance de passer dépend de l'avantage de rythme, de l'écart, de la durée du duel, de la saison et du circuit. Chaque course est prédite sans elle : 1 092 dépassements attendus pour 1 101 observés. À Suzuka, Norris arrêté au tour 17 ne gagne plus que dans 32 % des tirages.

**La validation.** Le [protocole](protocole.md) a été écrit et accepté avant le premier calcul d'erreur, et le moteur figé avant. Pour chaque arrêt sous drapeau vert, je cache au moteur tout ce que le pilote a fait ensuite, sauf son plan de pneus, et je lui demande où il sera 3 puis 10 tours plus tard. Je compare à deux repères :
- repère 1 : le pilote garde son rythme et perd la perte médiane aux stands ;
- repère 2 : le même, plus le gain de rythme médian constaté chez les autres pilotes après leur arrêt.

Je l'ai lancée une fois. Les résultats sont versionnés tels quels, cas par cas, dans `results/validation_cas.csv`.

## Ce que ça donne

### Le verdict

À 10 tours, avec des intervalles à 95 % calculés en tirant des courses entières :

| Condition fixée d'avance | Cas | Résultat | Verdict |
|---|---|---|---|
| C1. Erreur en secondes plus faible que le repère 1 | 739 | −6,1 s [−7,0 ; −5,2] | remplie |
| C2. L'intervalle à 80 % contient 75 à 85 % des temps réels | 739 | 71,2 % [66,7 ; 75,4] | **non remplie** |
| C3. Pas plus de 0,1 place d'erreur de plus que le repère 1 | 739 | −1,0 place [−1,2 ; −0,8] | remplie |
| C4. Erreur en secondes plus faible que le repère 2 | 732 | −0,5 s [−0,9 ; −0,2] | apport démontré |

Les trois premières conditions étaient toutes nécessaires : la validation n'est pas réussie. Le protocole prévoyait la suite : le site affichera la couverture mesurée, 71 %, à la place de « 80 % ». La quatrième dit ce que le site a le droit d'écrire sur l'apport du modèle.

Sept cas sortent de C4 parce que leur course n'a pas trois autres arrêts mesurables : Zandvoort 2025 (3), Bakou (2), Monza (1) et Shanghai (1) en 2026.

| Erreur à 10 tours | Moteur | Repère 2 | Repère 1 |
|---|---|---|---|
| Secondes, médiane | 3,1 | 3,7 | 10,4 |
| Secondes, moyenne | 7,6 | 8,0 | 13,7 |
| Places, moyenne | 0,6 | 0,8 | 1,6 |

L'avantage sur le repère 2 est réel mais mince. Il se voit en 2025 (−0,7 s [−1,1 ; −0,3]), pas en 2026 seule (−0,3 s [−0,9 ; +0,3]). Et C4 juge le moteur entier : une partie du gain peut venir du trafic et des duels, pas seulement des pneus.

### Pourquoi la couverture manque

Sur 739 cas, 213 tombent hors de l'intervalle. Deux causes ressortent des analyses prévues au protocole :
- **Les neutralisations.** Quand une safety car ou une VSC survient dans les 10 tours, l'intervalle ne contient plus que 50 % des temps réels (123 cas), contre 75 % sinon (616 cas). Derrière la safety car (40 cas, 40 %), le moteur donne une heure presque sans marge. Mais 83 de ces 123 cas sont de simples VSC (55 %) : le pilote y reçoit le tour médian du plateau, alors que chaque voiture subit une durée de VSC différente. Ce second défaut est propre au test : sur le site, le vrai tour du pilote est connu.
- **Les courses fragiles.** 60 % [47 ; 75], contre 73 % [69 ; 77] pour les courses solides.

### Les dix plus grosses erreurs

Un signe moins veut dire que le pilote est arrivé plus tard que prévu.

| Cas | Erreur | Ce qui s'est passé |
|---|---|---|
| Stroll, Melbourne 2026, tour 26 | −1 091 s | Il s'arrête à nouveau au tour 34 et ce tour dure 1 168 s. Le moteur connaît ce changement de pneus, pas sa durée |
| Albon, Barcelone 2026, tour 29 | −748 s | 778 s dans la voie des stands à l'arrêt suivant |
| Sainz, Monaco 2026, tour 52 | −83 s | Safety car. Prévu 9e au lieu de 11e, juste derrière Lawson, qui est 84 s devant lui |
| Antonelli, Silverstone 2026, tour 35 | −72 s | Deux autres passages aux stands, de 41 et 34 s. Le second, sans changement de pneus, n'est pas dans son plan |
| Bottas, Bakou 2026, tour 26 | +64 s | Safety car. La direction de course l'autorise à reprendre son tour de retard, le moteur ne le sait pas |
| Hülkenberg, Barcelone 2025, tour 45 | −63 s | Safety car. Prévu 7e au lieu de 8e, juste derrière Hamilton, qui est 64 s devant lui |
| Pérez, Kuala Lumpur 2026, tour 18 | +50 s | Ses tours de référence datent en partie des tours 6 à 8, sous drapeau jaune, 10 s plus lents que la suite |
| Pérez, Kuala Lumpur 2026, tour 39 | −39 s | VSC puis safety car, avec un tour de retard repris en cours de route |
| Colapinto, Monaco 2025, tour 13 | +37 s | Bloqué à moins d'une seconde d'Antonelli à 80,9 s par tour, il tourne en 75,4 s une fois libéré |
| Alonso, Austin 2026, tour 42 | −36 s | 40 s dans la voie des stands au lieu de 24, puis un rythme plus lent |

Elles se rangent en trois familles :
- **Quatre incidents que personne ne pouvait prévoir** à l'arrêt : Stroll, Albon, Antonelli, Alonso.
- **Quatre défauts du moteur derrière la safety car** : Sainz, Bottas, Hülkenberg, Pérez. Il colle la voiture derrière celle qui la précède au classement, même quand celle-ci a un tour d'avance. Une place d'erreur vaut alors 60 à 80 s.
- **Deux rythmes de référence trompeurs** : Pérez et Colapinto. Le moteur retire environ 0,3 s par tour pour l'air sale ; rester bloqué à Monaco coûte bien plus.

### Le dosage

Le moteur annonce en moyenne 9,8 s de gain sur le rythme constant, et 7,5 s sont observées. La pente du gain observé sur le gain annoncé est de 0,66 [−0,15 ; 1,62] : la mesure prévue au protocole ne conclut pas, parce que les deux réparations de Stroll et d'Albon l'écrasent.

| Pneus retirés | Cas | Gain annoncé | Gain observé | Pente |
|---|---|---|---|---|
| 15 tours et moins | 159 | 7,1 s | −2,6 s | −0,96 [−5,83 ; 4,66] |
| 16 à 20 | 181 | 8,3 s | 9,0 s | 0,95 [0,55 ; 1,35] |
| 21 à 26 | 209 | 11,3 s | 12,2 s | 0,47 [−0,12 ; 0,90] |
| 27 et plus | 190 | 11,7 s | 9,3 s | 0,52 [0,09 ; 1,00] |

*Après coup, hors protocole* (`scripts/explorer_validation_rejeu.py`) : sans ces deux cas, la pente est de 0,60 [0,40 ; 0,81]. Le gain moyen est alors juste, à 0,2 s près, mais les écarts entre cas sont exagérés. Un gain annoncé très au-dessus de la moyenne doit donc être lu avec prudence. J'ai choisi de retirer ces cas après avoir vu les résultats : c'est une piste, pas une preuve.

### Les undercuts

Sur 66 tentatives évaluées parmi les 68 (deux de Spa 2026 n'ont pas assez d'arrêts mesurés), dont 63 sans neutralisation, le moteur fait jeu égal avec le [simulateur d'undercut](../undercut/README.md) : score de Brier de 0,225 contre 0,230, écart de −0,005 [−0,045 ; +0,036]. Face au taux de réussite de l'autre saison (0,252), l'avantage n'est pas démontré non plus. Avec si peu de cas, ce test ne départage personne.

### Ce que le site pourra affirmer

- Sur de vrais arrêts, le moteur prévoit l'heure de passage 10 tours plus tard avec une erreur médiane de 3,1 s, contre 10,4 s pour un rythme constant.
- Le modèle apporte plus qu'une moyenne : 0,5 s d'erreur en moins que le gain moyen des autres pilotes. À écrire avec sa taille, qui est petite.
- Une place, avec 0,6 place d'erreur moyenne à 10 tours.
- Un intervalle, présenté comme « contient la vérité environ 71 fois sur 100 sur de vrais arrêts », jamais comme un intervalle à 80 %.

### Ce qu'il ne pourra pas affirmer

- **« Norris aurait gagné. »** L'erreur médiane à 10 tours, 3,1 s, dépasse le double de son retard à l'arrivée, 1,3 s. Le site peut dire : « Si les autres n'avaient rien changé, Norris finit premier dans 32 % des simulations. »
- **Que ces 32 % sont une probabilité vérifiée.** J'ai testé la place médiane, pas les pourcentages.
- **La place à l'arrivée.** Le test s'arrête 10 tours après l'arrêt.
- **Un résultat après une safety car avec la même confiance.** Dès qu'une neutralisation suit l'arrêt, l'intervalle vaut une chance sur deux et le modèle ne fait pas mieux que le repère 2.
- **Que les rivaux n'auraient pas réagi.** Ils sont figés dans leur vraie course.
- **Qu'un gain vient de la stratégie quand le vrai arrêt était raté.** Déplacer un arrêt raté l'efface. Le site doit montrer cette part à côté.

## Ce que j'en retiens

- **La bonne question n'était pas l'arrêt, mais le dépassement.** En passant d'un seuil choisi à la main à une chance mesurée, la réponse sur Suzuka passe de 62 à 32 %.
- **Le repère compte autant que le modèle.** Contre un rythme constant, le moteur paraît excellent. Contre une simple moyenne des autres pilotes, il ne gagne qu'une demi-seconde.
- **Écrire le critère avant m'a obligé à publier un échec.** Sans neutralisation, la couverture est de 75 %, dans la cible. J'aurais pu trouver après coup une bonne raison de ne garder que ces cas.
- **Les erreurs les plus grosses ne sont pas les plus instructives.** Un arrêt de 13 minutes n'apprend rien sur le modèle. Une place d'erreur derrière la safety car montre un vrai défaut.

## Limites

- **Le moteur n'est pas corrigé.** Le protocole l'interdit après coup. Une version 2 est en préparation : elle traite les tours de retard derrière la safety car, élargit les intervalles et ramène les gommes mal mesurées vers la moyenne des autres courses. Elle ne peut plus être testée sur 2025 et 2026, puisque j'ai vu ces résultats. J'avais écrit ici que seules les courses de 2027 pourraient la valider : c'était faux. OpenF1 couvre aussi 2023 et 2024, que je n'ai jamais chargées. Son [protocole](protocole_v2.md) est écrit avant leur téléchargement.
- **Le défaut derrière la safety car touche aussi le site**, quand le pilote rejoué change de place dans la file et qu'un tour de retard est en jeu.
- **Le test n'est pas la situation du site.** Il cache le rythme futur du pilote, que le site connaît. Il porte sur de vrais arrêts, faits au moment choisi par l'équipe, pas sur des arrêts imaginaires.
- **Les rivaux portent une trace du pilote.** Leur course réelle dépend un peu de ce qu'il a fait.
- **Toutes les courses ne sont pas rejouables.** 29 sont solides, 11 fragiles, 7 indisponibles. Un pilote qui a abandonné, dont les pneus sont inconnus ou dont l'arrêt a été une réparation n'est pas modifiable.

## Lancer le projet

Depuis `projets/paddock/`, avec la base chargée (voir le [README de Paddock](../../README.md)) :

```bash
python -m paddock rejeu --saison 2025 --courses Suzuka --pilote NOR --arrets 18   # un scénario
python -m paddock rejeu calibrer                  # paramètres communs et cas de Suzuka
python -m paddock rejeu valider                   # la validation, sur dix cœurs en 8 s
python -m paddock rejeu figure                    # la figure de cette page
python scripts/explorer_validation_rejeu.py       # les calculs faits après coup
```

Tout s'écrit dans `docs/rejeu/results/`. Les tirages ont une graine fixe : relancer la validation doit redonner les mêmes fichiers.

## Stack

- Python 3.14, numpy et pandas pour le moteur et ses tirages
- statsmodels pour l'usure des pneus, scipy pour la régression des dépassements
- matplotlib pour la figure
- pytest

## Statut

En cours. Le moteur Python bat ses deux repères, mais ses intervalles n'ont pas passé la validation. Suite prévue : l'export des courses, puis le site, avec la couverture mesurée.

# Moteur de stratégie F1

> Ce module fait partie de [Paddock](../../README.md), le hub F1 de ce portfolio. Il est né comme un projet séparé, puis a rejoint le hub. Les chemins cités partent de la racine de Paddock (`projets/paddock/`).

Je charge les données de quatre Grands Prix 2025 dans une base SQL. Je les nettoie, puis j'estime à quelle vitesse chaque type de pneu se dégrade. Pour finir, je compare une stratégie à 1 arrêt et une à 2 arrêts, avec leur incertitude.

## Pourquoi ce projet

Je voulais un projet de données de bout en bout sur un vrai jeu de données, avec ses trous et ses pièges. Je cherchais aussi une question qui se tranche avec des chiffres. La stratégie en F1 s'y prête bien. S'arrêter coûte environ 20 secondes. Ne pas s'arrêter coûte quelques dixièmes par tour, qui s'accumulent à mesure que le pneu s'use. La bonne décision dépend de la vitesse de cette usure. C'est ce que je mesure avec les données.

Ça me rappelle mon métier dans les risques : comparer un coût fixe et connu à un coût diffus qu'on estime mal, puis décider quand même.

## Ce que j'ai fait

**Les données.** J'ai pris quatre courses de 2025 aux profils différents : Bahreïn (Sakhir), Espagne (Barcelone), Hongrie (Hungaroring) et Italie (Monza). Elles représentent 4 678 tours, 222 relais, 144 arrêts aux stands, les messages de la direction de course, et environ 24 500 points de télémétrie (vitesse, accélérateur, frein, DRS, rapport engagé).

J'avais prévu d'utiliser FastF1. Au moment de commencer, l'archive officielle de chronométrage qu'il interroge répondait « 401 » sans compte F1, et FastF1 demandait désormais des identifiants F1TV. J'ai donc utilisé [OpenF1](https://openf1.org), une API publique qui donne les mêmes données historiques sans compte. Le petit client que j'ai écrit garde chaque réponse sur le disque et respecte la limite d'environ 30 requêtes par minute.

**Le stockage.** J'utilise une base SQLite locale (`sql/schema.sql`, devenu le schéma commun de Paddock) avec sept tables : `sessions`, `drivers`, `stints`, `pit_stops`, `race_control`, `laps` et `telemetry`. Le schéma comporte des clés primaires et étrangères, des contraintes `CHECK` (gommes autorisées, âge du pneu ≥ 0, état de piste connu…) et des index pensés pour les requêtes. Pour la télémétrie, je ne garde que le tour le plus rapide de chaque pilote, sinon le volume explose.

**Le nettoyage** (`src/paddock/socle/cleaning.py`). Pour qu'un tour serve à mesurer l'usure des pneus, il faut qu'il soit représentatif. J'écarte donc :
- le premier tour, à cause du départ arrêté ;
- les tours d'entrée et de sortie des stands ;
- les tours sous safety car, VSC, drapeau rouge ou drapeau jaune. Je reconstruis les fenêtres de neutralisation à partir des messages de la direction de course (« SAFETY CAR DEPLOYED » … « TRACK CLEAR »), et le tour de relance est écarté lui aussi ;
- les tours dans le trafic, quand la voiture de devant est à moins de 1,5 s au début du tour. OpenF1 donne un écart de 0 au leader : je le traite comme une absence de voiture devant, donc de l'air libre ;
- les tours aberrants, au-delà de 107 % du temps médian du pilote ;
- les tours en pneus pluie ou de gomme inconnue ;
- les tours dont OpenF1 ne donne pas les vrais pneus, après un arrêt qui manque dans ses relais (aucun sur ces quatre courses).

Ensuite, je corrige l'effet du carburant. Une voiture part avec environ 100 kg d'essence, et chaque kilo coûte à peu près 0,03 s au tour. Le temps corrigé retire donc `0,03 × carburant restant`.

**Les requêtes SQL** (`sql/strategie/queries/`, 8 requêtes SQL) couvrent :
- le rythme par gomme ;
- la longueur des relais ;
- les fenêtres d'arrêt (avec `LAG` et `ROW_NUMBER`) ;
- le temps réellement perdu par un arrêt ;
- une courbe de dégradation « à la main » ;
- la télémétrie par secteur ;
- un duel entre deux pilotes, avec l'écart cumulé (`SUM … OVER`) ;
- un audit du nettoyage.

**Le modèle de dégradation** (`src/paddock/strategie/degradation.py`). Pour chaque course, je fais une régression du temps corrigé sur l'âge du pneu, avec une pente par gomme. Un effet fixe par pilote absorbe le niveau de chaque voiture. Les tours d'un même relais ne sont pas indépendants, donc je clusterise les erreurs standard par relais. Comme il y a peu de relais par gomme, je calcule les intervalles avec une loi de Student plutôt qu'une loi normale.

**Le simulateur** (`src/paddock/strategie/strategy.py`). À partir des pentes estimées, je cherche la meilleure stratégie à 1 arrêt et la meilleure à 2 arrêts. Je teste toutes les combinaisons de gommes (au moins deux différentes, comme l'impose le règlement) et tous les tours d'arrêt possibles. La perte aux stands est un paramètre. J'en déduis un seuil : la perte aux stands en dessous de laquelle 2 arrêts deviennent plus rapides. L'incertitude sur ce seuil vient de 2 000 tirages des paramètres du modèle.

## Ce que ça donne

### Dégradation des pneus

![Dégradation par course et par gomme](degradation.png)

| Course | Composé | Pente (s/tour) | IC 95 % | Tours propres |
|---|---|---|---|---|
| Bahreïn | Tendre | 0,099 | [0,078 ; 0,120] | 79 |
| Bahreïn | Medium | 0,085 | [0,066 ; 0,105] | 253 |
| Bahreïn | Dur | 0,121 | [0,108 ; 0,134] | 163 |
| Espagne | Tendre | 0,111 | [0,091 ; 0,131] | 303 |
| Espagne | Medium | 0,055 | [0,040 ; 0,070] | 376 |
| Hongrie | Medium | 0,056 | [0,043 ; 0,069] | 275 |
| Hongrie | Dur | 0,049 | [0,037 ; 0,060] | 528 |
| Monza | Medium | 0,020 | [0,014 ; 0,027] | 252 |
| Monza | Dur | 0,013 | [0,006 ; 0,019] | 283 |

Bahreïn, avec sa piste abrasive et sa chaleur, use les pneus de quatre à dix fois plus vite que Monza (quatre fois pour le medium, dix fois pour le dur). En Espagne, le tendre se dégrade deux fois plus vite que le medium. Une gomme n'apparaît que si elle a au moins 30 tours propres et 3 relais. Le dur en Espagne n'a servi qu'une fois, et le tendre a très peu tourné en Hongrie et à Monza.

### 1 arrêt ou 2 arrêts ?

![Seuil de rentabilité du 2e arrêt](strategy.png)

| Course | Seuil (modèle A) | Intervalle 90 % | Perte aux stands mesurée | Verdict du modèle | Ce qui s'est passé en course |
|---|---|---|---|---|---|
| Bahreïn | 30,8 s | [26,7 ; 33,8] | 23,2 s | 2 arrêts | Les 20 pilotes se sont arrêtés au moins deux fois |
| Espagne | 29,1 s | [24,6 ; 33,5] | 22,6 s | 2 arrêts | 19 pilotes sur 20 à 2 arrêts ou plus |
| Hongrie | 22,8 s | [19,8 ; 25,8] | 22,0 s | Ne tranche pas (2 arrêts dans 69 % des tirages) | Stratégies mélangées : 9 pilotes à 2 arrêts, et Norris gagne avec 1 seul |
| Monza | 3,8 s | [2,8 ; 5,0] | 25,4 s | 1 arrêt, sans hésitation | Tout le monde à 1 arrêt |

La « perte aux stands mesurée » vient de la requête `04_pit_loss.sql` : le temps du tour d'entrée et du tour de sortie, moins deux tours normaux du même pilote. Sur trois courses, ce modèle très simple retrouve la stratégie dominante. En Hongrie, il ne tranche pas : le seuil (22,8 s) est à 0,8 s de la perte aux stands mesurée (22,0 s), son intervalle la contient largement, et 2 arrêts ne l'emportent que dans 69 % des tirages. C'est aussi la course où Norris a gagné avec un seul arrêt, alors que 9 pilotes se sont arrêtés deux fois.

### Télémétrie

![Vitesse, accélérateur et frein, VER contre NOR à Monza](telemetry.png)

Voici les tours les plus rapides de Verstappen (1:21,003, en pneus durs de 14 tours) et de Norris (1:20,901, en tendres de 8 tours) à Monza. On voit nettement les freinages aux chicanes et les lignes droites à fond. Je n'en tire pas de conclusion sur les pilotes : ils n'avaient pas les mêmes pneus, et les petits décalages entre les deux traces viennent en partie de la distance, que je reconstitue moi-même. La requête `06_sector_telemetry.sql` donne, pour chaque pilote et chaque secteur, la part du temps à fond, au freinage et avec le DRS ouvert.

## Ce que j'en retiens

- Le nettoyage m'a pris la moitié du travail. Selon la course, j'ai gardé seulement de 44 à 59 % des tours. Le trafic en écarte à lui seul de 24 à 41 %. Sans ce filtre, la pente mesurerait surtout la difficulté à dépasser.
- L'hypothèse carburant pèse directement sur les pentes. Dans un relais, l'âge du pneu et le numéro de tour augmentent ensemble. Les données seules ne peuvent donc pas séparer l'usure des pneus de l'allègement de la voiture : c'est l'hypothèse qui tranche. Si je passe de 0,03 à 0,02 ou 0,04 s/kg, les pentes bougent de 0,007 à 0,042 s/tour selon la course et la gomme (de 0,014 à 0,019 avec un effet fixe par relais au lieu d'un effet fixe par pilote), soit autant ou plus que toute l'usure mesurée à Monza (fichier `docs/strategie/results/degradation_robustness.csv`).
- Je peux quand même tester cette hypothèse. Pour ça, j'ai ajouté une variante (le modèle B) qui estime la tendance de course directement à partir des données. C'est possible parce que l'âge du pneu repart à zéro à chaque arrêt, alors que le numéro de tour continue. Sur trois courses, la tendance estimée colle à l'hypothèse 0,03 s/kg à 0,010 s/tour près. À Bahreïn, il reste 0,023 s/tour inexpliqué, probablement la piste qui gagne en adhérence en refroidissant (c'est une course de nuit). Avec cette correction, les pentes de Bahreïn montent et vont de 0,11 à 0,15 s/tour.
- Les écarts de rythme entre gommes sont fragiles. Le modèle A trouvait le dur 0,6 s plus rapide que le medium à Bahreïn, ce qui est peu crédible. En réalité, les relais en dur ont surtout eu lieu en fin de course, sur une piste plus rapide. Le modèle B ramène cet écart à 0,2 s. Les pentes sont beaucoup plus solides que les niveaux.
- Les tests m'ont montré que mes intervalles étaient trop étroits. Sur des données simulées dont je connaissais la vraie pente, mes intervalles à « 95 % » la contenaient seulement de 85 à 90 % du temps. Je suis passé à une loi de Student. À une taille comparable aux vraies données, la couverture remonte : elle va de 91 à 95 %.

## Limites

- **Effet carburant approximatif.** J'ai supposé 100 kg au départ, une consommation constante et 0,03 s par kg. En réalité, la consommation dépend du rythme, des phases de gestion et des safety cars. Toutes les pentes en dépendent directement (voir plus haut).
- **Évolution de la piste.** La piste gagne en adhérence pendant la course, et la température change. Le modèle A ne le corrige pas. Le modèle B le fait avec une tendance linéaire, ce qui reste une simplification.
- **Trafic.** Mon seuil de 1,5 s est arbitraire. En plus, l'écart fourni par OpenF1 est celui avec la voiture qui précède au classement, pas forcément la voiture physiquement devant : une voiture qu'on prend un tour, par exemple, n'est pas comptée. Les tours retenus viennent surtout de voitures en air libre, souvent les premières : c'est un biais de sélection.
- **Une définition du trafic différente de celle du projet [Usure des pneus F1](../pneus/README.md).** Ici, je prends l'écart OpenF1 à la voiture qui précède au classement, au début du tour seulement. Le projet Usure des pneus F1 mesure l'écart sur la ligne avec la voiture physiquement devant, retardataires compris, au début et à la fin du tour. En Hongrie, Norris a ainsi 17 tours dans le trafic ici, contre 22 là-bas. Ces deux différences sont l'explication probable de l'écart, mais je ne l'ai pas mesurée composante par composante. Avant la correction, l'écart de 0 qu'OpenF1 donne au leader était compté comme du trafic : Norris avait alors 51 tours écartés en Hongrie. Tous les chiffres de cette page ont été recalculés après la correction.
- **Safety cars.** Je reconstruis les neutralisations à partir des messages texte de la direction de course. Pour un drapeau jaune, j'écarte tout le tour, même si le pilote n'est pas passé dans la zone concernée. Surtout, le simulateur ignore la probabilité d'une safety car, alors qu'en vrai elle pèse beaucoup sur le choix du moment de l'arrêt (en Espagne, une safety car au 55e tour a relancé les arrêts).
- **Un simulateur volontairement simple.** La dégradation y est linéaire, sans « falaise » où le pneu s'effondre. C'est pour cela que le modèle B propose 26 tours en tendre à Bahreïn, alors que personne n'a dépassé 25. Il suppose aussi des pneus neufs à chaque relais et ignore la position en piste : en Hongrie, Norris a gagné avec 1 arrêt, sur une course où le modèle ne départage pas les deux stratégies. L'incertitude du Monte Carlo suppose des paramètres qui suivent une loi normale.
- **Qualité des données OpenF1.** La télémétrie est échantillonnée à environ 3,7 Hz, donc un freinage très court peut être lissé. La distance est intégrée à partir de la vitesse (je n'ai pas utilisé les positions GPS), et elle sort de 1 à 1,5 % plus courte que la longueur officielle du circuit. Les écarts entre voitures sont mesurés toutes les quelques secondes. Je prends l'âge des pneus au départ et les durées d'arrêt tels qu'OpenF1 les donne, sans pouvoir les recouper. OpenF1 corrige d'ailleurs parfois ses données après coup : entre le 28 et le 29 octobre 2026, l'âge au départ de 5 relais a changé (des pneus déjà utilisés comptés comme neufs, à Bahreïn, en Espagne et en Hongrie). Les chiffres de cette page utilisent la version corrigée. Ça a déplacé quelques pentes d'un ou deux millièmes de seconde par tour et les seuils de 0,4 s au plus, sans changer aucune conclusion.
- **Petit échantillon.** Quatre courses, une saison. Avec de 13 à 42 relais par gomme, les intervalles restent légèrement optimistes (couverture de 91 à 95 % en simulation).

## Lancer le projet

L'installation et le chargement des courses sont décrits dans le [README de Paddock](../../README.md#lancer-le-projet). Le moteur lit Bahreïn (Sakhir), l'Espagne (Catalunya), la Hongrie (Hungaroring) et Monza 2025 dans la base Paddock, avec leur télémétrie :

```bash
python -m paddock strategie            # requêtes SQL, puis modèle, simulateur et graphiques
python -m paddock strategie requetes   # ou une seule étape : requetes, analyse
```

Depuis la base, l'analyse prend quelques secondes. Pour d'autres courses ou une autre saison : `--saison 2026 --courses Catalunya Hungaroring Monza Silverstone` (ou `F1_SEASON` et `F1_CIRCUITS` dans `.env`, copié de `.env.example`). L'hypothèse carburant suit la saison (100 kg au départ en 2025, 70 kg estimés en 2026) ; `FUEL_START_KG` et `FUEL_SEC_PER_KG` imposent d'autres valeurs. Les courses doivent d'abord être chargées. Avec `--sortie DOSSIER`, graphiques et CSV vont dans ce dossier au lieu de remplacer ceux de cette page. Si les courses choisies n'ont pas la télémétrie de VER et NOR à Monza, le graphique de télémétrie est sauté, avec un message.

Ce qui est produit :
- `docs/strategie/*.png` : les trois graphiques ;
- `docs/strategie/results/*.csv` : les résultats des requêtes, du modèle et du simulateur.

On peut aussi interroger la base directement, par exemple avec `sqlite3 data/paddock.db < sql/strategie/queries/04_pit_loss.sql`. La requête porte alors sur toutes les courses chargées.

```
src/paddock/strategie/
├── degradation.py   # régressions (modèles A et B), robustesse
├── strategy.py      # simulateur 1 contre 2 arrêts, Monte Carlo
├── queries.py       # exécute les 8 requêtes de sql/strategie/queries/ (CTE, fonctions de fenêtre)
└── plots.py         # graphiques
```

Le client OpenF1, l'ingestion, le nettoyage et le schéma SQL, écrits pour ce projet, sont devenus le socle commun de Paddock (`src/paddock/socle/`).

## Stack

- Python 3.14
- OpenF1 (API publique)
- SQLite via SQLAlchemy
- pandas
- statsmodels pour les régressions
- matplotlib pour les graphiques
- pytest

## Statut

Terminé (v1). Pistes pour la suite : plus de courses pour estimer une dégradation non linéaire, une probabilité de safety car dans le simulateur, et une version PostgreSQL du schéma.

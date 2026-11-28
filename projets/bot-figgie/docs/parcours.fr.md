# Le parcours du bot Figgie, de la phase 0 à la version finale

*English version: [parcours.en.md](parcours.en.md)*

Figgie est le jeu de cartes de marché inventé chez Jane Street. Chaque joueur reçoit des cartes de quatre couleurs. Une couleur secrète, l'objectif, paie 10 $ par carte à la fin de la manche, et le joueur qui en a le plus se partage le reste du pot. Pendant 4 minutes, tout le monde achète et vend en même temps, sans savoir quelle couleur est l'objectif. Les prix des autres trahissent ce qu'ils savent.

J'ai construit ce bot en 27 phases, de la phase 0 à la phase 5v. Chacune a sa doc, son tournoi chiffré et son étiquette git. Ce document raconte le parcours en entier et rassemble les chiffres clés au même endroit. Il explique aussi comment rejouer une vraie manche avec le bot final. Tous les gains de tournoi sont mesurés contre des bots simulés que j'ai écrits, et les vraies manches sont rejouées sur le papier. Aucun de ces chiffres n'est un gain réel sur figgie.com.

## Le bot figé : `v4c_achat_v4`

La version finale est `v4c_achat_v4`, le bot de référence depuis la phase 5t. Son code ne change plus, et l'étiquette `version-finale-figgie` le retrouve. Il empile cinq idées, chacune ajoutée dans une phase et gardée ensuite :

1. La valeur d'une carte (phase 2). Le bot estime ce que vaut une carte par Monte Carlo, majorité du pot comprise, et selon le joueur d'en face : vendre au meneur coûte plus cher que vendre à un autre. Il compte aussi les cartes que les échanges ont montrées.
2. La lecture du marché du site (phases 5d et 5s). Un modèle de signaux, appris sur des tables simulées, lit les cotations des autres par fenêtre d'une minute et en déduit quelle couleur est sans doute l'objectif. Sur le site, une offre d'achat en première minute ne veut pas dire la même chose qu'en dernière. La phase 5s a réappris ce modèle sur des tables où joue le Hard v3, le bot simulé le plus proche du site.
3. Le choix du réglage selon la table (phases 5, 5f et 5t). Au début de chaque manche, le bot décrit la table qu'il a vue, la compare à 188 tables d'entraînement par plus proches voisins, et choisit l'écart entre ses prix d'achat et de vente et sa marge. Depuis la phase 5f, un réglage est jugé au gain moyen de toutes les copies du bot, pas d'une seule. La phase 5t a réappris ces réglages avec le Hard v3.
4. La majorité comptée à l'achat seulement, et selon le temps (phase 5n). En début de manche, le bot ne sait pas encore quelle couleur est l'objectif. Quand il achète, sa part de majorité compte avec un poids min(1, t / 240) ^ 0,5. Quand il vend, elle compte en entier, pour ne pas céder ses cartes objectif à bas prix.
5. La confiance par joueur (phases 3 et 5d). Le bot apprend, d'une manche à l'autre de la même partie, à quels joueurs se fier quand il lit leurs cotations.

Ce qu'il apprend en jouant s'arrête à la partie en cours : à qui se fier, et quel réglage choisir. Les modèles eux-mêmes, la lecture et les réglages, sont appris hors ligne, entre deux phases.

## Le parcours en cinq étapes

### 1. Un simulateur et une façon de mesurer (phases 0 et 1)

Avant d'écrire un bon bot, il fallait savoir le mesurer. Le gain d'une manche varie d'environ 70 $ d'une donne à l'autre : une moyenne sur quelques parties ne dit rien. Chaque comparaison joue donc les mêmes donnes pour tous les bots (donnes dupliquées), et chaque gain vient avec son intervalle de confiance à 95 %. La phase 1 passe au temps continu, avec une seule cotation par joueur et un temps de réaction. La vitesse y pèse lourd : le sniper, qui ne fait que prendre les cotations mal placées, devient le deuxième meilleur bot.

### 2. La valeur des cartes (phases 2 et 3)

Le bot « marginal » de la phase 2 calcule ce que vaut une carte selon qui l'achète. Il gagne contre chaque adversaire du zoo, à 4 comme à 5 joueurs, et bat le bayésien, la référence d'alors, de 20,6 $ par manche. Il devient le bot de référence. La phase 3 lui ajoute la lecture du marché : le bot devine bien mieux l'objectif, mais gagne à peine plus. L'information arrive quand le marché est déjà presque mort.

### 3. Les exploiteurs (phases 4 à 5i)

Une recherche automatique trouve des adversaires qui battent le marginal quand il est en minorité à la table. Avec des réglages fixes, chaque bot a sa contre-stratégie. D'où le bot adaptatif de la phase 5, qui reconnaît la table et change de réglage. Chaque version corrige la faiblesse de la précédente et en rouvre une autre, comme à pierre-feuille-ciseaux. La phase 5f trouve pourquoi : l'entraînement jugeait un réglage au gain d'une seule copie, alors que le test jugeait l'ensemble des copies. La phase 5i remplace le test de minorité par une table mixte, où le candidat et la référence jouent avec des Hard simulés. C'est la règle d'entrée de toute la suite : un candidat est refusé si une seule référence fait nettement mieux que lui à cette table.

### 4. Se rapprocher du site (phases 5c à 5u)

Les journaux de vraies parties de Rasmus Suonio, 60 manches de son bot contre trois bots « Hard » de figgie.com, ont changé le projet. Le simulateur était loin du site : 53 échanges par manche sur figgie.com, entre 6 et 22 sur mes tables. J'ai ajouté la règle du site pour les cotations, puis un bot Hard simulé réglé sur ces manches (5c), recalé sur la part des offres prises (5j), et enfin le Hard v3 (5r). Ce dernier reçoit un indice de plus en plus sûr sur l'objectif, parce que les bots du site trouvent l'objectif au fil de la manche sans réagir à rien de public. Le rejeu des vraies manches « sur le papier », mon bot à la place de celui de Rasmus, donne une mesure qui ne dépend pas du simulateur pour le marché des autres.

### 5. Trois promotions (phases 5n, 5s et 5t)

Une fois la table mixte et le Hard simulé en place, trois candidats l'ont passée :
- la v4c « achat » (5n), qui ne compte plus sa majorité en entier à l'achat en début de manche ;
- `v4c_achat_v3` (5s), avec la lecture réapprise ;
- `v4c_achat_v4` (5t), avec les réglages réappris.

La phase 5u a ensuite testé la solidité de la dernière promotion.

## Les impasses et les règles d'arrêt

La plupart des phases n'ont promu aucun bot, et c'est une bonne partie de ce que j'ai appris. Dans les dernières phases, chaque plan fixait d'avance une règle d'arrêt, pour ne pas chercher jusqu'à trouver un chiffre qui plaise. Quelques exemples :
- 5g. Faire jouer toutes les copies au même réglage ne réduit pas ce que l'exploiteur leur prend : quand elles s'accordent, c'est sur le mauvais réglage. Je n'ai pas écrit de v4d sur cette idée.
- 5k. Une v4c qui n'achète rien la première minute gagne ses échanges, mais laisse la majorité aux autres. Elle est refusée.
- 5p. Mieux lire la couleur en fin de manche, réglé en simulation, ne fait pas mieux sur les vraies manches. La cause était dans le simulateur.
- 5q. Ajouter le consensus des offres d'achat au réglage du Hard simulé éloigne le reste de son marché du site. Aucun Hard n'est retenu.
- 5u. Un Hard qui ne paie plus trop cher les cartes hors objectif n'est pas plus proche du site au total. Le Hard v3 reste.

## Les chiffres clés

### Les promotions

Écart nouveau bot moins ancienne référence, en dollars par manche, intervalle à 95 %. Les phases 5n à 5t le mesurent à la table mixte, au tournoi complet (300 donnes de 10 manches, règle du site). Le simulateur et les bots changent d'une phase à l'autre, donc ces écarts ne s'additionnent pas.

| Phase | Nouveau bot | Ancienne référence | 4 joueurs | 5 joueurs |
|---|---|---|---|---|
| 2 | marginal | bayésien (seul face à trois) | +20,6 [+18,6 ; +22,6] | +21,7 [+19,5 ; +23,9] |
| 5n | v4c « achat » | marginal | +18,54 [+17,43 ; +19,65] | +14,42 [+13,43 ; +15,42] |
| 5s | `v4c_achat_v3` | v4c « achat » | +10,33 [+9,74 ; +10,93] | +10,96 [+10,40 ; +11,52] |
| 5t | `v4c_achat_v4` | `v4c_achat_v3` | -0,47 [-1,07 ; +0,12] | +5,75 [+5,22 ; +6,29] |

Sources : les docs des phases 2, 5n, 5s et 5t. Dans les docs de phase, ces écarts sont écrits dans l'autre sens, référence moins candidat.

### Le bot figé contre chaque adversaire

Au tournoi complet de la phase 5t, seul face à trois copies d'un même adversaire, en dollars par manche :

| Adversaire | 4 joueurs | 5 joueurs |
|---|---|---|
| Hard v3 (le plus proche du site) | +55,37 [+54,50 ; +56,23] | +50,67 [+49,95 ; +51,40] |
| heuristique | +45,05 [+43,87 ; +46,23] | +42,28 [+41,35 ; +43,22] |
| Hard de la phase 5c | +35,82 [+34,88 ; +36,77] | +32,65 [+31,87 ; +33,43] |
| sniper | +32,95 [+32,12 ; +33,77] | +31,80 [+31,15 ; +32,46] |
| bayésien | +32,08 [+31,07 ; +33,08] | +33,25 [+32,18 ; +34,32] |
| Hard recalé (5j) | +14,79 [+13,74 ; +15,83] | +11,96 [+11,09 ; +12,82] |
| marginal | +12,34 [+11,84 ; +12,85] | +9,99 [+9,50 ; +10,48] |

Il gagne contre chacun, avec un intervalle entier au-dessus de 0. Son adversaire le plus dur est le marginal de la phase 2.

### La solidité de la dernière promotion

En phase 5u, j'ai remplacé le Hard v3 de la table mixte par un Hard qui ne paie plus trop cher les cartes hors objectif. `v4c_achat_v4` passe toujours la règle d'entrée, mais il ne fait plus que jeu égal avec `v4c_achat_v3` : +0,26 $ [-0,73 ; +1,26] à 4 joueurs et +0,55 $ [-0,33 ; +1,44] à 5. Son avance de la phase 5t à 5 joueurs dépend donc du Hard simulé qui remplit la table.

### Les vraies manches, rejouées sur le papier

Les 60 manches de Rasmus, rejouées avec chaque bot à la place du sien, majorité estimée comprise. Le score est ce que le bot gagne de plus que le vrai bot de Rasmus sur la même manche (`resultats/phase5v/rejeu_papier.txt`). L'écart avec le bot figé est apparié manche par manche, sur les mêmes mains possibles des autres (`resultats/phase5v/ecarts_papier.txt`).

| Bot | Score par manche | Bot figé moins ce bot |
|---|---|---|
| `v4c_achat_v4` (figé) | +0,37 [-14,72 ; +15,47] | |
| `v4c_achat_v3` | -9,37 [-25,09 ; +6,35] | +9,74 [+4,00 ; +15,49] |
| v4c « achat » | -18,21 [-29,49 ; -6,93] | +18,58 [+5,10 ; +32,06] |
| bayésien | -55,20 [-70,68 ; -39,72] | +55,57 [+38,78 ; +72,37] |
| marginal | -55,61 [-72,24 ; -38,98] | +55,99 [+40,22 ; +71,75] |

Sur le papier, le bot figé fait à peu près jeu égal avec le bot de Rasmus. En écart apparié, il fait mieux que chacun des bots de référence précédents. Le rejeu est optimiste : chaque prise est servie, et les bots du site ne réagissent pas à ce que fait le mien. Les Hard v3, contre lesquels le bot a appris ses réglages, ont eux-mêmes été réglés sur ces 60 manches : la mesure n'est donc pas indépendante de l'entraînement.

## Rejouer une vraie manche

```bash
cd projets/bot-figgie
python3 -m figgie.reel --story 3                     # la manche 3, rejouée par le bot figé
python3 -m figgie.reel --story 3 --bot v4c_achat_v3  # la même, par un autre bot
```

La commande prend une des 60 manches (de 0 à 59) et la rejoue sur le papier au siège de Rasmus. Elle garde la mémoire des manches précédentes de la même session, comme dans le rejeu complet, et affiche trois choses. D'abord, ce que la lecture du bot croit de la vraie couleur objectif à 0, 60, 120, 180 et 239 s, vue du siège de Rasmus avec les vrais échanges. Ensuite, chacune de ses prises, avec l'instant, la couleur, le prix et le siège d'en face. Enfin, son score sur la manche. Sur la manche 3, l'objectif est le trèfle. La lecture lui donne 49 % au départ, 41 % à 2 minutes, puis 100 % dès 3 minutes. Le bot fait 14 prises : il achète un trèfle à 8 $ à 62 s, vend un trèfle à 20 $ à 198 s, et vend surtout des piques et des carreaux à 3 ou 4 $. Il finit à +10,95 $ de plus que le bot de Rasmus.

Un test vérifie qu'une manche racontée donne exactement le score, le nombre de prises et la lecture du rejeu complet. Il attrape quatre erreurs volontaires : oublier la mémoire de la session, lire la manche sans les précédentes, tirer d'autres mains possibles des autres, et ignorer le modèle de lecture du bot. La commande lit seulement les journaux déjà présents dans `donnees/rasmus`. Elle ne se connecte jamais à figgie.com.

## Ce que j'en retiens

Mesurer avant d'améliorer. Sans donnes dupliquées et sans intervalles, la moitié de mes « progrès » auraient été du bruit.

Ce que mesure l'entraînement doit être ce que mesure le test. Jusqu'à la phase 5f, le bot apprenait au gain d'une seule copie et se faisait juger sur l'ensemble des copies.

Un score qui oublie une partie du jeu favorise les bots qui l'oublient aussi. Sans la majorité, le rejeu des vraies manches plaçait le bayésien devant pendant deux phases.

Le simulateur décide de ce qu'on apprend. Changer de Hard simulé a changé des verdicts dès la phase 5j. Le dernier gain à 5 joueurs disparaît quand ce Hard change, alors que le bot n'a pas changé.

Une règle d'arrêt fixée d'avance fait gagner du temps. Elle a arrêté plusieurs pistes, dont celles des phases 5g, 5p, 5q et 5u, qui auraient pu tourner des jours.

## Limites

Tous les adversaires des tournois sont des bots que j'ai écrits. Le Hard simulé et la lecture du site viennent d'une seule table réelle à 4 joueurs, contre le bot de Rasmus, sur 60 manches. Rien ne dit que le site se comporte de la même façon à 5 joueurs. Aucun chiffre ne mesure le niveau du bot face à des humains.

Le bot ne joue pas sur figgie.com. Le site ne publie pas de conditions d'utilisation et ne dit rien des bots, et je n'automatiserai aucune partie sans un accord écrit de Jane Street. La phase 6 l'attend.

Tous ces chiffres sont mesurés sur le papier ou contre des bots simulés. Ce ne sont pas des gains réels sur figgie.com.

## Reproduire

```bash
cd projets/bot-figgie
git checkout version-finale-figgie
python3 -m unittest                                                  # les 152 tests, environ 8 s
python3 -m figgie.reel --paper v4c_achat_v4 v4c_achat_v3 v4c_achat marginal bayesien --majority \
  > resultats/phase5v/rejeu_papier.txt                               # environ 25 s
PYTHONPATH=. python3 resultats/phase5v/ecarts_papier.py > resultats/phase5v/ecarts_papier.txt
python3 -m figgie.reel --story 3
```

Les tournois de chaque phase se relancent avec les commandes de sa doc.

<!-- Page générée par `python -m seuil regler`. Pour changer le texte, modifier src/seuil/scenarios.md. -->
# Quatre scénarios, et ce qu'ils coûtent

> **Les données sont simulées** (AMLworld, IBM). Un bon réglage ici ne prouve rien sur une vraie banque.

Un scénario de surveillance a un seuil. Plus il est bas, plus on voit de blanchiment, et plus on ouvre de dossiers. Je mesure ici les deux côtés pour quatre scénarios, seuls puis combinés, sur le jeu HI-Small. Le réglage que je retiens est [à la fin](#le-réglage-retenu).

Réponses courtes :

1. **Tout voir coûte trop cher.** Au plus permissif, les quatre scénarios ensemble détectent 193 réseaux sur 195, mais ouvrent 20 000 dossiers par jour. C'est 32 % des comptes actifs.
2. **Compte de passage est le plus efficace des quatre** entre 200 et 2 000 dossiers par jour. Au-delà, c'est Collecte.
3. **Combiner n'apporte un avantage net qu'à partir de 3 000 dossiers par jour.** À 200, 300 et 500, la meilleure combinaison est Compte de passage tout seul.

![Part des réseaux détectés selon le nombre de dossiers ouverts par jour, pour chaque scénario seul, la meilleure combinaison et les comptes les plus actifs](courbe.png)

## Les règles du jeu

- **Un dossier** est un compte signalé au moins une fois entre le 5 et le 10 septembre, quel que soit le nombre d'alertes. Je divise par six pour obtenir des dossiers par jour.
- **Un réseau** est un groupe de tentatives reliées par des comptes communs ([pourquoi](../schemas/README.md#4-les-tentatives-sont-elles-indépendantes-)). Il est détecté si une de ses tentatives l'est. Il y en a 195 actifs dans la fenêtre, pour 308 tentatives. Le plus gros en compte 22.
- **Une tentative est détectée** si une de ses transactions fait partie de celles qui ont déclenché l'alerte. Une alerte sur le bon compte pour une autre raison ne compte pas.
- **Tentatives complètes et tronquées** sont comptées à part. Les 102 tronquées continuent après le 10 septembre, donc je n'en vois qu'une partie. Les 206 autres sont complètes.

| Scénario | Se déclenche quand | Seuil réglable |
|---|---|---|
| Montant élevé | un compte envoie une grosse somme en une fois | montant |
| Dispersion | un compte paie beaucoup de comptes différents en 96 heures | nombre de destinataires |
| Collecte | un compte est payé par beaucoup de comptes différents en 96 heures | nombre d'émetteurs |
| Compte de passage | un compte reçoit une somme et en renvoie une égale à 5 % près dans les 96 heures | cette somme |

Chaque seuil a 12 crans, plus « désactivé ». Je les ai espacés pour que le nombre de dossiers baisse régulièrement d'un cran à l'autre. J'ai resserré ceux de Compte de passage après une première lecture des résultats, car l'écart entre 10 000 $ et 20 000 $ était trop grand.

| Scénario | Crans, du plus permissif au plus strict |
|---|---|
| Montant élevé | 10 000 · 50 000 · 100 000 · 500 000 · 1 000 000 · 2 000 000 · 5 000 000 · 10 000 000 · 20 000 000 · 50 000 000 · 100 000 000 · 500 000 000 |
| Dispersion | 3 · 4 · 5 · 6 · 7 · 8 · 9 · 10 · 12 · 14 · 16 · 20 |
| Collecte | 3 · 4 · 5 · 6 · 8 · 10 · 12 · 15 · 20 · 25 · 40 · 60 |
| Compte de passage | 100 · 1 000 · 2 000 · 5 000 · 10 000 · 15 000 · 20 000 · 30 000 · 50 000 · 100 000 · 200 000 · 500 000 |

**Comptes exclus.** 15 comptes ont eu 100 contreparties ou plus du 1er au 4 septembre. Ils déclencheraient Dispersion, Collecte et Compte de passage en permanence, donc je les en retire. Cela ne touche aucune tentative (0), mais 375 des 1 155 transactions de blanchiment hors tentative de la fenêtre (32 %) partent de ces comptes. C'est un vrai angle mort.

## Le plafond de chaque scénario

Ce que chacun voit à son cran le plus permissif, et ce que ça coûte.

| Scénario | Cran 1 | Dossiers par jour | Pour 10 000 comptes actifs | Réseaux (sur 195) | Part, intervalle à 95 % | Tentatives complètes (sur 206) | Tronquées (sur 102) | Hors tentative (sur 1 155) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Montant élevé | 10 000 $ | 8 089 | 1 284 | 154 | 79 % [73 ; 84] | 139 | 81 | 127 |
| Dispersion | 3 | 7 958 | 1 263 | 145 | 74 % [68 ; 80] | 140 | 76 | 84 |
| Collecte | 3 | 9 446 | 1 499 | 172 | 88 % [83 ; 92] | 178 | 84 | 541 |
| Compte de passage | 100 $ | 2 358 | 374 | 109 | 56 % [49 ; 63] | 133 | 36 | 36 |
| Les quatre ensemble |  | 20 000 | 3 174 | 193 | 99 % [96 ; 100] | 200 | 100 | 684 |

- Montant élevé voit peu de réseaux tant que son seuil dépasse 20 000 $, puis sa courbe monte presque à la verticale. Les sommes blanchies par le simulateur sont surtout en dessous. À 20 000 $, il ouvre déjà près de 6 000 dossiers par jour.
- Compte de passage a le plafond le plus bas, mais il l'atteint avec trois à quatre fois moins de dossiers que les autres.
- Le blanchiment hors tentative est surtout vu par Collecte.

## La courbe

Pour chaque budget, la combinaison qui détecte le plus de réseaux parmi les 28 561 possibles. À égalité, celle qui ouvre le moins de dossiers. Un tiret veut dire « désactivé ».

| Budget (dossiers par jour) | Montant élevé | Dispersion | Collecte | Compte de passage | Dossiers par jour | Pour 10 000 comptes | Réseaux | Tentatives complètes | Tronquées | Plus gros réseau vu |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 50 | – | 16 | – | 500 000 $ | 45 | 7 | **13** (7 %) | 11 | 3 | non |
| 100 | – | 14 | – | 500 000 $ | 81 | 13 | **19** (10 %) | 20 | 4 | non |
| 200 | – | – | – | 15 000 $ | 184 | 29 | **52** (27 %) | 50 | 16 | oui |
| 300 | – | – | – | 10 000 $ | 284 | 45 | **72** (37 %) | 82 | 24 | oui |
| 500 | – | – | – | 5 000 $ | 483 | 77 | **91** (47 %) | 105 | 32 | oui |
| 1 000 | – | 16 | 8 | 5 000 $ | 924 | 147 | **108** (55 %) | 119 | 39 | oui |
| 1 500 | – | 9 | 8 | 5 000 $ | 1 387 | 220 | **119** (61 %) | 128 | 48 | oui |
| 2 000 | – | 9 | 8 | 2 000 $ | 1 860 | 295 | **125** (64 %) | 138 | 50 | oui |
| 3 000 | – | 7 | 8 | 1 000 $ | 2 913 | 462 | **139** (71 %) | 152 | 58 | oui |
| 5 000 | – | 9 | 4 | 1 000 $ | 4 803 | 762 | **152** (78 %) | 165 | 73 | oui |

Le nombre de comptes actifs est de 378 133. Tous les points de la courbe sont dans [courbe.csv](courbe.csv).

- Montant élevé est désactivé à tous ces budgets : les autres font mieux pour le même prix.
- Dans la figure, le seuil d'un scénario seul est libre, alors que la combinaison ne peut utiliser que ses crans. C'est pourquoi Compte de passage passe parfois au-dessus d'elle entre 120 et 480 dossiers par jour.

## Par schéma

Tentatives détectées par la meilleure combinaison, selon le budget en dossiers par jour.

| Schéma | Tentatives actives | 300 | 500 | 750 | 1 000 | 1 500 |
|---|---:|---:|---:|---:|---:|---:|
| FAN-OUT | 38 | 4 | 7 | 8 | 8 | 16 |
| FAN-IN | 35 | 2 | 4 | 11 | 19 | 19 |
| SCATTER-GATHER | 43 | 23 | 26 | 27 | 28 | 31 |
| GATHER-SCATTER | 46 | 22 | 24 | 24 | 25 | 29 |
| CYCLE | 47 | 14 | 23 | 23 | 24 | 25 |
| BIPARTITE | 29 | 5 | 7 | 8 | 8 | 10 |
| STACK | 36 | 26 | 31 | 31 | 31 | 31 |
| RANDOM | 34 | 10 | 15 | 15 | 15 | 15 |
| Ensemble | 308 | 106 | 137 | 147 | 158 | 176 |

Compte de passage voit bien les schémas où l'argent traverse un compte : STACK, SCATTER-GATHER, GATHER-SCATTER, CYCLE. Il est presque aveugle à FAN-IN et FAN-OUT, où rien ne ressort. C'est l'ajout de Collecte qui fait apparaître FAN-IN.

## Le surapprentissage

Choisir le meilleur de 28 561 réglages flatte forcément le résultat. Pour mesurer de combien, je règle sur une moitié des réseaux tirée au hasard, je mesure sur l'autre, et je recommence 200 fois.

Je compare aussi à deux repères qui ouvrent exactement le même nombre de dossiers. Le repère 1 est le meilleur scénario seul. Le repère 2 prend les comptes qui font le plus de transactions. Entre crochets, l'étendue qui contient 95 % des tirages.

| Budget | Sur la moitié réglée | Sur l'autre moitié | Repère 1 (tous réseaux) | Écart au repère 1, en points | Écart au repère 2, en points |
|---:|---:|---:|---|---:|---:|
| 50 | 6,6 % | 6,4 % | Dispersion (4,2 %) | +3,2 [+0,7 ; +6,1] | +3,2 [−1,0 ; +8,2] |
| 100 | 9,7 % | 9,4 % | Dispersion (7,4 %) | +2,6 [−0,6 ; +9,2] | +4,9 [−1,0 ; +10,2] |
| 200 | 26,3 % | 27,0 % | Compte de passage (26,7 %) | 0,0 [0,0 ; 0,0] | +20,0 [+12,2 ; +25,5] |
| 300 | 36,5 % | 37,4 % | Compte de passage (36,9 %) | 0,0 [0,0 ; 0,0] | +26,6 [+19,4 ; +33,2] |
| 500 | 46,5 % | 46,9 % | Compte de passage (46,7 %) | 0,0 [0,0 ; 0,0] | +30,9 [+23,5 ; +37,3] |
| 1 000 | 55,8 % | 53,6 % | Compte de passage (50,8 %) | +2,6 [−3,1 ; +7,1] | +28,5 [+21,4 ; +35,8] |
| 1 500 | 61,2 % | 59,3 % | Compte de passage (53,3 %) | +5,7 [−1,0 ; +10,2] | +26,3 [+19,3 ; +34,5] |
| 2 000 | 64,9 % | 61,1 % | Compte de passage (54,4 %) | +6,7 [0,0 ; +12,3] | +23,7 [+15,3 ; +31,2] |
| 3 000 | 71,9 % | 69,2 % | Collecte (57,7 %) | +13,6 [+7,4 ; +19,1] | +23,6 [+16,2 ; +31,4] |
| 5 000 | 79,0 % | 75,1 % | Collecte (67,5 %) | +8,8 [+2,8 ; +14,2] | +21,2 [+14,7 ; +28,6] |

- La perte entre les deux moitiés reste sous 4 points. Quatre seuils ne suffisent pas à apprendre par cœur 195 réseaux.
- Face au repère 1, l'avantage de la combinaison est nul ou non démontré jusqu'à 2 000 dossiers par jour, sauf à 50. Il devient net à 3 000.
- Face au repère 2, l'avantage est net à partir de 200 dossiers par jour.

## Le plus petit écart détectable

Le test final comparera le réglage aux deux repères. Voici le plus petit écart qu'il pourrait établir 8 fois sur 10, en points de réseaux détectés. Je ne connais pas le nombre de réseaux du jeu de test, que je n'ai pas ouvert. Je donne donc deux cas : autant qu'ici (195), ou environ 1 450 si les réseaux augmentent comme le nombre de tentatives annoncé.

| Budget | Repère 1 : écart attendu | détectable avec 195 | détectable avec 1 450 | Repère 2 : écart attendu | détectable avec 195 | détectable avec 1 450 |
|---:|---:|---:|---:|---:|---:|---:|
| 50 | +3,2 | 3,7 | 1,4 | +3,2 | 5,9 | 2,2 |
| 100 | +2,6 | 3,4 | 1,3 | +4,9 | 6,7 | 2,5 |
| 200 | 0,0 | même réglage | même réglage | +20,0 | 9,4 | 3,4 |
| 300 | 0,0 | même réglage | même réglage | +26,6 | 10,2 | 3,7 |
| 500 | 0,0 | même réglage | même réglage | +30,9 | 11,2 | 4,1 |
| 1 000 | +2,6 | 6,5 | 2,4 | +28,5 | 11,8 | 4,3 |
| 1 500 | +5,7 | 8,6 | 3,2 | +26,3 | 11,6 | 4,3 |
| 2 000 | +6,7 | 7,5 | 2,8 | +23,7 | 11,7 | 4,3 |
| 3 000 | +13,6 | 10,4 | 3,8 | +23,6 | 11,5 | 4,2 |
| 5 000 | +8,8 | 6,5 | 2,4 | +21,2 | 11,6 | 4,3 |

L'écart attendu est celui de la moitié non réglée, pas celui du réglage.

- **Face au repère 2, le test devrait conclure** dès 200 dossiers par jour, dans les deux cas.
- **Face au repère 1, tout dépend du budget.** À 200, 300 et 500, la combinaison et le repère 1 sont le même réglage : l'écart vaut zéro, quelle que soit la taille du test. À 1 000, l'écart attendu est au ras de ce qui est détectable avec 1 450 réseaux. À partir de 1 500, il est au-dessus. Avec seulement 195 réseaux, il faudrait aller jusqu'à 3 000.
- **À 50 et 100, le test pourrait conclure** avec 1 450 réseaux, mais le réglage ne voit que 7 à 10 % des réseaux.

## Le réglage retenu

**1 000 dossiers par jour**, avec Montant élevé désactivé, Dispersion à 16 destinataires, Collecte à 8 émetteurs et Compte de passage à 5 000 $. Il ouvre en fait 924 dossiers par jour, soit 147 pour 10 000 comptes actifs sur la fenêtre.

À 500, Compte de passage seul ne voit que 4 tentatives FAN-IN sur 35. Le réglage retenu en voit 19. J'accepte presque deux fois plus de dossiers (924 par jour au lieu de 483) pour couvrir ce schéma. En réseaux, le gain est plus modeste : 108 au lieu de 91.

C'est la couverture de FAN-IN qui justifie ce choix, pas le gain en réseaux : à nombre de dossiers égal, l'avantage en réseaux sur Compte de passage seul n'est pas démontré à ce budget. Le réglage est figé à partir d'ici.

## Limites

- Les résultats de la courbe sont mesurés sur les réseaux qui ont servi à la régler. Seul le test final, sur une autre simulation, comptera.
- Le bon score de Compte de passage vient en partie du simulateur, qui fait suivre presque la même somme d'un compte à l'autre. Un vrai blanchisseur peut fractionner ou attendre plus de 96 heures.
- L'étendue des tirages montre la variation entre moitiés de HI-Small. Ce n'est pas l'incertitude sur une autre banque.
- Les intervalles des plafonds supposent des réseaux indépendants. Ils ne partagent aucun compte, mais ils sortent tous du même simulateur.
- Les seuils ne sont pas des seuils réglementaires, et un dossier n'est pas une déclaration de soupçon.

## Refaire la page

```bash
python -m seuil charger
python -m seuil regler
```

Les tests vérifient que les scénarios donnent les mêmes alertes sans les étiquettes ni le mode de paiement, que couper les données à une date ne change aucune alerte antérieure, et que des réglages tirés au hasard donnent les mêmes effectifs qu'un calcul direct.

Données : AMLworld, jeu HI-Small, IBM ([Kaggle](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml)), sous licence CDLA-Sharing-1.0.

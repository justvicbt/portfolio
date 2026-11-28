# Phase 5u : un Hard v4, avec une valeur qui donne moins aux couleurs peu probables

*English version: [phase5u.en.md](phase5u.en.md)*

Le Hard v3 est le bot simulé qui imite le site depuis la phase 5r. Il remplit la table mixte des tournois et joue aux tables d'entraînement de la phase 5t. Il a un défaut noté dès la phase 5r : il prend trop d'offres hors objectif à 4-6 $. Sur le site, 6 % de ces offres sont prises, contre 14 % pour le Hard v3. Dans cette phase, j'ajoute au Hard un paramètre de forme pour sa valeur des cartes, puis je le règle de nouveau sur la table réelle.

Résultat : le Hard réglé ne prend plus trop d'offres à 4-6 $, mais il n'est pas plus proche du site au total, sur des manches qu'aucune recherche n'a vues. La règle d'arrêt s'applique : le Hard v3 reste celui de la table mixte. J'ai quand même utilisé ce Hard pour un test de robustesse, et c'est le résultat important de la phase. Quand il remplit la table mixte, `v4c_achat_v4` passe toujours la règle d'entrée. En revanche, son avance de 6,14 $ par manche à 5 joueurs sur `v4c_achat_v3` disparaît : -0,55 $ [-1,44 ; +0,33]. Ces chiffres sont mesurés contre des bots simulés, pas sur le site.

## Le paramètre de forme

Le Hard donne à chaque couleur la valeur base + goal_worth × P, où P est la probabilité que la couleur soit l'objectif. Une couleur à 30 % vaut donc encore 1 + 16 × 0,3 = 5,80 $ avec les réglages du Hard v3, et il prend encore des offres de vente à 4 ou 5 $ sur cette couleur. J'ajoute un exposant γ (`worth_power`) : la valeur devient base + goal_worth × P^γ. À γ = 1, c'est exactement le Hard v3. Au-dessus de 1, une couleur peu probable vaut moins, et une couleur sûre (P = 1) garde sa valeur.

Un seul seam, écrit en TDD : la valeur des cartes du Hard. Le test vérifie quatre choses. À γ = 1, les valeurs sont celles du Hard v3. À γ = 2, chaque valeur vaut base + goal_worth × P². Une couleur peu probable perd plus d'un dollar. Et l'objectif, une fois l'indice sûr, garde sa pleine valeur. Il échouait avant le code. Il attrape trois erreurs volontaires : ignorer l'exposant, l'appliquer à toute la valeur au lieu de P seul, et l'appliquer à P × goal_worth. `figgie.calibrate` reçoit l'option `--shape`, qui ajoute γ ∈ {1 ; 1,5 ; 2 ; 3} à l'espace de recherche du Hard v3.

## La recherche au hasard

Comme en phase 5r : 3000 réglages tirés au hasard, chacun mesuré sur 30 manches entre 4 Hard (graine 31, règle du site), puis les 10 meilleurs revérifiés sur 90 autres manches (graine 32). L'écart au site est la somme des écarts mis à l'échelle, avec les parts d'offres prises par tranche de prix et le consensus. La recherche a pris 4 min.

Le meilleur réglage a un écart de 29,47, plus mauvais que celui du Hard v3 (23,48 sur la même graine 32). Il échange beaucoup trop peu : 4,65 échanges par paire de joueurs, contre 9,44 sur le site. L'espace avec γ est 4 fois plus grand, et 3000 tirages n'ont pas retrouvé un réglage aussi bon que le Hard v3 (`resultats/phase5u/calibration_hard_v4.md`).

## Autour du Hard v3

Je suis donc reparti du Hard v3, en ne faisant varier que γ, goal_worth et base : γ ∈ {1 ; 1,5 ; 2 ; 3}, goal_worth ∈ {12 ; 16 ; 20 ; 25 ; 30}, base ∈ {0 ; 1 ; 2 ; 3}, soit 80 réglages, mesurés comme à la revérification (90 manches, graine 32).

| Meilleur réglage à chaque γ (graine 32) | écart au site |
|---|---|
| γ = 1 (le Hard v3 : goal_worth 16, base 1) | 23,48 |
| **γ = 1,5 (goal_worth 20, base 1)** | **19,43** |
| γ = 2 (goal_worth 25, base 2) | 21,21 |
| γ = 3 (goal_worth 30, base 3) | 51,61 |

Le réglage γ = 1,5 est le meilleur des 80, mais il est choisi sur cette graine même : son écart y est un peu flatteur (`resultats/phase5u/autour_v3.txt`).

## Sur des manches jamais vues

La règle d'arrêt était fixée dans le plan : le réglage retenu doit avoir un écart plus petit que le Hard v3 sur des manches qu'aucune recherche n'a vues. Les deux réglages ont joué les mêmes 600 manches entre 4 Hard, sur quatre graines.

| Graine (600 manches) | Hard v3 | γ = 1,5 |
|---|---|---|
| 33 | 22,90 | 22,16 |
| 34 | 22,31 | 22,65 |
| 35 | 22,61 | 22,82 |
| 36 | 23,07 | 23,42 |
| moyenne | 22,72 | 22,76 |

Le nouveau réglage passe sous le Hard v3 sur la graine 33 seulement, et pas sur les trois autres. En moyenne, les deux font jeu égal. La règle d'arrêt s'applique : le Hard v3 reste le Hard de la table mixte.

Le détail mesure par mesure, sur la graine 33, montre où le gain se perd (`resultats/phase5u/comparaison.txt`) :

| Mesure | figgie.com | Hard v3 | γ = 1,5 |
|---|---|---|---|
| part des offres hors objectif prises à 4-6 $ | 0,06 | 0,14 | **0,07** |
| échanges par paire de joueurs | 9,44 | 6,02 | 7,04 |
| meilleure offre d'achat hors objectif | 5 $ | 4 $ | 3 $ |
| part des offres sur l'objectif prises à 7-10 $ | 0,12 | 0,09 | 0,06 |

Le défaut visé est corrigé, et le Hard échange un peu plus. Mais il propose moins cher pour les cartes hors objectif, et il achète moins l'objectif à 7-10 $. Avec γ = 1,5 et goal_worth 20, une couleur à 50 % vaut 8,07 $ au lieu de 9 $ : l'exposant baisse aussi les couleurs assez probables, qui sont souvent l'objectif. Au total, ce que le Hard gagne d'un côté, il le perd de l'autre.

## Le test de robustesse

Le Hard γ = 1,5 ne remplace pas le Hard v3, mais il peut répondre à une question laissée ouverte en phase 5t. Une part des gains de `v4c_achat_v4` vient-elle de ce que le Hard v3 paie trop cher les cartes hors objectif ? J'ai rejoué le tournoi réduit de la phase 5t avec deux changements : ce Hard remplit la table mixte, et il s'ajoute aux adversaires seuls. Ce sont les mêmes donnes, la même commande, et rien n'est promu ni remplacé. Le tournoi a pris 3 h 10 sur 10 cœurs. Les Hard de la classe `HardBotShaped` (nom `hard_simule_forme`) servent seulement à ce test.

`v4c_achat_v4` passe la règle d'entrée à 4 et à 5 joueurs. Toutes les références ont leur intervalle entier sous 0, sauf `v4c_achat_v3`, dont l'intervalle contient 0 aux deux tailles. En écart référence moins candidat, en dollars par manche :

| Référence | 4 j., Hard v3 (5t) | 4 j., Hard γ | 5 j., Hard v3 (5t) | 5 j., Hard γ |
|---|---|---|---|---|
| `v4c_achat_v3` | +0,60 [-0,39 ; +1,60] | -0,26 [-1,26 ; +0,73] | -6,14 [-7,13 ; -5,14] | **-0,55 [-1,44 ; +0,33]** |
| v4c « achat » | -10,77 [-11,79 ; -9,74] | -4,74 [-5,76 ; -3,72] | -15,62 [-16,49 ; -14,75] | -8,07 [-8,97 ; -7,17] |
| v4c qui se tait | -13,27 [-14,56 ; -11,97] | -8,52 [-9,65 ; -7,39] | -16,30 [-17,21 ; -15,39] | -11,09 [-12,11 ; -10,07] |
| v4c au temps | -14,54 [-15,52 ; -13,57] | -7,75 [-8,86 ; -6,64] | -18,09 [-19,11 ; -17,07] | -12,71 [-13,62 ; -11,80] |
| v4c | -16,70 [-17,99 ; -15,40] | -11,35 [-12,63 ; -10,06] | -14,86 [-16,02 ; -13,71] | -9,98 [-11,03 ; -8,94] |

Contre trois copies d'un même Hard, le candidat gagne +43,62 $ [+42,02 ; +45,22] par manche face au Hard γ à 4 joueurs, contre +55,77 $ face au Hard v3. À 5 joueurs, c'est +42,74 $ [+41,33 ; +44,15] contre +50,03 $. Les autres adversaires seuls donnent exactement les chiffres de la 5t : seule la table mixte change avec le Hard qui la remplit.

Avec un Hard qui ne paie plus trop cher les cartes hors objectif à 4-6 $, l'avance de `v4c_achat_v4` sur les autres v4c fond de 30 à 56 %. Face à `v4c_achat_v3`, son avance à 5 joueurs disparaît. Le gain de la phase 5t à 5 joueurs tient donc au Hard qui remplit la table mixte. Seul ce Hard change entre les deux tournois, mais je ne sais pas laquelle de ses différences avec le Hard v3 compte le plus.

## Le bot progresse-t-il ?

Il n'y a pas de nouveau candidat dans cette phase, donc pas de progrès à mesurer. Le Hard v4 ne remplace pas le Hard v3, et `v4c_achat_v4` reste le bot de référence : il passe la règle d'entrée avec les deux Hard, et à la table mixte il ne fait jamais moins bien que `v4c_achat_v3`. Mais le test de robustesse change la lecture de la phase 5t. Avec ce Hard, `v4c_achat_v4` et `v4c_achat_v3` font jeu égal aux deux tailles, et l'avantage de la 5t à 5 joueurs n'est pas robuste.

## Limites

Le Hard γ n'est pas plus proche du site que le Hard v3. Le test de robustesse change donc d'adversaire sans passer à un adversaire plus juste. Il montre que le gain de la 5t dépend du Hard, pas lequel des deux résultats est le bon.

Je n'ai joué que le tournoi réduit, 100 donnes, et pas le tournoi complet.

Le Hard et sa forme viennent d'une seule table réelle à 4 joueurs, contre le bot de Rasmus, sur 60 manches.

Tout reste mesuré sur le papier ou contre des bots simulés. Ces chiffres ne sont pas des gains réels sur figgie.com.

## Reproduire

```bash
cd projets/bot-figgie
python3 -m unittest                                                  # les 151 tests, environ 7 s
python3 -m figgie.calibrate --settings 3000 --rounds 30 --keep 10 --lift --consensus --hint --shape \
  --out resultats/phase5u/calibration_hard_v4.json > resultats/phase5u/calibration_hard_v4.md
PYTHONPATH=. python3 resultats/phase5u/autour_v3.py > resultats/phase5u/autour_v3.txt
PYTHONPATH=. python3 resultats/phase5u/comparaison.py > resultats/phase5u/comparaison.txt         # graine 33
PYTHONPATH=. python3 resultats/phase5u/comparaison.py 34 > resultats/phase5u/comparaison_34.txt  # puis 35 et 36
python3 -m figgie.tournoi --site --candidates v4c_achat_v4 --rounds 10 --deals 100 --no-tables --filler hard_simule_forme \
  --opponents heuristique sniper bayesien marginal hard_simule hard_simule_v2 hard_simule_v3 hard_simule_forme --references \
  --mixed v4c_achat_v3 v4c_achat hard_simule_v2 bayesien marginal adaptatif_v3 adaptatif_v4b adaptatif_v4c \
          v4c_calme_60 v4c_vente_60 exploiteur exploiteur_lecteur vendeur parieur v4c_temps \
  --out resultats/phase5u/tournoi_forme.json
```

Sur 10 cœurs, la recherche prend 4 min et le tournoi 3 h 10. Les sorties sont dans `resultats/phase5u/`. Pour revenir exactement au code de cette phase : `git checkout phase5u-figgie`.

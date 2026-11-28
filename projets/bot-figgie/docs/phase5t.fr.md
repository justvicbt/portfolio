# Phase 5t : réapprendre les réglages de la v4c avec le Hard v3 et la nouvelle lecture

*English version: [phase5t.en.md](phase5t.en.md)*

En partie, la v4c choisit son réglage (écart entre ses prix d'achat et de vente, marge, et leur version de fin de manche) en comparant la table à 188 tables d'entraînement, réapprises en phase 5m. Ces tables avaient été jouées avec trois ingrédients qui ont changé depuis : le Hard simulé de la phase 5c, l'ancienne lecture du site, et une valeur des cartes sans le poids de majorité à l'achat de la phase 5n. Dans cette phase, je rejoue les mêmes 188 tables avec le Hard v3 de la phase 5r et avec le lecteur de `v4c_achat_v3`, le bot de référence depuis la phase 5s, puis je réapprends les réglages sur ces mesures.

Résultat : le nouveau bot, `v4c_achat_v4`, passe la règle d'entrée au tournoi réduit et au tournoi complet, à 4 et à 5 joueurs. À la même table que `v4c_achat_v3`, il fait jeu égal à 4 joueurs (+0,47 $ [-0,12 ; +1,07], écart référence moins candidat) et gagne 5,75 $ par manche de plus à 5 joueurs. Il devient le bot de référence. Ces gains sont mesurés contre des bots simulés, pas sur le site.

## Le diagnostic : les réglages actuels sont-ils encore les bons ?

Réapprendre coûte environ cinq heures de calcul. Avant, je voulais savoir si cela pouvait rapporter quelque chose. J'ai pris une table sur cinq parmi les 188, soit 38 tables, avec deux changements seulement : le Hard de la phase 5c y est remplacé par le Hard v3, et les réglages sont joués par un lecteur qui lit et pèse la majorité comme `v4c_achat_v3`. Chaque table est mesurée comme à l'entraînement : 40 donnes, parties de 3 manches, les 6 mêmes réglages. Le modèle actuel choisit ensuite un réglage à partir de 3 manches vues au réglage de départ, comme le fait le bot en partie.

La règle d'arrêt était fixée dans le plan : si le réglage choisi perdait moins de 1 $ par manche en moyenne face au meilleur réglage de chaque table, réapprendre ne pouvait presque rien rapporter, et je m'arrêtais.

| 38 tables, gain moyen par manche | |
|---|---|
| réglage fixe (celui de départ) | 12,54 $ |
| réglage choisi par le modèle actuel | 15,37 $ |
| meilleur réglage de chaque table | 18,77 $ |
| regret (meilleur moins choisi) | 3,40 $ [2,20 ; 4,59] |

Le meilleur réglage d'une table est le plus haut de 6 gains mesurés avec du bruit : il est un peu gonflé, et le regret aussi. En phase 5m, avec le même nombre de donnes, le modèle avait un regret de 1,40 $ sur ses propres tables. Ici, il est plus du double, et la règle d'arrêt ne s'appliquait pas. Le diagnostic a pris 57 min sur 10 cœurs (`resultats/phase5t/regret.txt`).

## Les tables rejouées

`figgie.adapt --v4t` reçoit trois options : `--signals`, la lecture du joueur des réglages ; `--buy-only`, le poids de majorité à l'achat seulement ; et `--hard`, le Hard simulé qui prend la place de celui de la phase 5c, aux mêmes places. Avec l'une d'elles, `--out` est obligatoire, pour ne jamais écraser un modèle existant. Le nouveau modèle va dans `modeles/adaptation_v4c_v3.json`, et aucun bot existant ne change.

Un seul seam, écrit en TDD : une nouvelle fonction `table_players` donne la graine, les adversaires et le joueur de chaque table d'entraînement. Le test vérifie que les 188 tables sont les mêmes qu'en phase 5m, Hard remplacé (94 places), et que c'est le lecteur demandé qui joue. Il échouait avant le code. Il attrape quatre erreurs volontaires : ignorer le Hard demandé, ignorer la lecture demandée, perdre le poids de majorité quand on donne une lecture, et rendre le Hard de la phase 5c quand on demande le Hard v3. Sur deux tables, le nouveau code redonne exactement les gains du diagnostic.

## Le critère

Je l'avais fixé dans le plan : en validation croisée, chaque table jugée par un modèle construit sur les 187 autres, le gain du réglage choisi moins celui du réglage fixe doit avoir un intervalle entier au-dessus de 0.

| Validation croisée, gain moyen par manche | phase 5m (Hard de la 5c, ancienne lecture) | phase 5t (Hard v3, lecture de la 5s) |
|---|---|---|
| réglage fixe | 9,76 $ | 10,02 $ |
| réglage choisi | 12,37 $ | 14,94 $ |
| meilleur réglage | 13,77 $ | 16,47 $ |
| choisi moins fixe | +2,61 $ [+2,08 ; +3,13] | **+4,92 $ [+3,84 ; +6,00]** |

Le critère est rempli. Sur ces mêmes 188 tables, qu'il n'a jamais vues, l'ancien modèle fait 13,34 $ par manche : le nouveau fait 1,61 $ [1,11 ; 2,10] de plus (`resultats/phase5t/ancien_modele.txt`). Ces deux mesures se font sur les tables d'entraînement elles-mêmes. Seul le tournoi dit si l'avantage tient ailleurs. Le réentraînement a pris 5 h 03 sur 10 cœurs.

## Le tournoi réduit

Le candidat `v4c_achat_v4` est `v4c_achat_v3` avec ce seul changement : le nouveau fichier de réglages. Il a joué le tournoi réduit de la phase 5s (10 manches, 100 donnes, règle du site, Hard v3 à la table mixte), avec en plus `v4c_achat_v3` parmi les références. Il passe la règle d'entrée aux deux tailles. Face à `v4c_achat_v3`, c'est une égalité à 4 joueurs, +0,60 $ [-0,39 ; +1,60], et une victoire à 5, -6,14 $ [-7,13 ; -5,14]. La règle refuse un candidat seulement si l'intervalle d'une référence est entier au-dessus de 0 : une égalité ne le refuse pas. Le tournoi a pris 3 h 14.

## Le tournoi complet

Comme en phase 5s : graine 1, 300 donnes de 10 manches, règle du site, et toutes les références de la 5s à la table mixte, plus `v4c_achat_v3`, soit 22 références. Le Hard v3 remplit la table mixte. Le tournoi a pris 12 h 07 sur 10 cœurs.

La règle d'entrée passe à 4 et à 5 joueurs. À 5 joueurs, les 22 références ont toutes leur intervalle entier sous 0. À 4 joueurs, 21 aussi, et celui de `v4c_achat_v3` contient 0. Les plus proches, en écart référence moins candidat, en dollars par manche :

| Référence | 4 j. | 5 j. |
|---|---|---|
| `v4c_achat_v3` (référence jusqu'ici) | +0,47 [-0,12 ; +1,07] | **-5,75 [-6,29 ; -5,22]** |
| v4c « achat » | -10,48 [-11,08 ; -9,87] | -15,35 [-15,89 ; -14,81] |
| v4c qui se tait | -12,89 [-13,59 ; -12,19] | -16,47 [-17,03 ; -15,90] |
| v4c vendeuse | -14,47 [-15,14 ; -13,81] | -18,19 [-18,77 ; -17,62] |
| v4c au temps | -14,54 [-15,12 ; -13,96] | -17,74 [-18,33 ; -17,16] |
| v4c | -16,35 [-17,11 ; -15,58] | -15,39 [-16,08 ; -14,71] |
| v4b | -18,08 [-18,96 ; -17,20] | -15,36 [-16,02 ; -14,71] |
| exploiteur lecteur | -47,38 [-48,39 ; -46,38] | -42,38 [-43,19 ; -41,57] |

Contre trois copies d'un même adversaire, comparé à `v4c_achat_v3` au tournoi complet de la phase 5s, sur les mêmes donnes (les deux mesures ne sont pas appariées, je ne donne donc pas d'intervalle pour l'écart) :

| Adversaire | v4c_achat_v4, 4 j. | v4c_achat_v3, 4 j. | v4c_achat_v4, 5 j. | v4c_achat_v3, 5 j. |
|---|---|---|---|---|
| Hard v3 | +55,37 | +54,52 | +50,67 | +50,41 |
| heuristique | +45,05 | +41,26 | +42,28 | +38,51 |
| sniper | +32,95 | +32,24 | +31,80 | +30,05 |
| bayésien | +32,08 | +32,18 | +33,25 | +33,87 |
| marginal | +12,34 [+11,84 ; +12,85] | +13,43 [+12,85 ; +14,00] | +9,99 | +10,03 |
| Hard recalé (5j) | +14,79 | +13,83 | +11,96 | +11,80 |
| Hard de la phase 5c | +35,82 | +33,78 | +32,65 | +32,39 |

Le gain monte surtout face à l'heuristique (+3,8 $ aux deux tailles). Face aux marginaux à 4 joueurs, il baisse d'environ 1,1 $. Tous les chiffres sont dans `resultats/phase5t/tournoi_complet.md`.

## Le bot progresse-t-il ?

Oui à 5 joueurs, et à 4 joueurs il ne recule pas de façon mesurable. `v4c_achat_v4` passe la règle d'entrée aux deux tailles, au tournoi réduit comme au tournoi complet. À la même table que `v4c_achat_v3`, il gagne 5,75 $ par manche de plus à 5 joueurs, et fait jeu égal à 4 joueurs. Face à chaque adversaire seul, il gagne autant ou plus à 0,7 $ près, sauf face aux marginaux à 4 joueurs (-1,1 $). Je le promeus : il devient le bot de référence, à la place de `v4c_achat_v3`.

Le gain est donc à 5 joueurs, alors que les seules données réelles viennent d'une table à 4. Je n'ai pas regardé pourquoi le nouveau modèle aide à 5 joueurs et pas à 4.

## Limites

Les tables d'entraînement, le tournoi et la table mixte jouent tous avec le Hard v3. Le bot réapprend donc ses réglages contre l'adversaire même qui le juge ensuite. Le Hard v3 paie trop cher les cartes hors objectif (phase 5s), et une part des gains en vient sans doute.

Les tables d'entraînement gardent telles quelles les versions précédentes du bot adaptatif (v3, v4 du 1er tour, v4b) : les v4 y lisent avec l'ancienne lecture. Je n'ai changé que le Hard et le joueur des réglages.

Le Hard v3 et la lecture viennent d'une seule table réelle à 4 joueurs, contre le bot de Rasmus, sur 60 manches. Rien ne dit que le site se comporte de la même façon à 5 joueurs, la taille où le nouveau bot gagne.

Tout reste mesuré sur le papier ou contre des bots simulés. Ces chiffres ne sont pas des gains réels sur figgie.com.

## Reproduire

```bash
cd projets/bot-figgie
python3 -m unittest                                                  # les 150 tests, environ 7 s
PYTHONPATH=. python3 resultats/phase5t/regret.py
python3 -m figgie.adapt --v4t 240,0.5 --buy-only --signals signaux_site_v3.json --hard hard_simule_v3 \
  --deals 40 --rounds 3 --arms 6,3,6,3 8,1,8,1 10,3,10,3 12,3,12,3 8,1,3,1 12,3,4,1 \
  --out modeles/adaptation_v4c_v3.json --report resultats/phase5t/entrainement_v4c_v3.json
PYTHONPATH=. python3 resultats/phase5t/ancien_modele.py
python3 -m figgie.tournoi --site --candidates v4c_achat_v4 --rounds 10 --deals 100 --no-tables --filler hard_simule_v3 \
  --opponents heuristique sniper bayesien marginal hard_simule hard_simule_v2 hard_simule_v3 --references \
  --mixed v4c_achat_v3 v4c_achat hard_simule_v2 bayesien marginal adaptatif_v3 adaptatif_v4b adaptatif_v4c \
          v4c_calme_60 v4c_vente_60 exploiteur exploiteur_lecteur vendeur parieur v4c_temps \
  --out resultats/phase5t/tournoi_reduit.json
python3 -m figgie.tournoi --site --candidates v4c_achat_v4 --rounds 10 --deals 300 --no-tables --filler hard_simule_v3 \
  --opponents heuristique sniper bayesien marginal hard_simule hard_simule_v2 hard_simule_v3 --references \
  --mixed v4c_achat_v3 v4c_achat hard_simule heuristique sniper bayesien marginal adaptatif_v3 adaptatif_v4b exploiteur \
          exploiteur_lecteur imitateur fondamentaliste fondamentaliste_35 vendeur mante parieur hard_simule_v2 \
          adaptatif_v4c v4c_calme_60 v4c_vente_60 v4c_temps \
  --out resultats/phase5t/tournoi_complet.json
```

Sur 10 cœurs, le diagnostic prend 57 min, le réentraînement 5 h 03, le tournoi réduit 3 h 14 et le tournoi complet 12 h 07. Les sorties sont dans `resultats/phase5t/`. Pour revenir exactement au code de cette phase : `git checkout phase5t-figgie`.

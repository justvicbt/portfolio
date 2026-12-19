# E04 — Le détecteur bat-il une règle simple et un ciblage de volatilité ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que les sections « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 18/12/2026 (brouillon de la session 2 complété). Choix validés par Victor le 18/12/2026 : métrique principale = écart apparié de drawdown avec IC (blocs de 250 jours) ; décision portée par le JM D+1 seul. **Statut : en attente de la validation finale et du commit par Victor.**
- **Hypothèses testées** : H9 (le détecteur apporte plus qu'un ciblage de volatilité), H17 (une règle simple fait aussi bien) ([registre](../hypotheses.md))
- **Pistes** : P31, référence du plan v2 ([pistes](../pistes.md))

## Question
Le jump model ou le HMM apportent-ils quelque chose que n'apportent pas déjà (a) une règle simple et (b) un ciblage de volatilité ? E03 rend la question plus pressante : le détecteur est sorti à temps en 2008, mais un indicateur de volatilité l'aurait peut-être fait aussi.

## Hypothèse et prédiction
Prédiction honnête, à réfuter : **le ciblage de volatilité obtient l'essentiel du gain sur le drawdown**. L'écart de drawdown JM − ciblage aura un IC qui contient zéro (H9 réfutée), et la règle 200 jours + volatilité fera jeu égal avec le JM (H17 non réfutée).

## Données
- Nasdaq-100 journalier, fichier `NDX.csv` d'E00 (colonnes `close` et `ret`, rendements simples, indice de prix sans dividendes). Entraînement 1990–2007, test 2008-01 → 2024-09.
- **Période déjà vue** par E00 et E03 (voir Q1 dans `questions_ouvertes.md`). Ce n'est pas un test final.
- **Interdit** : changer un paramètre, une variante ou un critère après avoir vu un résultat d'E04.

## Méthode — les concurrents
Toutes les règles décident à la clôture de t avec des données ≤ t. La position s'applique **avec un jour de délai, comme le détecteur (D+1)** : elle porte sur le rendement de t+2. Le coût est de 10 pb × |variation du poids|, y compris pour les poids continus.

0. **Buy & hold** : référence de comparaison, pas une variante.
1. **Règle 200 jours** : investi (poids 1) si `close` > moyenne mobile 200 jours de `close`, sinon cash.
2. **Règle 200 jours + volatilité** : investi si `close` > MM200 **et** volatilité réalisée 20 jours < médiane glissante sur 756 jours (3 ans) de cette même volatilité, sinon cash.
3. **Ciblage de volatilité** (Moreira & Muir 2017) : poids = min(1 ; σ* / σ̂ₜ). σ̂ₜ est la volatilité annualisée estimée par moyenne exponentielle des rendements au carré (`ewm(span=20)`). σ* est la médiane de σ̂ sur l'entraînement 1990–2007 (une seule valeur, fixée avant le test). Pas de levier.
4. **JM D+1** : signal d'E00 (`predict_online`), poids 0/1.
5. **HMM D+1** : signal d'E00 (filtre avant), poids 0/1.
6. **HMM progressif** : poids = probabilité haussière filtrée du HMM d'E00. Il remplace le « JM progressif » du brouillon : avec le jump model discret d'E00, `predict_proba_online` ne renvoie que des 0 et des 1 (vérifié dans le code de jumpmodels 0.1.1).
7. **JM × ciblage de volatilité** : poids = (4) × (3).

**Aucun paramètre n'est optimisé** : 200 jours, 20 jours, 756 jours et la médiane d'entraînement sont des conventions fixées ici. Les signaux d'E00 sont repris sans changement (mêmes graines, même ajustement unique sur 1990–2007).

## Variantes et nombre d'essais
**7 variantes** évaluées sur le test (1 à 7), toutes comptées par prudence, même les signaux 4 et 5 déjà comptés dans E00. Compteur attendu : 19 → **26**. Le stress des coûts (×2, ×3) et la robustesse aux tailles de bloc ne comptent pas comme variantes.

## Métriques
- **Principale (une seule)** : **écart apparié de drawdown maximal** entre le détecteur et son concurrent (drawdown JM − drawdown concurrent ; les drawdowns sont négatifs, donc un écart positif veut dire que le JM est moins profond). IC à 95 % par bootstrap par blocs appariés de **250 jours** (environ un an, pour ne pas découper une crise), 2 000 tirages, graine fixe. Le drawdown est recalculé sur chaque série rééchantillonnée.
- Secondaires : écart apparié de Sharpe (blocs de 20 jours, comme E00, puis 60 et 120 jours pour H11), rendement annuel, volatilité, Calmar, turnover annuel, part investie moyenne, et tout cela à 20 et 30 pb.
- Comparaisons rapportées : chaque variante contre le buy & hold, JM D+1 contre (3) et contre (2), HMM D+1 contre (3) et contre (2).

## Critère de décision (fixé à l'avance)
Les décisions portent sur le **JM D+1**, le détecteur désigné par le brouillon avant E03. Choisir le HMM après avoir vu E03 serait une sélection a posteriori. Les résultats du HMM sont rapportés, sans effet sur la décision.

- **H9** (le détecteur apporte plus que la volatilité), sur l'écart JM D+1 − ciblage de volatilité (3) :
  - **non réfutée** si l'IC de l'écart de drawdown est entièrement > 0 ;
  - **réfutée** si l'IC contient zéro ou est entièrement < 0 **et** que l'IC de l'écart de Sharpe (blocs de 20 j) contient zéro ou est < 0. C'est la règle d'échec du registre : les deux IC contiennent zéro ;
  - **non concluant** sinon, c'est-à-dire drawdown non significatif mais Sharpe significativement en faveur du JM.
- **H17** (« une règle simple suffit »), sur l'écart JM D+1 − règle 200 jours + volatilité (2) :
  - **réfutée** si le JM bat la règle de façon significative : IC de l'écart de drawdown entièrement > 0, ou IC de l'écart de Sharpe entièrement > 0 ;
  - **non réfutée** sinon (la règle fait aussi bien ou mieux).

## Tests à écrire avant le lancement (sur données simulées, jamais sur le test)
- **Troncature** pour chaque nouveau calcul (règle 200 j, règle 200 j + volatilité, poids de ciblage, probabilité HMM progressive) : le poids en T calculé sur les données coupées à T est égal au poids en T calculé sur toute la série, à plusieurs dates T.
- **Test du test** : une version volontairement fautive (MM200 centrée, ou médiane de volatilité calculée sur toute la série) doit être détectée par le même test.
- **Délai** : le rendement de la variante au jour t+2 dépend du poids décidé en t, pas en t+1.
- **Bootstrap du drawdown** : sur deux séries identiques, l'écart et son IC valent exactement 0. Sur une série et sa copie avec un krach en moins, l'IC est entièrement > 0.

## Risques et biais connus
- **Le bootstrap du drawdown est fragile** : un drawdown maximal dépend du chemin, et le rééchantillonnage par blocs recompose des chemins qui n'ont pas existé. Les blocs de 250 jours limitent le problème sans le supprimer. Ces IC sont indicatifs et seront présentés comme tels.
- **2008 domine encore** (voir E03). Les écarts de drawdown porteront surtout sur cet épisode.
- **Coûts du ciblage de volatilité** : le poids continu change un peu chaque jour. Avec 10 pb × |Δpoids|, c'est modélisé, mais sans zone de non-transaction (P19). Ce choix pénalise un peu le ciblage, et le stress ×3 le pénalise davantage.
- Indice de prix sans dividendes, cash non rémunéré (comme E00) : cela pénalise toutes les stratégies qui sortent du marché, de la même façon.

## Pourquoi c'est important
C'est l'adversaire et le plan B du projet (plan v2, recommandation 2). Si la règle simple ou le ciblage de volatilité suffisent, ce sont eux qui vont en production (Plan F).

## Résultat
*(rempli après l'expérience, le 18/12/2026 — détail : [`e04_reference.md`](../../resultats/experiences/e04_reference.md))*

- **H9 réfutée.** JM D+1 − ciblage de volatilité : écart de drawdown +0,2 pt, IC [−8,2 ; +12,7] ; écart de Sharpe −0,05, IC [−0,27 ; +0,15]. Même conclusion à 20 et 30 pb. La prédiction est confirmée.
- **H17 non réfutée à 10 pb.** JM D+1 − règle 200 j + volatilité : drawdown −8,8 pt, IC [−22,6 ; +14,6] ; Sharpe +0,25, IC [−0,13 ; +0,67]. **À 30 pb, le JM bat la règle sur le Sharpe** (+0,42, IC [+0,01 ; +0,85]), à cause de la rotation de la règle (9,2 par an). Le stress n'entre pas dans la décision.
- Hors décision : la règle 200 jours seule a le meilleur drawdown (−22,5 %) ; le HMM D+1 fait mieux que le JM (−25,7 %) mais pas significativement mieux que le ciblage de volatilité.

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*

Après le commit du protocole, et avant le lancement sur le test :
- **Test du test de troncature** : ma première version contenait une assertion vide (`>= 0`, toujours vraie). Je l'ai corrigée avant le lancement. On teste désormais environ 160 dates, et les deux versions fautives (moyenne mobile centrée, médiane sur toute la série) doivent produire au moins une bascule 0/1 différente. Les deux le font.
- **Contrôle du bootstrap du drawdown** : le protocole prévoyait « une série et sa copie avec **un** krach en moins ». Avec un seul krach, environ 30 % des rééchantillons ne le contiennent pas et l'écart y vaut 0, ce qui pose la borne basse à 0. Le test utilise donc 8 krachs, raison notée dans le test.
- `signaux_honnetes` a été extraite d'`e03_placebo.py` pour être réutilisée. E03 relancé redonne un CSV identique octet par octet.
- **Garde-fou** : les Sharpe du JM D+1 et du HMM D+1 sont égaux à ceux publiés par E00 (il a passé).

Après le lancement : aucun changement de variante, de paramètre ou de critère. La vérification des 0 % exacts de la règle 200 j + volatilité en 2008 et 2022 (part investie par année) est descriptive. Elle montre que la règle était entièrement hors marché ces deux années : ce n'est pas une erreur.

Changements par rapport au brouillon de la session 2, faits **avant** tout lancement :
- tous les concurrents passent en D+1, comme la référence honnête ;
- « JM progressif » remplacé par « HMM progressif » (raison ci-dessus) ;
- HMM D+1 ajouté en comparaison secondaire ;
- métrique principale assortie d'un IC (bootstrap par blocs de 250 jours) au lieu d'un seuil de 20 % relatif sans IC ;
- critères alignés sur la règle d'échec du registre ; tests ajoutés.

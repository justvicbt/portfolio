# E05 — Coûts de crise : le ciblage de volatilité garde-t-il son gain ?

Code : [`experiences/e05_couts_crise.py`](../../experiences/e05_couts_crise.py) · Tests : [`tests/test_e05_couts_crise.py`](../../tests/test_e05_couts_crise.py) · Données brutes : [`e05_metriques.csv`](e05_metriques.csv), [`e05_ecarts.csv`](e05_ecarts.csv), [`e05_verdicts.csv`](e05_verdicts.csv) · Protocole préenregistré : [`E05_couts_crise.md`](../../docs/protocoles/E05_couts_crise.md) (commit `c7b6503`, validé par Victor le 19/12/2026)

## Question

Le ciblage de volatilité (`min(1, σ*/σ̂)`) est la référence du Plan F. Il réduit sa position quand la volatilité monte, donc au moment où les spreads s'élargissent. Garde-t-il au moins la moitié de sa réduction de drawdown contre le buy & hold quand les coûts doublent ou quadruplent en crise ? (H10)

## Protocole

- **Marchés** : Nasdaq-100 (test 2008-01-01 → 2024-09-27), S&P 500, DAX, Nikkei 225, FTSE 100 (test 2008-01-01 → 2026-12-16). Le CAC 40 reste réservé au test final.
- **Positions** : celles d'E09, sans modification (ciblage de volatilité et JM D+1, exécution à t+2).
- **Coût conditionnel** : 10 pb × |Δposition| × m(s), avec m = 1, 2 ou 4 selon que la volatilité sur 20 jours jusqu'à la veille est sous le 75e centile d'entraînement, entre le 75e et le 95e, ou au-delà. Plus un stress ×3 permanent (30 pb).
- **Métrique principale** : ratio = réduction de drawdown contre le buy & hold sous coût conditionnel / la même à 10 pb, pour le ciblage de volatilité.
- **Décision** : un marché soutient H10 si le ratio est ≥ 0,5. H10 non réfutée si au moins 4 marchés sur 5 la soutiennent.
- **Prédiction écrite avant de lancer** : non réfutée sur 5 marchés sur 5, ratios au-dessus de 0,8.
- **Garde-fou** : à 10 pb, la chaîne redonne le drawdown et le Sharpe d'E04 et d'E09 à 1e-9 près. Il a passé sur les 5 marchés.

## Résultats

**Décision principale : ciblage de volatilité, coût conditionnel**

| Marché | Réduction de drawdown à 10 pb | Sous coût de crise | Ratio | Soutient H10 |
|---|---|---|---|---|
| Nasdaq-100 | 17,5 pt | 17,1 pt | **0,98** | oui |
| S&P 500 | 28,2 pt | 27,4 pt | **0,97** | oui |
| DAX | 14,8 pt | 14,4 pt | **0,97** | oui |
| Nikkei 225 | 10,9 pt | 10,1 pt | **0,92** | oui |
| FTSE 100 | 15,2 pt | 13,9 pt | **0,91** | oui |

**H10 : NON RÉFUTÉE sur 5 marchés sur 5.** La prédiction est confirmée, ratios compris (tous au-dessus de 0,8).

**Secondaires (même règle, sans effet sur le verdict)**

| Ratio | NDX | SPX | DAX | N225 | FTSE | Verdict |
|---|---|---|---|---|---|---|
| Ciblage de vol, ×3 permanent | 0,93 | 0,96 | 0,94 | 0,75 | **0,54** | non réfutée |
| JM D+1, coût conditionnel | 1,00 | 1,00 | 0,99 | 0,98 | 0,97 | non réfutée |
| JM D+1, ×3 permanent | 0,95 | 0,97 | 0,90 | 0,87 | 0,67 | non réfutée |

**Écarts appariés contre le buy & hold, ciblage de volatilité sous coût conditionnel** (drawdown : blocs de 250 jours, indicatif ; Sharpe : blocs de 20 jours, mêmes conclusions à 60 et 120 jours)

| Marché | Écart de drawdown [IC 95 %] | Écart de Sharpe [IC 95 %] | Coût payé par an (10 pb → conditionnel → ×3) |
|---|---|---|---|
| Nasdaq-100 | +17,1 pt [+3,1 ; +22,7] | +0,14 [−0,02 ; +0,29] | 0,30 % → 0,40 % → 0,90 % |
| S&P 500 | +27,4 pt [+3,3 ; +34,4] | +0,08 [−0,12 ; +0,30] | 0,46 % → 0,77 % → 1,39 % |
| DAX | +14,4 pt [−1,6 ; +19,3] | −0,08 [−0,21 ; +0,08] | 0,43 % → 0,60 % → 1,30 % |
| Nikkei 225 | +10,1 pt [−11,6 ; +17,0] | −0,08 [−0,21 ; +0,06] | 0,43 % → 0,68 % → 1,29 % |
| FTSE 100 | +13,9 pt [−12,9 ; +19,2] | −0,16 [−0,31 ; +0,02] | 0,44 % → 0,70 % → 1,33 % |

- Sur le FTSE, sous ×3 permanent, l'écart de Sharpe du ciblage de volatilité contre le buy & hold est **négatif avec un IC qui exclut zéro** : −0,21 [−0,36 ; −0,04], et de même avec des blocs de 60 et 120 jours. C'est le seul IC de Sharpe d'E05 qui exclut zéro.
- Les IC de drawdown n'excluent zéro que sur le Nasdaq-100 et le S&P 500, comme dans E09. La réduction de drawdown du ciblage de volatilité n'est pas établie statistiquement sur le DAX, le Nikkei et le FTSE : E05 montre seulement que les coûts de crise ne la font pas disparaître.

## Contrôle après coup : où se fait le turnover ?

Contrôle descriptif fait après le lancement (aucune variante nouvelle, aucun essai compté) pour comprendre pourquoi les ratios sont si proches de 1.

| Marché | Jours de test à m = 2 ou 4 | Part du turnover du ciblage de vol à m = 2 ou 4 | Jours à m = 4 | Turnover à m = 4 |
|---|---|---|---|---|
| Nasdaq-100 | 12 % | 28 % | 2,0 % | 2,7 % |
| S&P 500 | 30 % | 46 % | 10,7 % | 11,0 % |
| DAX | 19 % | 33 % | 3,2 % | 3,2 % |
| Nikkei 225 | 20 % | 38 % | 6,5 % | 10,3 % |
| FTSE 100 | 27 % | 45 % | 6,9 % | 6,8 % |

- **La prémisse du protocole était fausse en partie.** Le ciblage de volatilité trade plus que la moyenne quand la volatilité est élevée (m = 2), mais **pas plus que la moyenne au pic de la crise** (m = 4) : sa part de turnover y est à peu près égale à la part des jours. Explication probable, non vérifiée par un test : quand σ̂ est déjà très haut, la position σ*/σ̂ est petite et ne bouge plus que de peu en valeur absolue.
- C'est pourquoi le **×3 permanent pèse plus que le barème de crise** : le turnover se fait surtout en temps calme.
- **Le drawdown maximal est la crise de 2008** pour le buy & hold sur les 5 marchés, et pour le ciblage de volatilité sur 3 marchés. Sous coût conditionnel, le creux du ciblage de volatilité se prolonge jusqu'en novembre 2011 sur le Nikkei et jusqu'en octobre 2020 sur le FTSE (pas de retour au sommet de janvier 2008 entre-temps). Le critère repose donc sur un seul grand épisode par marché.

## Revue du backtest (avant d'y croire)

1. **Anticipation** : le multiplicateur de coût passe l'outil d'E08 sur toutes les dates du test simulé, et sa version fautive (centiles sur toute la série) est signalée. Un test vérifie que le coût du jour du choc ne le connaît pas encore. Les positions sont celles d'E09, dont la chaîne a été auditée (604 dates). ✔
2. **Coûts** : c'est l'objet même d'E05 : 10 pb, coût conditionnel ×1/2/4, ×3 permanent. Le barème est une hypothèse, pas une calibration sur des spreads observés. ✔ sous réserve
3. **Essais multiples** : préenregistré, validé, 20 essais (compteur 70 → 90). Aucun Sharpe n'est revendiqué, donc pas de DSR. ✔
4. **Statistiques** : écarts appariés avec IC, blocs de 20, 60 et 120 jours pour le Sharpe, conclusions identiques. Le critère porte sur un ratio en estimation ponctuelle (limite assumée dans le protocole). ✔ sous réserve
5. **Référence** : sans objet. Le ciblage de volatilité *est* la référence, et E05 ne cherche pas à le battre.
6. **Placebo** : sans objet (aucune revendication de timing de régime).
7. **Robustesse** : 5 marchés, barème fixé d'avance (pas de paramètres voisins, ce qui aurait ajouté des essais). Pas de sous-périodes : le drawdown maximal est 2008 presque partout.
8. **Concentration** : un seul épisode par marché fait le drawdown maximal. ✘ (limite)
9. **Réalisme** : exécution à t+2, coûts proportionnels sans impact de marché, indices et non ETF, sans dividendes (sauf DAX, indice de rendement total) ni fiscalité. Les krachs de liquidité intrajournaliers (mai 2010, août 2015) peuvent coûter plus que ×4.

**Verdict de la revue : tient, sous réserve** que le barème 1/2/4 soit réaliste, et en gardant en tête que le drawdown maximal repose sur la crise de 2008 et que la réduction de drawdown elle-même n'est significative que sur 2 marchés.

## Ce qu'on en retient

- Le ciblage de volatilité garde plus de 90 % de sa réduction de drawdown quand les coûts doublent ou quadruplent en période de forte volatilité. Le coût n'est pas le point faible de la référence du Plan F.
- Contrairement à l'intuition écrite dans le protocole, il ne concentre pas ses transactions au pic des crises. Le vrai risque de coût est un coût élevé **en permanence** (×3) : sur le FTSE, il réduit le gain de drawdown de moitié et rend l'écart de Sharpe significativement négatif.
- Le JM D+1 garde encore mieux son gain (ratio ≥ 0,97), parce qu'il trade 2 à 3 fois moins. Cela ne change rien à E04 et E09 : il ne fait pas mieux que le ciblage de volatilité.

## Limites

- Barème hypothétique, non calibré sur des spreads réels ; pas d'impact de marché.
- Un seul grand épisode par marché (2008) fait le drawdown maximal.
- Périodes de test déjà vues par E04 et E09 : E05 n'est pas indépendant d'elles.
- IC de drawdown larges : la réduction n'est significative que sur le Nasdaq-100 et le S&P 500.
- Le contrôle du turnover par niveau de volatilité a été fait après coup, à titre descriptif.

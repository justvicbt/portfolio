# E35 — Recalcul des intervalles publiés avec un bootstrap circulaire

*Protocole : [`docs/protocoles/E35_recalcul.md`](../../docs/protocoles/E35_recalcul.md), validé le 21/12/2026. Données : `e35_recalcul.csv` (336 intervalles), `e35_correlation_repliques_e14.csv`. Drawdown et CDaR en points, Sharpe en unités de Sharpe. 0 essai.*

## Ce qui a été fait
Chaque intervalle décisionnel publié à 10 pb d'E04, E09, E10, E12 et E14 a été recalculé avec les mêmes séries, blocs, tirages et graines, en blocs **circulaires**. Garde-fou : l'ancien schéma, relancé, redonne les 336 intervalles publiés à moins de 2e-12 près (tolérance relevée de 1e-12 à 1e-9 avec l'accord de Victor, voir le protocole).

## Résultat principal : 10 statuts changent sur 336, aucun verdict d'hypothèse
| Expérience | Intervalles | Statuts changés |
|---|---|---|
| E04 | 44 | 2 |
| E09 | 208 | 8 |
| E10 | 64 | 0 |
| E12 | 16 | 0 |
| E14 | 4 | 0 |

Les 10 changements (5 « < 0 » → « contient 0 », 3 « > 0 » → « contient 0 », 2 « contient 0 » → « < 0 ») :

| Exp. | Marché | Comparaison | Mesure (bloc) | Publié | Circulaire | Avant → après | Verdict touché ? |
|---|---|---|---|---|---|---|---|
| E04 | NDX | 3 · Ciblage de volatilité − 0 · Buy & hold | Sharpe (120 j) | [+0,007 ; +0,310] | [-0,010 ; +0,295] | > 0 → contient 0 | non (secondaire) |
| E04 | NDX | 4 · JM D+1 − 0 · Buy & hold | drawdown max (250 j) | [+0,5 ; +28,4] | [-1,1 ; +28,0] | > 0 → contient 0 | non (secondaire) |
| E09 | SPX | 5 · HMM D+1 − 3 · Ciblage de volatilité | Sharpe (20 j) | [-0,667 ; -0,005] | [-0,653 ; +0,024] | < 0 → contient 0 | non (secondaire) |
| E09 | SPX | 5 · HMM D+1 − 3 · Ciblage de volatilité | Sharpe (60 j) | [-0,688 ; -0,026] | [-0,660 ; +0,014] | < 0 → contient 0 | non (secondaire) |
| E09 | SPX | 5 · HMM D+1 − 3 · Ciblage de volatilité | Sharpe (120 j) | [-0,698 ; -0,025] | [-0,671 ; +0,021] | < 0 → contient 0 | non (secondaire) |
| E09 | SPX | B · HMM Viterbi sur le test − 5 · HMM D+1 | drawdown max (250 j) | [+0,5 ; +15,1] | [-0,7 ; +14,3] | > 0 → contient 0 | non (secondaire) |
| E09 | FTSE | 2 · Règle 200 jours + volatilité − 0 · Buy & hold | Sharpe (20 j) | [-0,834 ; -0,029] | [-0,808 ; +0,005] | < 0 → contient 0 | non (secondaire) |
| E09 | FTSE | 5 · HMM D+1 − 0 · Buy & hold | Sharpe (60 j) | [-0,853 ; +0,025] | [-0,843 ; -0,007] | contient 0 → < 0 | non (secondaire) |
| E09 | FTSE | 6 · HMM progressif − 0 · Buy & hold | Sharpe (20 j) | [-0,882 ; -0,008] | [-0,859 ; +0,031] | < 0 → contient 0 | non (secondaire) |
| E09 | FTSE | 6 · HMM progressif − 0 · Buy & hold | Sharpe (60 j) | [-0,868 ; +0,010] | [-0,868 ; -0,024] | contient 0 → < 0 | non (secondaire) |

**Aucun ne porte une décision préenregistrée.** H9, H17 et H12 sont jugées sur le JM D+1 (E04, E09) ; les changements touchent le HMM, les règles simples ou la comparaison au buy & hold, toutes secondaires. Les intervalles décisionnels d'E10 (H47), E12 (exposition constante) et E14 (H50) gardent tous leur statut :

| Exp. | Marché | Comparaison | Mesure | Publié | Circulaire | Statut |
|---|---|---|---|---|---|---|
| E10 | NDX | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | drawdown max (250 j) | [-3,9 ; +15,0] | [-3,9 ; +14,3] | contient 0 |
| E10 | NDX | 4 · JM D+1 − 3 · Ciblage de volatilité | drawdown max (250 j) | [-8,2 ; +12,7] | [-7,7 ; +11,8] | contient 0 |
| E10 | SPX | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | drawdown max (250 j) | [-13,4 ; +16,4] | [-12,5 ; +24,5] | contient 0 |
| E10 | SPX | 4 · JM D+1 − 3 · Ciblage de volatilité | drawdown max (250 j) | [-13,9 ; +15,3] | [-12,9 ; +24,3] | contient 0 |
| E10 | DAX | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | drawdown max (250 j) | [-13,0 ; +27,8] | [-14,7 ; +28,3] | contient 0 |
| E10 | DAX | 4 · JM D+1 − 3 · Ciblage de volatilité | drawdown max (250 j) | [-13,2 ; +27,9] | [-15,0 ; +28,9] | contient 0 |
| E10 | N225 | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | drawdown max (250 j) | [-19,2 ; +19,0] | [-16,0 ; +31,4] | contient 0 |
| E10 | N225 | 4 · JM D+1 − 3 · Ciblage de volatilité | drawdown max (250 j) | [-19,5 ; +19,5] | [-15,9 ; +30,4] | contient 0 |
| E10 | FTSE | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | drawdown max (250 j) | [-14,6 ; +26,2] | [-11,7 ; +32,6] | contient 0 |
| E10 | FTSE | 4 · JM D+1 − 3 · Ciblage de volatilité | drawdown max (250 j) | [-15,8 ; +26,3] | [-12,1 ; +32,8] | contient 0 |
| E10 | HSI | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | drawdown max (250 j) | [-13,9 ; +49,8] | [-11,5 ; +57,8] | contient 0 |
| E10 | HSI | 4 · JM D+1 − 3 · Ciblage de volatilité | drawdown max (250 j) | [-17,3 ; +49,0] | [-13,9 ; +57,7] | contient 0 |
| E10 | TSX | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | drawdown max (250 j) | [-7,9 ; +25,4] | [-6,4 ; +28,8] | contient 0 |
| E10 | TSX | 4 · JM D+1 − 3 · Ciblage de volatilité | drawdown max (250 j) | [-8,7 ; +25,6] | [-7,1 ; +29,1] | contient 0 |
| E10 | SMI | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | drawdown max (250 j) | [-25,1 ; +29,5] | [-22,3 ; +32,0] | contient 0 |
| E10 | SMI | 4 · JM D+1 − 3 · Ciblage de volatilité | drawdown max (250 j) | [-25,5 ; +29,4] | [-22,8 ; +31,0] | contient 0 |
| E12 | NDX | ciblage − exposition constante | CDaR 95 % (250 j) | [-0,6 ; +17,8] | [-2,0 ; +18,6] | contient 0 |
| E12 | SPX | ciblage − exposition constante | CDaR 95 % (250 j) | [-2,8 ; +23,7] | [-3,2 ; +24,1] | contient 0 |
| E12 | DAX | ciblage − exposition constante | CDaR 95 % (250 j) | [-7,6 ; +10,8] | [-10,3 ; +10,1] | contient 0 |
| E12 | N225 | ciblage − exposition constante | CDaR 95 % (250 j) | [-17,0 ; +10,8] | [-15,8 ; +10,3] | contient 0 |
| E12 | FTSE | ciblage − exposition constante | CDaR 95 % (250 j) | [-18,2 ; +11,0] | [-18,4 ; +11,3] | contient 0 |
| E12 | HSI | ciblage − exposition constante | CDaR 95 % (250 j) | [-17,5 ; +8,8] | [-15,9 ; +9,6] | contient 0 |
| E12 | TSX | ciblage − exposition constante | CDaR 95 % (250 j) | [-11,5 ; +25,5] | [-10,9 ; +26,1] | contient 0 |
| E12 | SMI | ciblage − exposition constante | CDaR 95 % (250 j) | [-16,6 ; +10,4] | [-15,1 ; +10,9] | contient 0 |
| E14 | 8 marchés | JM × vol − vol (moyenne) | CDaR 95 % (60 j) | [-3,3 ; +21,0] | [-2,4 ; +21,8] | contient 0 |
| E14 | 8 marchés | JM × vol − vol (moyenne) | CDaR 95 % (20 j) | [-2,8 ; +21,1] | [-2,3 ; +22,4] | contient 0 |
| E14 | 8 marchés | JM × vol − vol (moyenne) | CDaR 95 % (120 j) | [-4,2 ; +22,7] | [-3,4 ; +23,5] | contient 0 |
| E14 | 8 marchés | JM × vol − vol (moyenne) | CDaR 95 % (250 j) | [-4,7 ; +22,1] | [-3,5 ; +24,1] | contient 0 |

## Secondaires
- **Centre bootstrap (FAI-25)** : écart médian entre la médiane des répliques et l'estimation : 3.2 pt pour le drawdown maximal, 2.9 pt pour la CDaR, 0.006 pour le Sharpe. Les mesures de chemin ne sont pas centrées sur l'estimation ; le Sharpe l'est presque.
- **IC basique** : il donne un autre statut que l'IC percentile dans **34 cas sur 336**, surtout pour le drawdown contre le buy & hold (le basique exclut zéro là où le percentile ne l'exclut pas), et pour la CDaR d'E12 (S&P 500 et SMI : ciblage meilleur que l'exposition constante ; Hang Seng : pire). Signalé, sans effet sur les verdicts : la règle préenregistrée des expériences d'origine reste l'IC percentile. Ce désaccord montre surtout que ces intervalles de chemin sont fragiles (FAI-25, FAI-26).
- **n_eff de la statistique d'E14 (FAI-32)** : corrélation moyenne des répliques bootstrap par marché (écart de CDaR JM × vol − vol, blocs de 60 j) = **0.26**, soit **n_eff ≈ 2.9** marchés indépendants pour la statistique testée, contre 1,4 pour les rendements hebdomadaires des indices. Les écarts entre stratégies sont moins liés que les indices eux-mêmes.
- **Une imprécision antérieure, sans lien avec le correctif** : le compte rendu d'E09 écrivait « aucune variante n'a un écart de Sharpe significatif » contre le buy & hold. C'était déjà faux dans les intervalles publiés : le HMM sur le DAX et la règle 200 jours (avec ou sans volatilité) sur le FTSE font significativement **moins bien** que le buy & hold. La phrase ne valait que pour « mieux ». Corrigée par une note dans le compte rendu d'E09.

## Ce que j'en retiens
- La prédiction (« aucun verdict principal ne change ») est juste ; celle d'« un ou deux » intervalles basculants est fausse : il y en a 10, tous près de zéro, dans les deux sens. Les statuts d'intervalles qui frôlent zéro dépendent du détail du bootstrap : ils ne doivent pas porter un argument.
- Le schéma circulaire devient la référence pour les expériences suivantes (`outils/puissance.indices_bootstrap`).
- Deux phrases de comptes rendus publiés sont annotées (E04 : JM contre buy & hold ; E09 : Sharpe contre buy & hold), sans réécrire le texte d'origine.

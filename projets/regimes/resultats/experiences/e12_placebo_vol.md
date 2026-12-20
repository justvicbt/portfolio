# E12 — Placebo du ciblage de volatilité : son timing compte-t-il ?

Code : [`experiences/e12_placebo_vol.py`](../../experiences/e12_placebo_vol.py) · Tests : [`tests/test_e12_placebo_vol.py`](../../tests/test_e12_placebo_vol.py) · Données brutes : [`e12_rangs.csv`](e12_rangs.csv), [`e12_ecarts_constante.csv`](e12_ecarts_constante.csv), [`e12_verdict.csv`](e12_verdict.csv) · Protocole préenregistré : [`E12_placebo_vol.md`](../../docs/protocoles/E12_placebo_vol.md) (commit `c8d598b`, validé par Victor le 19/12/2026)

## Question

Le détecteur de régime a été jugé par un placebo (E03), pas le ciblage de volatilité, devenu la référence de production. Réduit-il le risque de drawdown **parce qu'il réduit l'exposition au bon moment**, ou seulement parce qu'il est moins investi en moyenne (82 à 91 %) ? (H48, revue critique FAI-04)

## Protocole

- **8 marchés déjà vus** (confirmatoire) : Nasdaq-100 (test 2008 → 2024-09-27), S&P 500, DAX, Nikkei 225, FTSE 100, Hang Seng, TSX, SMI (test 2008 → 2026-12-16).
- **1 000 placebos par marché** : les positions réelles du ciblage, coupées en blocs de 60 jours remis dans un ordre aléatoire (même exposition, timing détruit). 10 pb.
- **Métrique principale** : part des placebos battus sur la **CDaR à 95 %** (moyenne des 5 % pires jours de drawdown). Un marché soutient H48 si au moins 95 % sont battus. Conclusion à 6 marchés sur 8.
- **Prédiction écrite avant de lancer**, après avoir vu l'entraînement (2 marchés sur 8 au-dessus de 95 %) : **non concluant**, 3 à 5 marchés.
- **Garde-fou** : le ciblage redonne à 1e-9 près les chiffres d'E04, E09 et E10 sur les 8 marchés. Il a passé.

## Résultats

**Décision principale : part des placebos battus sur la CDaR à 95 % (10 pb)**

| Marché | CDaR du ciblage | CDaR médiane des placebos | Placebos battus | Sans coûts | Sur le drawdown maximal | Soutient H48 |
|---|---|---|---|---|---|---|
| Nasdaq-100 | −27,5 % | −37,5 % | **99,5 %** | 99,5 % | 100 % | oui |
| S&P 500 | −19,3 % | −34,9 % | **100 %** | 100 % | 100 % | oui |
| TSX | −20,3 % | −33,0 % | **98,6 %** | 99,1 % | 99,9 % | oui |
| FTSE 100 | −25,6 % | −31,5 % | 94,9 % | 97,6 % | 99,7 % | non (à 0,1 point) |
| SMI | −27,7 % | −35,2 % | 94,2 % | 96,2 % | 99,8 % | non |
| DAX | −32,8 % | −38,7 % | 87,2 % | 86,6 % | 98,0 % | non |
| Nikkei 225 | −39,8 % | −43,5 % | 76,4 % | 79,6 % | 93,2 % | non |
| Hang Seng | **−54,9 %** | −48,1 % | **5,4 %** | 4,2 % | 22,0 % | non |

**H48 : NON CONCLUANT (3 marchés sur 8).** La prédiction est confirmée. Corrélation moyenne des rendements entre marchés : 0,46.

**Secondaire : ciblage − exposition constante de même moyenne (10 pb)**

| Marché | Écart de CDaR [IC 95 %] | Écart de Sharpe [IC 95 %] | Durée sous l'eau : ciblage / constante (jours) |
|---|---|---|---|
| Nasdaq-100 | +8,1 pt [−0,6 ; +17,8] | +0,14 [−0,01 ; +0,30] | 498 / 703 |
| S&P 500 | +13,4 pt [−2,8 ; +23,7] | +0,10 [−0,10 ; +0,31] | 742 / 1 180 |
| DAX | +4,2 pt [−7,6 ; +10,8] | −0,06 [−0,20 ; +0,09] | 1 367 / 1 318 |
| Nikkei 225 | +1,0 pt [−17,0 ; +10,8] | −0,07 [−0,20 ; +0,09] | 1 315 / 1 310 |
| FTSE 100 | +4,2 pt [−18,2 ; +11,0] | −0,14 [−0,30 ; +0,05] | **3 142** / 1 282 |
| Hang Seng | **−9,2 pt** [−17,5 ; +8,8] | −0,12 [−0,26 ; +0,03] | 2 186 / 2 186 |
| TSX | +10,8 pt [−11,5 ; +25,5] | +0,01 [−0,23 ; +0,24] | 1 369 / 1 472 |
| SMI | +6,1 pt [−16,6 ; +10,4] | −0,07 [−0,21 ; +0,07] | 1 351 / 1 358 |

Aucun IC n'exclut zéro. Comme prévu par la puissance (MDE de 8 à 21 points), c'est une absence de preuve.

## Ce que disent les chiffres

1. **Le ciblage protège bien du pire épisode, pas du risque de drawdown en général.** Sur le **drawdown maximal**, il bat au moins 93 % de ses placebos sur 7 marchés sur 8, dont 6 au-dessus de 95 %. Sur la **CDaR**, qui moyenne les pires jours de plusieurs épisodes, seulement 3 marchés. Son timing marche dans les krachs rapides avec un pic de volatilité (2008, 2020), qui font le drawdown maximal, beaucoup moins dans le reste des mauvaises périodes.
2. **Sur le Hang Seng, son timing nuit** : 95 % des placebos font mieux que lui. Explication probable, non vérifiée date par date : il restait exposé pendant la baisse lente et peu volatile de 2018–2024, et ne réduisait qu'aux pics de volatilité, souvent près des creux. C'est le même angle mort que dans E10, chiffré cette fois.
3. **Il peut ralentir les reprises** : sur le FTSE, il reste 3 142 jours sous son plus haut, contre 1 282 pour l'exposition constante. Explication probable, non vérifiée : après un krach, la volatilité reste haute et la position basse pendant que le marché remonte.
4. **Le FTSE manque le seuil de 0,1 point** (94,9 %) et passerait sans coûts (97,6 %), comme le SMI (96,2 %). Même en comptant les deux, cela ferait 5 marchés sur 8 : le verdict resterait non concluant. Le seuil est appliqué tel qu'écrit.

## Revue du backtest (avant d'y croire)

1. **Anticipation** : aucun nouveau signal ; la position est celle de la chaîne auditée (604 dates). Les placebos ne regardent pas les rendements. ✔
2. **Coûts** : 10 pb ; les placebos paient un peu plus de turnover aux coutures des blocs (biais en faveur du ciblage), donc le rang sans coûts est aussi donné : il ne change pas le verdict. ✔
3. **Essais multiples** : préenregistré, validé ; 16 essais (99 → 115). Aucun Sharpe revendiqué. ✔
4. **Statistiques** : rang sur 1 000 placebos ; écarts appariés avec IC pour la constante ; puissance calculée avant (MDE). ✔
5. **Référence** : c'est le sujet (ciblage contre placebo et contre exposition constante). ✔
6. **Placebo** : c'est l'expérience elle-même. ✔
7. **Robustesse** : 8 marchés, mais corrélés (0,46) ; blocs de 60 jours fixés d'avance, sans autre taille testée. Le drawdown maximal et la CDaR divergent : la conclusion dépend de la métrique, et c'est dit.
8. **Concentration** : sur le drawdown maximal, le résultat repose sur 2008 ; la CDaR a été choisie pour cela.
9. **Réalisme** : indices de prix, cash à 0 % (FAI-02, à corriger dans E13).

**Verdict de la revue : tient** (non concluant au sens du protocole), avec la nuance principale : le timing du ciblage aide nettement contre le pire krach, pas contre le risque de drawdown moyen.

## Ce qu'on en retient

- La référence de production n'a pas mieux passé l'épreuve du placebo que le détecteur : son timing n'est démontré que sur 3 marchés sur 8 en CDaR. **Ce qu'elle apporte nettement, c'est un meilleur pire épisode**, pas une baisse générale du risque de drawdown. Que ce soit une protection contre les krachs rapides (et pas les baisses lentes) est une conjecture, non testée (revue critique n°2, FAI-13 ; test prévu : H57 v2).
- Elle a un angle mort connu (baisses lentes, Hang Seng) et peut retarder les reprises (FTSE).
- Conséquence prévue par le protocole pour « non concluant » : le dire tel quel et passer la question à un test plus puissant (histoire longue E15, test conjoint E14). Le forward E11 n'est pas concerné : il mesure la fidélité, pas la performance. La décision de micro-capital devra tenir compte de ce résultat.

## Limites

- Marchés déjà vus et corrélés (0,46) : 8 marchés valent bien moins que 8 tests indépendants.
- Une seule taille de bloc (60 jours) pour les placebos.
- L'exposition constante utilise la moyenne de la période de test : référence de comparaison, pas une stratégie suivable d'avance.
- Indices de prix, cash à 0 %.

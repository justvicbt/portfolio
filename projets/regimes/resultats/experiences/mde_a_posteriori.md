# Effet minimal détectable a posteriori (E04, E09, E10) — exploratoire

Produit par `python -m experiences.mde_a_posteriori` (revue critique du 19/12/2026, FAI-01). **Rien n'est recalculé
sur les données de test** : le MDE est déduit de la largeur des IC à 95 % déjà publiés (erreur type ≈ largeur / 3,92,
MDE ≈ 2,8 erreurs types pour 80 % de puissance). C'est une approximation normale, et l'IC du drawdown (blocs de
250 jours) est lui-même indicatif. 10 pb, blocs de 20 jours pour le Sharpe.

**Lecture** : une comparaison ne pouvait conclure que si l'écart réel dépassait à peu près le MDE. Quand l'écart
observé est bien plus petit que le MDE, « réfutée » veut dire **absence de preuve**, pas absence d'effet.

| Exp. | Marché | Comparaison | Écart de drawdown | MDE drawdown | Écart de Sharpe | MDE Sharpe |
|---|---|---|---|---|---|---|
| E04 | NDX | 4 · JM D+1 − 3 · Ciblage de volatilité | +0.2 pt | 14.9 pt | -0.05 | 0.30 |
| E04 | NDX | 3 · Ciblage de volatilité − 0 · Buy & hold | +17.5 pt | 14.2 pt | +0.14 | 0.23 |
| E09 | SPX | 4 · JM D+1 − 3 · Ciblage de volatilité | +3.2 pt | 20.9 pt | -0.09 | 0.41 |
| E09 | DAX | 4 · JM D+1 − 3 · Ciblage de volatilité | +8.8 pt | 29.4 pt | -0.25 | 0.50 |
| E09 | N225 | 4 · JM D+1 − 3 · Ciblage de volatilité | +1.1 pt | 27.9 pt | +0.00 | 0.39 |
| E09 | FTSE | 4 · JM D+1 − 3 · Ciblage de volatilité | +1.4 pt | 30.1 pt | -0.04 | 0.49 |
| E09 | SPX | 3 · Ciblage de volatilité − 0 · Buy & hold | +28.2 pt | 22.8 pt | +0.10 | 0.29 |
| E09 | DAX | 3 · Ciblage de volatilité − 0 · Buy & hold | +14.8 pt | 15.1 pt | -0.06 | 0.21 |
| E09 | N225 | 3 · Ciblage de volatilité − 0 · Buy & hold | +10.9 pt | 20.2 pt | -0.07 | 0.20 |
| E09 | FTSE | 3 · Ciblage de volatilité − 0 · Buy & hold | +15.2 pt | 22.7 pt | -0.13 | 0.23 |
| E10 | NDX | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | +3.2 pt | 13.5 pt | -0.01 | 0.30 |
| E10 | SPX | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | +5.3 pt | 21.3 pt | -0.16 | 0.41 |
| E10 | DAX | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | +7.8 pt | 29.1 pt | -0.26 | 0.51 |
| E10 | N225 | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | +1.6 pt | 27.3 pt | -0.04 | 0.38 |
| E10 | FTSE | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | +1.7 pt | 29.1 pt | -0.08 | 0.49 |
| E10 | HSI | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | +20.6 pt | 45.5 pt | +0.06 | 0.59 |
| E10 | TSX | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | +10.0 pt | 23.7 pt | -0.00 | 0.56 |
| E10 | SMI | 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | +2.1 pt | 39.0 pt | -0.25 | 0.55 |

**Fourchettes par comparaison** (min / max sur les marchés) :

| Comparaison | MDE drawdown | MDE Sharpe |
|---|---|---|
| 4 · JM D+1 − 3 · Ciblage de volatilité | 15 à 30 pt | 0.30 à 0.50 |
| 3 · Ciblage de volatilité − 0 · Buy & hold | 14 à 23 pt | 0.20 à 0.29 |
| 7 · JM × ciblage de volatilité − 3 · Ciblage de volatilité | 14 à 46 pt | 0.30 à 0.59 |

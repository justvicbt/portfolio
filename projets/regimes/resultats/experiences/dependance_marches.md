# Dépendance entre les 8 marchés (exploratoire, FAI-14)

Produit par `python -m experiences.dependance_marches`. **Exploratoire, aucun essai compté** : rendements d'indices
(prix, Yahoo), aucune stratégie. Le Nikkei et le Hang Seng ferment avant New York : la corrélation du même jour sous-estime
la dépendance (cotations non synchrones). La correction « 1 j » utilise la covariance de long terme Γ0 + Γ1 + Γ1ᵀ ;
elle suit l'idée de Burns, Engle et Mezrich (1998) sans en reprendre l'estimation exacte.

| Période | Mesure | ρ moyen | n_eff (8 marchés) |
|---|---|---|---|
| 1990–2026 | quotidienne | 0.42 | 2.01 |
| 1990–2026 | corrigée des retards (1 j) | 0.60 | 1.53 |
| 1990–2026 | 2 jours glissants | 0.51 | 1.75 |
| 1990–2026 | hebdomadaire | 0.59 | 1.57 |
| entraînement 1990–2007 | quotidienne | 0.38 | 2.20 |
| entraînement 1990–2007 | corrigée des retards (1 j) | 0.53 | 1.71 |
| entraînement 1990–2007 | 2 jours glissants | 0.45 | 1.92 |
| entraînement 1990–2007 | hebdomadaire | 0.50 | 1.78 |
| test 2008–2026 | quotidienne | 0.47 | 1.86 |
| test 2008–2026 | corrigée des retards (1 j) | 0.69 | 1.38 |
| test 2008–2026 | 2 jours glissants | 0.57 | 1.60 |
| test 2008–2026 | hebdomadaire | 0.66 | 1.42 |

**Corrélations hebdomadaires, test 2008–2026** :

| | NDX | SPX | DAX | N225 | FTSE | HSI | TSX | SMI |
|---|---|---|---|---|---|---|---|---|
| NDX | 1.00 | 0.92 | 0.69 | 0.60 | 0.63 | 0.47 | 0.70 | 0.60 |
| SPX | 0.92 | 1.00 | 0.77 | 0.64 | 0.76 | 0.51 | 0.81 | 0.69 |
| DAX | 0.69 | 0.77 | 1.00 | 0.65 | 0.85 | 0.56 | 0.74 | 0.79 |
| N225 | 0.60 | 0.64 | 0.65 | 1.00 | 0.61 | 0.55 | 0.59 | 0.59 |
| FTSE | 0.63 | 0.76 | 0.85 | 0.61 | 1.00 | 0.57 | 0.79 | 0.80 |
| HSI | 0.47 | 0.51 | 0.56 | 0.55 | 0.57 | 1.00 | 0.53 | 0.49 |
| TSX | 0.70 | 0.81 | 0.74 | 0.59 | 0.79 | 0.53 | 1.00 | 0.68 |
| SMI | 0.60 | 0.69 | 0.79 | 0.59 | 0.80 | 0.49 | 0.68 | 1.00 |

**Corrélations du même jour, test 2008–2026 (pour comparaison)** :

| | NDX | SPX | DAX | N225 | FTSE | HSI | TSX | SMI |
|---|---|---|---|---|---|---|---|---|
| NDX | 1.00 | 0.93 | 0.51 | 0.12 | 0.44 | 0.19 | 0.68 | 0.41 |
| SPX | 0.93 | 1.00 | 0.58 | 0.15 | 0.54 | 0.21 | 0.78 | 0.50 |
| DAX | 0.51 | 0.58 | 1.00 | 0.32 | 0.83 | 0.36 | 0.57 | 0.78 |
| N225 | 0.12 | 0.15 | 0.32 | 1.00 | 0.33 | 0.52 | 0.22 | 0.33 |
| FTSE | 0.44 | 0.54 | 0.83 | 0.33 | 1.00 | 0.38 | 0.61 | 0.80 |
| HSI | 0.19 | 0.21 | 0.36 | 0.52 | 0.38 | 1.00 | 0.28 | 0.32 |
| TSX | 0.68 | 0.78 | 0.57 | 0.22 | 0.61 | 0.28 | 1.00 | 0.52 |
| SMI | 0.41 | 0.50 | 0.78 | 0.33 | 0.80 | 0.32 | 0.52 | 1.00 |

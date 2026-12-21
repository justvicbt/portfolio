# Fiche de risque de modèle — ciblage de volatilité du forward E11 (P30, NP-23)

*Premier jet du 22/12/2026, à relire par Victor avant les décisions D3/D5 (argent réel). Cadre : le guide de gestion du risque de modèle des autorités bancaires américaines **SR 26-2** (Réserve fédérale, OCC, FDIC, 17/04/2026), qui remplace SR 11-7. Selon le dossier v2, ses principes sont la remise en cause effective, le suivi continu et la gouvernance. **Je n'ai pas lu SR 26-2 moi-même** : ce résumé vient du dossier.*

## 1. Objet et usage
- **Modèle** : ciblage de volatilité sur le S&P 500. Exposition = min(1, σ*/σ̂), où σ̂ est la volatilité EWM (span 20) des rendements quotidiens et σ* = 12,68 % (médiane d'entraînement 1990–2007). Décision à la clôture de t, position appliquée à t + 2, 10 pb par changement.
- **Usage actuel** : test en direct de fidélité (E11, 40 séances depuis le 18/12/2026, portefeuille papier). **Aucun argent réel.**
- **Ce que le modèle n'est pas** : une assurance contre les krachs. Les preuves du projet (ci-dessous) ne démontrent pas que son timing protège.

## 2. Ce qui est établi (preuves du projet)
| Constat | Source | Force |
|---|---|---|
| Survit à des coûts de crise (91 à 98 % de la réduction de drawdown gardée) | E05 | non réfuté, 5 marchés |
| Survit au rendement total et au cash rémunéré (aucun statut ne change) | E13 | non réfuté, États-Unis |
| Le timing ne bat pas, en moyenne, ses placebos à exposition égale (+6,4 pt de CDaR, p = 0,074) | E36 | non démontré |
| La protection par épisode ne dépasse pas ce que produit le seul regroupement de la volatilité | E21 | non démontré, puissance 27 % |
| Une loi simple surestime la protection de 0,23 ; sur 2008–2026, la part de baisse évitée n'est que de 5 % en moyenne | E28 | non démontré |
| Aucun momentum sur l'entraînement : une sortie après perte coûte du rendement espéré | NP-28 | exploratoire |

## 3. Limites connues (écrites avant les scénarios)
- **Baisses lentes** : le ciblage n'évite presque rien et peut faire pire que le buy & hold (Hang Seng 2018–2024, Nikkei 2024–2025, TSX 2014–2016).
- **Reprises** : l'exposition remonte avec retard (≈ 10 jours de constante de temps), et parfois juste avant de nouvelles pertes.
- **Krachs d'un jour** : position décidée deux jours avant ; un saut isolé n'est pas évité.
- **Paramètre unique** σ*, figé sur 1990–2007.

## 4. Scénarios transplantés (E39, 22/12/2026)
Six épisodes passés, ramenés à la volatilité du S&P 500 au 18/12/2026 (26,9 %, un niveau élevé), rejoués par la stratégie d'E11 depuis son état réel ([protocole](protocoles/E39_scenarios.md)) :

| Scénario | Facteur d'échelle | Perte max. stratégie | Perte max. buy & hold | Pire semaine | Plus longue durée sous l'eau | Position moyenne | Séance de l'arrêt (−9 %) |
|---|---|---|---|---|---|---|---|
| Nikkei 1990–1992 | 3,07 | −49 % | −98 % | −9,3 % | 738 / 739 séances | 0,19 | 33 |
| Nikkei 2000–2003 | 1,31 | −48 % | −74 % | −6,2 % | 916 / 985 | 0,42 | 87 |
| S&P 500 2008–2009 | 1,68 | −25 % | −76 % | −4,5 % | 504 / 505 | 0,32 | 123 |
| FTSE 2008–2012 | 1,54 | −28 % | −64 % | −9,9 % | 1 260 / 1 262 | 0,47 | 14 |
| S&P 500 2020 | 2,15 | −16 % | −62 % | −10,8 % | 133 / 253 | 0,31 | 38 |
| Hang Seng 2018–2024 | 2,38 | −46 % | −91 % | −7,7 % | 1 703 / 1 722 | 0,27 | 29 |

- **L'arrêt de sécurité (−9 %) se déclenche dans tous les scénarios**, entre la 3e et la 25e semaine. Il est donc un vrai garde-fou, et non une hypothèse lointaine.
- **La stratégie divise la perte par 2 à 4 face au buy & hold**, mais reste sous l'eau pendant presque toute la durée des baisses lentes. Sans arrêt, elle perdrait près de la moitié du capital dans les scénarios Nikkei et Hang Seng.
- **Réserve** : la remise à l'échelle à la volatilité actuelle, élevée, grossit les épisodes (facteurs de 1,3 à 3,1). Une version ramenée à σ* reste à faire, après validation.

## 5. Déclencheurs d'arrêt et suivi
- **Arrêt de sécurité** (E11) : drawdown du portefeuille papier sous −9,0 %, soit le pire cas sur vingt d'une enveloppe simulée sur l'entraînement.
- **Arrêt technique** (E11) : plus de 4 séances rattrapées, ou un écart non expliqué entre le signal en direct et celui du backtest.
- **Suivi continu** : à compléter par un e-processus de calibration (NP-20), puis évalué contre la règle d'arrêt (DEC-07, E34).

## 6. Gouvernance
- **Responsable** : Victor Bessaguet, qui décide seul de tout passage à l'argent réel (D3, D5).
- **Remise en cause** : chaque expérience est préenregistrée et journalisée ; les résultats négatifs sont publiés (papier P1).
- **Revue** : relecture extérieure du papier et de cette fiche à prévoir (P11).

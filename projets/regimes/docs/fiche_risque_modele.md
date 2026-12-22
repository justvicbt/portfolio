# Fiche de risque de modèle — ciblage de volatilité du forward E11 (P30, NP-23)

*Premier jet du 21/12/2026, à relire par Victor avant les décisions D3/D5 (argent réel). Cadre : le guide de gestion du risque de modèle des autorités bancaires américaines **SR 26-2** (Réserve fédérale, OCC, FDIC, 17/04/2026), qui remplace SR 11-7. Selon le dossier v2, ses principes sont la remise en cause effective, le suivi continu et la gouvernance. **Je n'ai pas lu SR 26-2 moi-même** : ce résumé vient du dossier.*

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
| Une loi simple surestime la protection de 0,23 sur les 30 épisodes dont le pic est en 2008–2026 | E28 | non démontré |
| Part de baisse évitée en moyenne : **31 % dans la crise de 2008** (7 marchés, pic en 2007), **5 %** sur les 30 épisodes suivants, 10 % sur les 37 réunis. Une première version de cette fiche donnait 5 % « sur 2008–2026 » sans dire que 2008 n'y était presque pas | E28, relu par la revue n°5, recalculé et confirmé dans E46 | descriptif |
| Aucun momentum sur l'entraînement : une sortie après perte coûte du rendement espéré | NP-28 | exploratoire |

## 3. Limites connues (écrites avant les scénarios)
- **Baisses lentes** : le ciblage n'évite presque rien et peut faire pire que le buy & hold (Hang Seng 2018–2024, Nikkei 2024–2025, TSX 2014–2016).
- **Reprises** : l'exposition remonte avec retard (≈ 10 jours de constante de temps), et parfois juste avant de nouvelles pertes.
- **Krachs d'un jour** : position décidée deux jours avant ; un saut isolé n'est pas évité.
- **Paramètre unique** σ*, figé sur 1990–2007.

## 4. Scénarios transplantés (E39, 21/12/2026)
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
- **Réserve** : la remise à l'échelle à la volatilité actuelle, élevée, grossit les épisodes (facteurs de 1,3 à 3,1).

**Sensibilité : épisodes ramenés à la cible σ* = 12,7 % (E39b, [protocole](protocoles/E39b_scenarios_cible.md))**, c'est-à-dire un épisode type partant d'un marché au niveau de volatilité visé :

| Scénario | Facteur d'échelle | Perte max. stratégie | Perte max. buy & hold | Perte stratégie / buy & hold | Pire semaine | Position moyenne | Séance de l'arrêt (−9 %) |
|---|---|---|---|---|---|---|---|
| Nikkei 1990–1992 | 1,45 | −48 % | −78 % | 0,62 | −9,0 % | 0,39 | 36 |
| Nikkei 2000–2003 | 0,62 | −44 % | −45 % | **0,98** | −5,8 % | 0,84 | 87 |
| S&P 500 2008–2009 | 0,79 | −23 % | −45 % | 0,52 | −4,2 % | 0,65 | 127 |
| FTSE 2008–2012 | 0,73 | −25 % | −35 % | 0,72 | −8,4 % | 0,84 | 123 |
| S&P 500 2020 | 1,01 | −15 % | −34 % | 0,42 | −9,8 % | 0,60 | 39 |
| Hang Seng 2018–2024 | 1,12 | −47 % | −61 % | 0,78 | −7,7 % | 0,57 | 63 |

- **L'arrêt se déclenche toujours** (séances 36 à 127).
- **La protection face au buy & hold est modeste** : la stratégie subit de 42 % à 98 % de la perte. Elle est quasi nulle dans la baisse lente du Nikkei 2000–2003 (−44 % contre −45 %).
- **Conclusion pour la décision d'argent réel** : la stratégie réduit la perte dans les krachs rapides (environ de moitié). Elle ne protège presque pas dans les baisses lentes, et c'est l'arrêt de −9 %, pas le ciblage, qui limite alors la perte.

## 5. Déclencheurs d'arrêt et suivi
- **Arrêt de sécurité** (E11) : drawdown du portefeuille papier sous −9,0 %, soit le pire cas sur vingt d'une enveloppe simulée sur l'entraînement.
- **Arrêt technique** (E11) : plus de 4 séances rattrapées, ou un écart non expliqué entre le signal en direct et celui du backtest.
- **Suivi continu** : e-processus de calibration (NP-20, `outils/surveillance.py`), en ombre sur E11 (`python -m experiences.np20_ombre`, [`np20_ombre.md`](../resultats/np20_ombre.md)). Alerte si l'e-valeur atteint 20 (au plus 5 % de fausses alertes). Il détecte une sous-estimation de 30 % de la volatilité en 142 séances en médiane : utile sur la durée, presque muet sur 40 séances. **Limite signalée par la revue n°5 (FAI-51, simulée par elle, non refaite ici)** : après deux ans calmes, la même panne n'est vue qu'en 1 198 séances ; après cinq ans, 64 % des pannes ne sont pas vues en dix ans. Remède prévu : un e-détecteur (NP-55). À comparer à la règle d'arrêt (DEC-07, E34).

## 6. Gouvernance
- **Responsable** : Victor Bessaguet, qui décide seul de tout passage à l'argent réel (D3, D5).
- **Remise en cause** : chaque expérience est préenregistrée et journalisée ; les résultats négatifs sont publiés (papier P1).
- **Revue** : relecture extérieure du papier et de cette fiche à prévoir (P11).

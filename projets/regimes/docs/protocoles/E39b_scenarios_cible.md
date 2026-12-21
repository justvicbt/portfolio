# E39b — Avenant à E39 : scénarios ramenés à la cible σ* (sensibilité)

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer le rejeu. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 21/12/2026. Décision de Victor (21/12/2026, P20) : sensibilité d'E39. **Statut : validé par Victor le 21/12/2026, avant tout lancement** (protocole commité tel quel en `7280483`, seule cette ligne a changé).
- **Hypothèse** : aucune (outil). **0 essai**, 0 test.

## Pourquoi
E39 a ramené chaque scénario à la volatilité EWM *actuelle* du S&P 500 (26,9 % au 18/12/2026, plus du double de σ*). Les rendements ont ainsi été multipliés par 1,3 à 3,1, et certains chemins sont devenus extrêmes (buy & hold −98 % pour le Nikkei 1990–1992). E39b décrit un épisode type, qui partirait d'un marché au niveau de volatilité visé par la stratégie.

## Seul changement par rapport à E39
Facteur d'échelle = **σ* d'E11 (12,68 %)** / volatilité du marché du scénario sur les 250 séances avant la plage, au lieu de la volatilité EWM actuelle. Scénarios, plages, stratégie (fonctions d'E11 importées sans modification), état de départ, sorties et tests : **identiques à E39**.

Commande : `python -m experiences.e39_scenarios cible` → `resultats/experiences/e39b_scenarios_cible.csv`.

## Prédiction
Des facteurs d'échelle de 0,6 à 1,5 ; des pertes du buy & hold proches des pertes historiques ; un arrêt de −9 % encore déclenché dans les krachs (2008, 2020, FTSE), plus tard ou pas du tout dans certaines baisses lentes.

## Résultat
*Lancé le 21/12/2026 après validation (`python -m experiences.e39_scenarios cible`) ; sortie `resultats/experiences/e39b_scenarios_cible.csv`. Échelle : σ* = 12,68 %.*

| Scénario | Facteur d'échelle | Perte max. stratégie | Perte max. buy & hold | Perte stratégie / buy & hold | Pire semaine | Position moyenne | Séance de l'arrêt (−9 %) |
|---|---|---|---|---|---|---|---|
| Nikkei 1990–1992 | 1,45 | −48 % | −78 % | 0,62 | −9,0 % | 0,39 | 36 |
| Nikkei 2000–2003 | 0,62 | −44 % | −45 % | **0,98** | −5,8 % | 0,84 | 87 |
| S&P 500 2008–2009 | 0,79 | −23 % | −45 % | 0,52 | −4,2 % | 0,65 | 127 |
| FTSE 2008–2012 | 0,73 | −25 % | −35 % | 0,72 | −8,4 % | 0,84 | 123 |
| S&P 500 2020 | 1,01 | −15 % | −34 % | 0,42 | −9,8 % | 0,60 | 39 |
| Hang Seng 2018–2024 | 1,12 | −47 % | −61 % | 0,78 | −7,7 % | 0,57 | 63 |

- **L'arrêt de −9 % se déclenche dans les six scénarios** (séances 36 à 127). **Prédiction en partie fausse** : j'attendais qu'il ne se déclenche pas dans certaines baisses lentes. Facteurs d'échelle de 0,62 à 1,45, comme prévu.
- **Ramenée à un épisode type, la protection est modeste** : la stratégie perd de 42 % (2020) à 98 % (Nikkei 2000–2003) de la perte du buy & hold. Avec l'échelle d'E39 (volatilité actuelle), c'était de 25 % à 50 %.
- **Nikkei 2000–2003 : presque aucune protection** (−44 % contre −45 %). La volatilité y restait proche de la cible, et l'exposition moyenne était de 0,84. C'est cohérent avec E28 : dans les baisses lentes, le ciblage n'évite presque rien.
- **Essais** : 0 ; tests : 0.

## Écarts au protocole
- Aucun.
- **Date corrigée** : ce protocole et son résultat portaient la date du 22/12/2026 ; tout s'est passé le **21/12/2026**. Erreur de datation de ma part, corrigée le jour même ; aucun calcul n'est touché.

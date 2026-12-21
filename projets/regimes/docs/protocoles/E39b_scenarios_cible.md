# E39b — Avenant à E39 : scénarios ramenés à la cible σ* (sensibilité)

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer le rejeu. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 22/12/2026. Décision de Victor (22/12/2026, P20) : sensibilité d'E39. **Statut : en attente de la validation finale de Victor. Rien ne sera lancé avant.**
- **Hypothèse** : aucune (outil). **0 essai**, 0 test.

## Pourquoi
E39 a ramené chaque scénario à la volatilité EWM *actuelle* du S&P 500 (26,9 % au 18/12/2026, plus du double de σ*). Les rendements ont ainsi été multipliés par 1,3 à 3,1, et certains chemins sont devenus extrêmes (buy & hold −98 % pour le Nikkei 1990–1992). E39b décrit un épisode type, qui partirait d'un marché au niveau de volatilité visé par la stratégie.

## Seul changement par rapport à E39
Facteur d'échelle = **σ* d'E11 (12,68 %)** / volatilité du marché du scénario sur les 250 séances avant la plage, au lieu de la volatilité EWM actuelle. Scénarios, plages, stratégie (fonctions d'E11 importées sans modification), état de départ, sorties et tests : **identiques à E39**.

Commande : `python -m experiences.e39_scenarios cible` → `resultats/experiences/e39b_scenarios_cible.csv`.

## Prédiction
Des facteurs d'échelle de 0,6 à 1,5 ; des pertes du buy & hold proches des pertes historiques ; un arrêt de −9 % encore déclenché dans les krachs (2008, 2020, FTSE), plus tard ou pas du tout dans certaines baisses lentes.

## Résultat
*(rempli après le rejeu)*

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*

# E22 — Variantes publiées du ciblage : volatilité baissière (Wang-Yan) et ciblage conditionnel (Bongaerts)

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 21/12/2026. Origine : dossier complet v2, NP-27, tâche 11. Données déjà vues, donc confirmatoire et non découverte. **Statut : validé par Victor le 21/12/2026, avant tout lancement sur les données de test** (protocole commité tel quel en `e2432bc`, seule cette ligne a changé).
- **Hypothèses** ([registre](../hypotheses.md)) :
  - **H58 v2** : *le ciblage par la volatilité baissière (Wang et Yan 2021) a une meilleure CDaR que le ciblage standard* ;
  - **H59 v2** : *le ciblage conditionnel aux extrêmes (Bongaerts, Kang et van Dijk 2020) a une meilleure CDaR et moins de rotation que le ciblage standard*.
- **Papier** : P2.

## Règles (paramètres des articles, textes intégraux lus)
Les deux règles rééquilibrent **chaque mois** à partir des rendements quotidiens du mois précédent, **sans levier** (exposition ≤ 1, adaptation du projet). Le dernier jour du mois est exclu des calculs, comme chez Bongaerts : la position est connue deux jours avant son application, selon la convention du projet. Pour Wang-Yan, c'est une adaptation.

- **Wang-Yan** (éq. 3 et 5) :
  - σ_baisse = √Σ r_j² sur les jours négatifs du mois, mois précédent ajouté si moins de 3 jours négatifs ;
  - exposition = min(1, c / σ_baisse) ;
  - c = médiane d'entraînement (1990–2007) de σ_baisse. L'article fixe c* après coup et ne publie pas de version en temps réel : adaptation déclarée, sur le modèle de σ* du projet.
- **Bongaerts** (éq. 3) :
  - si l'écart-type des rendements quotidiens du mois est dans le **quintile supérieur** de tous les mois jusqu'à ce mois, exposition = min(1, σ_cible / σ̂), sinon 1 ;
  - σ_cible = écart-type de tous les rendements jusqu'au mois (au moins 10 ans d'historique, sinon exposition 1).
  - Sans levier, l'état « bas » ne change rien (l'article y monte jusqu'à 200 %).
- **Référence** : le ciblage standard du projet (EWM span 20, cible = médiane d'entraînement, position à t + 2), comme dans E12.

## Données
**7 marchés** (Nasdaq-100 retiré, doublon du S&P 500 : FAI-33), du 2008-01-01 au 2026-12-16, calendrier commun (union des jours ; jour fermé : rendement nul). Coûts de 10 pb par unité de changement de position. Réserves non chargées.

## Méthode
- **Principal (par hypothèse)** : écart moyen sur les 7 marchés de CDaR 95 % (variante) − CDaR 95 % (standard). IC à 95 % par bootstrap à blocs **circulaires** de 60 jours, mêmes jours pour tous les marchés (test conjoint, dépendance entre marchés gardée : FAI-14), 2 000 tirages, graine 20261228.
- **Secondaires** :
  - rotation annuelle moyenne (critère de H59 v2) ;
  - écart de durée sous l'eau (H58 v2) ;
  - expositions moyennes : un gain de CDaR venu d'une exposition plus basse ne serait pas du timing.

## Variantes et nombre d'essais
2 variantes × 7 marchés = **14 essais** (compteur 127 → 141, reste 59). Tests : +2 (H58 v2, H59 v2).

## Puissance (entraînement 1990–2007, `python -m experiences.e22_variantes puissance`)

| Variante | Écart moyen de CDaR (entraînement) | Écart-type | MDE | Rotation / an | Exposition moyenne |
|---|---|---|---|---|---|
| Wang-Yan | +4,8 pt | 1,5 pt | 4,2 pt | 1,6 | 0,80 |
| Bongaerts | −1,1 pt | 2,0 pt | 5,6 pt | 0,6 | 0,90 |
| Standard | — | — | — | 4,3 | 0,82 |

- **Règle 1,5** :
  - **H58 v2** : effet plausible +4,8 pt (entraînement), MDE 4,2 pt, rapport 0,88, donc **test confirmatoire**. Son exposition est proche du standard : son avantage d'entraînement ne vient pas d'une exposition plus basse.
  - **H59 v2** : effet plausible négatif ou nul sur l'entraînement (la règle reste inactive les 10 premières années), donc **estimation**.
- L'IC de l'entraînement est calculé sur 500 tirages ; le test en utilisera 2 000.

## Critère de décision (fixé à l'avance)
- **H58 v2** : démontrée si la borne basse de l'IC de l'écart moyen de CDaR est positive ; contredite si la borne haute est négative ; sinon non démontrée, avec la borne.
- **H59 v2** : même règle pour la CDaR, **et** rotation moyenne plus basse que le standard pour être démontrée. Estimation : un « non démontrée » voudra dire puissance insuffisante.

## Prédiction
- **H58 v2 non démontrée** : un avantage de CDaR positif mais plus petit que sur l'entraînement (+1 à +3 pt), IC à cheval sur zéro. Wang et Yan travaillent sur des facteurs mensuels ; sur indices quotidiens, la semi-variance mensuelle est bruitée.
- **H59 v2 non démontrée** : écart de CDaR proche de zéro ou négatif (exposition plus haute), mais rotation bien plus basse (environ 0,6 contre 4,3 par an).

## Tests écrits avant le lancement (données simulées)
- σ_baisse et règle des trois jours ; exposition décidée sur un mois et appliquée au suivant, plafonnée à 1 ; Bongaerts n'agit que dans le quintile haut.
- **Anticipation** : positions des deux règles vérifiées par l'outil E08 ; test du test (une exposition appliquée au mois qui l'a produite est détectée).
- Verdicts et verrou.

## Risques et biais connus
- **Données déjà vues**, mais variantes publiées, non choisies sur ces données.
- **Rééquilibrage mensuel** contre quotidien pour le standard : la comparaison mélange la règle et la fréquence, comme dans les articles.
- **Cible de Wang-Yan adaptée** (médiane d'entraînement).
- **Bongaerts sans levier** : la moitié de sa règle, l'état bas avec levier, est retirée.

## Résultat
*Lancé le 21/12/2026 après validation (`python -m experiences.e22_variantes`) ; sortie `resultats/experiences/e22_variantes.csv`.*

| Variante | Écart moyen de CDaR (variante − standard) | IC à 95 % | Rotation / an (standard 4,24) | Exposition moyenne (standard 0,83) | Écart de durée sous l'eau |
|---|---|---|---|---|---|
| Wang-Yan | **+2,4 pt** | [−1,3 ; +8,6] | 1,80 | 0,80 | −401 jours |
| Bongaerts | **−1,9 pt** | [−7,9 ; +5,0] | 0,74 | 0,90 | −438 jours |

- **H58 v2 non démontrée, effet inférieur à 8,6 pt.** L'avantage est positif mais deux fois plus petit que sur l'entraînement (+4,8 pt).
- **H59 v2 non démontrée, effet inférieur à 5,0 pt**, mais rotation 5,7 fois plus basse. Le critère de rotation est atteint, pas celui de CDaR.
- **Prédictions justes** : Wang-Yan entre +1 et +3 pt avec un IC à cheval sur zéro ; Bongaerts proche de zéro ou négatif, rotation bien plus basse.
- **Puissance** : l'écart-type du test (2,5 pt pour Wang-Yan) dépasse celui de l'entraînement (1,5 pt), d'où un MDE réel de 7,1 pt au lieu de 4,2. Même phénomène que dans E36 : la dispersion d'entraînement sous-estime celle d'une période qui contient 2008 et 2020.
- **Descriptif** : les deux variantes passent environ 400 jours de moins sous l'eau que le standard, en moyenne par marché. Bongaerts, plus exposée, se rétablit plus vite.
- **Essais** : 14 (compteur 127 → 141, reste 59) ; tests : +2.

## Écarts au protocole
- Aucun.

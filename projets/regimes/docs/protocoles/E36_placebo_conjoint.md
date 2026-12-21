# E36 — Placebo conjoint du ciblage de volatilité : un seul test au lieu d'un décompte de marchés

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 21/12/2026. Origine : dossier complet v2, revue n°4 (FAI-23, NP-31), tâche 2a, acceptée dans son principe par Victor le 20/12/2026. **Statut : en attente de la validation finale de Victor. Rien ne sera lancé sur les données de test avant.**
- **Hypothèse testée** : **H72** ([registre](../hypotheses.md)) : *en moyenne sur les marchés, le ciblage de volatilité a une CDaR à 95 % meilleure que ses placebos à exposition égale, quand les mêmes permutations de blocs sont appliquées à tous les marchés.*
- **Papier** : P1 (corrige la phrase du résumé qui compte les marchés pour E12).

## Question
E12 a jugé le timing du ciblage marché par marché, puis compté les marchés (« 3 sur 8 » en CDaR, « 6 sur 8 » en drawdown maximal). E14 a montré qu'un tel décompte ne prouve rien quand les marchés sont liés (environ 1,4 marché indépendant sur 8). Un seul test conjoint dit-il que le timing du ciblage bat, en moyenne, des placebos à exposition égale ?

## Estimand et poids (FAI-31)
- **Estimand** : Δ = moyenne, à poids égaux, sur **7 marchés** (S&P 500, DAX, Nikkei 225, FTSE 100, Hang Seng, TSX, SMI) de [CDaR 95 % (ciblage) − CDaR 95 % (placebo)].
- **Le Nasdaq-100 est retiré** : doublon du S&P 500 (corrélation hebdomadaire 0,92). Les États-Unis ne comptent donc qu'une fois. C'est la règle recommandée par FAI-33 : retirer un doublon plutôt que raccourcir la fenêtre des autres.
- **Secondaire préenregistré** : le même test « sans chaque marché » (7 calculs).

## Hypothèse et prédiction
- **Ce qui est déjà connu** : E12 a publié, marché par marché, la CDaR du ciblage et la médiane de ses placebos sur les mêmes données. L'écart moyen sur ces 7 marchés vaut **+6,4 points** (de −6,7 pour le Hang Seng à +15,6 pour le S&P 500). E36 n'apporte donc **pas de preuve indépendante d'E12** : il corrige la manière de conclure.
- **Prédiction : H72 démontrée** (p < 0,05), avec un écart moyen médian d'environ +6 points, sauf si la dispersion des placebos conjoints est bien plus forte en test que sur l'entraînement (écart-type de 2,5 points). Le test « sans le Hang Seng » donnera un p plus faible encore.
- **Conséquence écrite d'avance** : démontrée, le résumé du papier remplace le décompte « 3 sur 8 / 6 sur 8 » par ce test unique, avec sa valeur ; non démontrée, il écrit que le timing du ciblage n'est pas démontré en moyenne, avec la borne de l'effet.

## Données
- **7 marchés déjà vus** (confirmatoire), positions d'E12 sans changement (ciblage de volatilité, cible = médiane d'entraînement, position appliquée à t+2).
- **Fenêtre** : 2008-01-01 → **2026-12-16** pour les 7 marchés (FAI-33) : elle inclut le krach rapide d'avril 2025, que la fenêtre d'E14 excluait.
- **Calendrier commun** : union des jours de cotation ; un jour où un marché est fermé, son rendement vaut 0 et sa position ne change pas (aucun coût).
- **Réservés, non chargés** : CAC 40, US 1926–1984 et, si la licence le permet, US 1885–1925 (R42).

## Méthode
- **Placebos conjoints** : 1 000 permutations des blocs consécutifs de **60 jours** du calendrier commun (graine 20261221). **La même permutation** s'applique aux positions des 7 marchés, ce qui garde la dépendance entre marchés. Coûts de 10 pb recalculés sur chaque placebo.
- **Statistique** : pour chaque placebo b, Δ_b = moyenne sur les marchés de [CDaR(ciblage) − CDaR(placebo b)]. **p = part des placebos où Δ_b ≤ 0.**
- Biais connu, en faveur du ciblage (comme dans E12) : les coutures entre blocs ajoutent un peu de rotation aux placebos.

## Variantes et nombre d'essais
Une seule famille de placebos conjoints sur des positions déjà comptées : **1 essai**.
**Budget** : compteur 124 → 125 ; reste 75 sur 200. Compteur de tests (NP-37) : +1.

## Métriques
- **Principale (une seule)** : p, et l'écart moyen médian Δ (médiane des Δ_b).
- **Secondaires** : p « sans chaque marché » ; écart médian par marché ; même test avec des blocs de 20 et 120 jours (FAI-18, sensibilité déclarée, sans effet sur le verdict).

## Puissance (sur l'entraînement 1990–2007 seulement)
`python -m experiences.e36_placebo_conjoint puissance` :
- écart-type de Δ_b : **2,5 points** ; **MDE ≈ 6,1 points** (test unilatéral à 5 %, puissance 80 %) ;
- sur l'entraînement, le ciblage ne bat pas ses placebos conjoints : écart moyen médian +0,1 point, p = 0,48 (cohérent avec E12 : 2 marchés sur 8 au-dessus de 95 % sur l'entraînement).
- **Règle MDE / effet plausible (FAI-29)** : effet plausible +6,4 points (E12, publié) ; MDE / effet = 0,96 ≤ 1,5 : **le test est lancé comme test confirmatoire.**
- **Plus petite valeur d'effet d'intérêt** : 3 points de CDaR en moyenne (en dessous, l'avantage du timing ne justifierait pas la complexité face à une exposition fixe).

## Critère de décision (fixé à l'avance)
- **H72 démontrée si** p < 0,05.
- **Non démontrée sinon**, avec la borne : « effet inférieur à X », X = 95e centile de la distribution des Δ_b.
- **Contredite si** p > 0,95 (le timing fait en moyenne pire que ses placebos).

## Tests écrits avant le lancement (données simulées uniquement)
- Les permutations gardent exactement les mêmes jours ; la même permutation s'applique à tous les marchés.
- **Test du test** : sur des marchés simulés où la volatilité annonce les pertes, p < 0,05 ; avec des positions aléatoires, p reste loin de 0.
- Calendrier commun (jours fermés à rendement nul et position inchangée) ; règle de décision ; verrou de validation.

## Risques et biais connus
- **Confirmatoire, pas indépendant** d'E12 (mêmes données, mêmes positions).
- **Une seule taille de bloc** pour la décision (60 jours), d'autres en secondaire.
- **Les blocs de 60 jours sont plus courts que les baisses lentes** (FAI-26) : le placebo garde une partie du timing à l'intérieur des blocs.
- **Poids égaux** : l'estimand dépend du choix des 7 marchés ; le calcul « sans chaque marché » le montre.

## Résultat
*(rempli après l'expérience)*

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*

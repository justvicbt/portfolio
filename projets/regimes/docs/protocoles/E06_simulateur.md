# E06 — Simulateur à régimes connus

- **Hypothèses** : H16, H22, et support de H14 et H15 · **Piste** : P25 · **Statut** : brouillon

## Question
Sur des séries où l'on **connaît** les vrais régimes, quels détecteurs voient les changements le plus vite, avec le moins de fausses alertes ?

## Générateurs (du plus simple au plus réaliste)
1. **HMM gaussien à 2 états**, paramètres calibrés sur le Nasdaq-100 (moyennes, volatilités, matrice de transition).
2. **Semi-markovien** : durées tirées d'une loi empirique (bootstrap des durées observées) ou d'une loi de Weibull, ce qui crée une dépendance à la durée.
3. **Volatilité GARCH par régime** + queues épaisses (loi de Student, environ 4 degrés de liberté).
4. **Ruptures** : régimes qui ne reviennent pas (nouvelle moyenne, nouvelle volatilité).
5. **Bootstrap par régime** : rendements réels du Nasdaq-100 tirés par blocs, conditionnellement au régime ex post. Les queues sont réalistes, l'étiquetage est imparfait.

## Détecteurs à comparer
Règle 200 jours, règle volatilité, HMM filtré, jump model en ligne, sparse jump model, BOCPD, K-means glissant. Chacun est entraîné sur la première moitié et évalué en ligne sur la seconde.

## Métriques (par détecteur × générateur, 200 simulations)
- Délai de détection : médiane et 90e centile du nombre de jours entre le vrai changement et la détection.
- Fausses bascules par an.
- Précision par jour (avec et sans tolérance de 5 jours).
- Valeur économique de la stratégie 0/1, nette de coûts.

## Variantes et nombre d'essais
Données simulées : ne comptent pas dans le compteur des essais sur données réelles (à noter séparément).

## Critère de décision
- **H16** non réfutée si le jump model a un délai médian strictement inférieur à celui du HMM, à fausses bascules égales (±10 %), sur au moins 3 générateurs sur 5.

## Livrables
- `simulation/generateurs.py`, testé : vérifier que les paramètres estimés sur une longue simulation retrouvent ceux de départ.
- Courbe « délai contre fausses bascules » par détecteur : c'est le cœur du banc d'essai (Plan C).

## Résultat
*(à remplir)*

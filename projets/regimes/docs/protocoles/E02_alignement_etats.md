# E02 — Inversion des étiquettes au réentraînement

- **Hypothèse** : H15 · **Piste** : P2 · **Statut** : brouillon

## Question
Quand on réajuste un HMM ou un jump model à intervalles réguliers, à quelle fréquence l'état « haussier » change-t-il de numéro, et quel est l'effet sur un backtest qui ne le contrôle pas ?

## Hypothèse et prédiction
Plus de 2 % des réajustements inversent les étiquettes quand on ne fixe pas l'ordre des états. L'effet est plus fort pour le HMM (initialisation aléatoire) que pour le jump model trié par `sort_by="cumret"`.

## Données
Nasdaq-100 + 2 marchés (dès qu'ils sont disponibles). Walk-forward de 2008 à 2024, réajustement mensuel sur fenêtre glissante de 10 ans (et en variante, fenêtre qui s'agrandit).

## Méthode
- À chaque réajustement, comparer les centres (moyennes) des états anciens et nouveaux.
- **Inversion** : l'appariement de coût minimal (méthode hongroise sur la distance entre centres) n'est pas l'identité.
- Trois variantes de backtest :
  1. numéros bruts (comme LSEG) ;
  2. états alignés par appariement hongrois ;
  3. états triés par une statistique stable (volatilité moyenne de l'état).

## Variantes et nombre d'essais
2 modèles × 3 variantes × 1 fenêtre = 6 (+ 6 si fenêtre croissante).

## Métriques
- **Principale** : % de réajustements avec inversion.
- Secondaires : écart de Sharpe et de drawdown entre la variante 1 et les variantes 2–3.

## Critère de décision
- **Non réfutée** si l'inversion dépasse 2 % pour au moins un modèle.
- **Réfutée** si elle reste ≤ 2 % partout : on documente que c'est un risque théorique avec ces bibliothèques et ces réglages.

## Livrable
Une fonction `aligner_etats(centres_anciens, centres_nouveaux) -> permutation` testée (cas avec 2 et 3 états, cas d'égalité).

## Résultat
*(à remplir)*

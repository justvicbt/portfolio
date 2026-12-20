# EXX — Titre de l'expérience

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** :
- **Hypothèse(s) testée(s)** : H… ([registre](../hypotheses.md))
- **Piste** : P… ([pistes](../pistes.md))

## Question
Une phrase.

## Hypothèse et prédiction
Ce que je m'attends à voir, avec un chiffre si possible.

## Données
- Marché(s), fréquence, source, période d'entraînement, de validation et de test.
- Ce qui est **interdit** : par exemple, regarder la période de test avant la fin du protocole.

## Méthode
- Variables (toutes calculées sur le passé).
- Modèle(s) et paramètres. D'où viennent les paramètres : fixés à l'avance, ou choisis sur la validation (et comment) ?
- Règle de trading, coûts, délai d'exécution.

## Variantes et nombre d'essais
Liste exacte des variantes évaluées sur le test. Ce nombre s'ajoute au compteur du journal.
**Budget** : essais consommés par ce protocole, compteur avant et après, et reste sur le budget de 200 (voir `journal_essais.md`).

## Métriques
Principale (une seule) et secondaires. Par défaut, en secondaires : CDaR à 95 %, Ulcer, durée sous l'eau et CVaR à 95 % (`outils/risque.py`), car le drawdown maximal ne repose que sur un épisode.

## Puissance (obligatoire, ajoutée le 19/12/2026)
- **Effet minimal détectable (MDE)** de la métrique principale, à 80 % de puissance et 95 % de confiance (`outils/puissance.py`).
- **Données utilisées** : l'entraînement ou des données simulées, **jamais le test**. Dire lesquelles.
- **Décision si le MDE est trop grand** (plus grand que l'effet plausible) : changer de métrique, allonger les données, ou écrire d'avance que « réfutée » voudra dire « absence de preuve ».

## Critère de décision (fixé à l'avance)
- **Hypothèse non réfutée si** :
- **Hypothèse réfutée si** :
- **Non concluant si** :

## Risques et biais connus
Ce qui pourrait fausser le résultat, et ce qu'on fait pour l'éviter.

## Résultat
*(rempli après l'expérience)*

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*

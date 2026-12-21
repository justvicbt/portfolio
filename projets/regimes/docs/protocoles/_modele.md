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
- **MDE / effet plausible (règle 1,5, revue n°4 FAI-29)** : effet plausible écrit d'avance (source : entraînement, résultats publiés ou littérature) ; un test confirmatoire n'est lancé que si MDE ≤ 1,5 × effet plausible. Sinon, le protocole devient une **estimation** (IC et borne, sans verdict) ou est repensé.
- **Plus petite valeur d'effet d'intérêt** (NP-38) : en dessous, l'effet ne compte pas en pratique ; prévoir un test d'équivalence (TOST, Lakens 2017) si l'on veut conclure à l'absence d'effet.

## Estimand, unité d'inférence et blocs (revue n°4, FAI-26, FAI-31)
- **Estimand et poids** : ce qui est estimé exactement (par exemple, moyenne à poids égaux sur des marchés nommés), poids fixés d'avance, calcul « sans chaque marché » en secondaire. Multi-marchés : retirer un doublon plutôt que raccourcir la fenêtre des autres (FAI-33).
- **Unité d'inférence et taille des blocs** : jour, bloc, épisode ou marché ; justifier que les blocs sont assez longs pour les épisodes qui comptent. Bootstrap : blocs **circulaires** (`indices_bootstrap`) ; pour une mesure de chemin, rapporter aussi le centre bootstrap et l'IC basique.
- **Placebo** : une seule taille de bloc pour la décision ; grille 20, 60, 120, 250 jours en secondaire (FAI-18).

## Statuts de décision (NP-38)
« démontrée » (IC du bon côté) ; « non démontrée, effet inférieur à X » (IC contenant zéro, X = borne haute) ; « contredite » (IC entièrement du mauvais côté). Le mot « réfutée » ne s'emploie plus seul pour un IC qui contient zéro.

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

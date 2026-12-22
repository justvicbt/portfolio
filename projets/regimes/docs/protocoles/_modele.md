# EXX — Titre de l'expérience

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** :
- **Hypothèse(s) testée(s)** : H… ([registre](../hypotheses.md))
- **Piste** : P… ([pistes](../pistes.md))
- **Maillon du fil rouge** : 1 à 6 (revue n°5, section 2, reprise dans [`plans.md`](../plans.md))
- **Push avant lancement (D13)** : le protocole est poussé sur GitHub avant tout lancement, puis Victor le relit le temps qu'il veut avant de valider.

*Modèle v3 (22/12/2026, revue n°5). Les protocoles antérieurs gardent les règles de leur version.*

## Question
Une phrase.

## Hypothèse et prédiction
Ce que je m'attends à voir, avec un chiffre si possible **et une probabilité pour chaque issue** (elles serviront à mesurer si les prédictions sont trop optimistes, NP-46). Victor ajoute, s'il le souhaite, sa propre prédiction.

## Données
- Marché(s), fréquence, source, période d'entraînement, de validation et de test.
- Ce qui est **interdit** : par exemple, regarder la période de test avant la fin du protocole.

## Méthode
- Variables (toutes calculées sur le passé).
- Modèle(s) et paramètres. D'où viennent les paramètres : fixés à l'avance, ou choisis sur la validation (et comment) ?
- Règle de trading, coûts, délai d'exécution.

## Variantes et nombre d'essais
Liste exacte des variantes évaluées sur le test. Ce nombre s'ajoute au compteur du journal.
**Comptage (D14, à partir d'E44)** : 1 essai par statistique conjointe calculée sur un univers fixé d'avance ; 1 essai par actif seulement si l'on choisit ensuite un actif ou une variante. Le passé n'est pas recompté.
**Budget** : essais consommés par ce protocole, compteur avant et après, et reste sur le budget de 200 (voir `journal_essais.md`).

## Métriques
Principale (une seule) et secondaires. Par défaut, en secondaires : CDaR à 95 %, Ulcer, durée sous l'eau et CVaR à 95 % (`outils/risque.py`), car le drawdown maximal ne repose que sur un épisode.

## Puissance (obligatoire, ajoutée le 19/12/2026)
- **Effet minimal détectable (MDE)** de la métrique principale, à 80 % de puissance et 95 % de confiance (`outils/puissance.py`).
- **Données utilisées** : l'entraînement ou des données simulées, **jamais le test**. Dire lesquelles.
- **Décision si le MDE est trop grand** (plus grand que l'effet plausible) : changer de métrique, allonger les données, ou écrire d'avance que « réfutée » voudra dire « absence de preuve ».
- **Règle de puissance v2 (NP-45, remplace la règle 1,5)** : effet plausible écrit d'avance, avec sa source. Le test n'est confirmatoire que si la puissance atteint **80 % avec un effet divisé par deux et une dispersion multipliée par 1,5** (`puissance_prudente`, facteurs suivis dans [`facteurs_prudence.md`](../facteurs_prudence.md)). Écrire la puissance avant et après prudence. Sinon, le protocole est une **estimation** (IC et borne) ou il est repensé. *L'ancienne règle, MDE ≤ 1,5 × effet, acceptait des tests à 46 % de puissance.*
- **Plus petite valeur d'effet d'intérêt** (NP-38) : en dessous, l'effet ne compte pas en pratique ; prévoir un test d'équivalence (TOST, Lakens 2017) si l'on veut conclure à l'absence d'effet.

## Estimand, unité d'inférence et blocs (revue n°4, FAI-26, FAI-31)
- **Estimand et poids** : ce qui est estimé exactement (par exemple, moyenne à poids égaux sur des marchés nommés), poids fixés d'avance, calcul « sans chaque marché » en secondaire. Multi-marchés : retirer un doublon plutôt que raccourcir la fenêtre des autres (FAI-33).
- **Unité d'inférence et taille des blocs** : jour, bloc, épisode ou marché ; justifier que les blocs sont assez longs pour les épisodes qui comptent. Bootstrap : blocs **circulaires** (`indices_bootstrap`) ; pour une mesure de chemin, rapporter aussi le centre bootstrap. L'IC basique n'est plus rapporté : sa couverture simulée n'est que de 51 à 76 % ([E45](E45_intervalle_final.md)). Pour un écart entre une règle et le **buy & hold**, le percentile simple est trop étroit (81 à 82 % sur 7 marchés) : l'élargir ×1,5 et le dire.
- **Contrôle à exposition égale (FAI-49)** : toute variante qui peut réduire l'exposition est comparée, **en critère principal**, à la référence ramenée à la même exposition moyenne. Publier l'exposition moyenne.
- **Période d'un épisode (FAI-47)** : celle de son **creux**, jamais celle de son pic. Dire où tombe la crise de 2008 dès qu'un texte parle d'« épisodes de 2008–2026 ».
- **Pas de classe vide (FAI-53)** : si le contrôle du mécanisme n'est pas testable sur l'entraînement, changer de mesure avant la validation. Préférer une mesure continue à des classes.
- **Choix après coup** : si une statistique a été choisie parmi plusieurs, le seuil porte sur le maximum de toutes celles qui ont été essayées.
- **Placebo** : une seule taille de bloc pour la décision ; grille 20, 60, 120, 250 jours en secondaire (FAI-18).

## Statuts de décision (NP-38)
« démontrée » (IC du bon côté) ; « non démontrée, effet inférieur à X » (IC contenant zéro, X = borne haute) ; « contredite » (IC entièrement du mauvais côté). Le mot « réfutée » ne s'emploie plus seul pour un IC qui contient zéro.

## Critère de décision (fixé à l'avance)
- **Hypothèse non réfutée si** :
- **Hypothèse réfutée si** :
- **Non concluant si** :

## Garde-fous (FAI-44)
Tolérances fixées ici, avant le lancement (par défaut 1e-9 pour un recalcul en flottants). Un garde-fou déclenché **arrête** l'expérience jusqu'à un avenant écrit ; on ne relève pas une tolérance après avoir vu le blocage.

## Risques et biais connus
Ce qui pourrait fausser le résultat, et ce qu'on fait pour l'éviter.

## Résultat
*(rempli après l'expérience)*

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*

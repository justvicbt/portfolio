# E21 (génératif) — La protection du ciblage croît-elle avec le choc de volatilité, au-delà d'un nul GARCH ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 21/12/2026. Origine : dossier complet v2, NP-26 et NP-41, tâche 6. **Génératif** (FAI-34) : données déjà vues, aucun résultat ne sera présenté comme une découverte. **Statut : validé par Victor, avant tout lancement sur les données de test** (protocole commité tel quel en `34ff4e0`, seule cette ligne a changé).
- **Hypothèses** ([registre](../hypotheses.md)) :
  - **H57 v2** : *sur les marchés baissiers datés par Pagan et Sossounov, la part du drawdown évitée par le ciblage croît avec le choc de volatilité plus que sous un nul GARCH* ;
  - **H57 v3** : *la relation dépasse le 95e centile d'un nul GARCH symétrique, mais pas celui d'un nul GJR (asymétrique) : l'effet de levier suffit à l'expliquer*.
- **Papier** : P2.

## Question
Le placebo d'E12 et l'exemple du Hang Seng suggèrent une conjecture : le ciblage protège des krachs rapides accompagnés d'un pic de volatilité, pas des baisses lentes. Pagan et Sossounov (2003, texte intégral lu le 21/12/2026) montrent qu'une marche aléatoire produit déjà les marchés haussiers et baissiers observés, et que seul un modèle asymétrique (EGARCH) en approche la forme. Une relation « choc × protection » observée par épisode peut donc venir du seul regroupement de la volatilité (GARCH) ou de l'effet de levier (GJR). Où se situe la relation observée par rapport à ces deux nuls ?

## Données
- **8 marchés**, du 1er janvier 1990 au 16 décembre 2026 (Nasdaq-100 jusqu'au 27 septembre 2024), données déjà vues. Positions du ciblage identiques à E12 (cible = médiane d'entraînement, position appliquée à t + 2, 10 pb).
- **Épisodes** : marchés baissiers datés par l'algorithme de Pagan et Sossounov (`outils/datation.py`) sur les **prix de fin de mois** de chaque marché.
  - Paramètres publiés, non choisis : fenêtre de 8 mois, bords de 6 mois, cycle de 16 mois, phase de 4 mois sauf variation de plus de 20 %.
  - La règle des 20 % suit l'annexe B (variation de la phase), et non la section 2 (chute en un seul mois).
  - L'algorithme retrouve exactement les six dates du tableau II de l'article sur le S&P 500 de 1985 à 1997 (test).
- **Réserves** (CAC 40, US 1926–1984, US 1885–1925) : non chargées.

## Mesures par épisode (fixées ici)
Fenêtre quotidienne : du premier jour après la fin du mois du pic à la fin du mois du creux.
- **Choc** = volatilité EWM (span 20, annualisée) maximale dans la fenêtre / volatilité EWM au pic.
- **Part évitée** = 1 − (perte du ciblage net sur la fenêtre) / (perte du buy & hold sur la fenêtre).
- **Statistique** : corrélation de Spearman entre choc et part évitée, sur tous les épisodes des 8 marchés.

## Nuls (fixés ici)
- Pour chaque marché, un **GARCH(1,1)** et un **GJR-GARCH(1,1)**, ajustés par maximum de vraisemblance gaussien sur l'**entraînement 1990–2007** (plusieurs points de départ, test du maximum de vraisemblance).
- Simulation sur la longueur de chaque série. Les innovations sont tirées dans les résidus standardisés de l'entraînement, **aux mêmes dates pour les 8 marchés** (chocs communs, donc épisodes groupés comme dans les données).
- Chaque histoire simulée passe par la **même datation** et la **même stratégie** que les données (leçon de Pagan et Sossounov). **1 000 histoires par nul** (graine 20261223).
- Écart au dossier : le nul « bootstrap stationnaire » n'est pas calculé, car il découpe les baisses lentes (FAI-26). La règle du dossier porte sur le nul GARCH.

## Variantes et nombre d'essais
Une seule lecture par épisode d'une configuration déjà comptée (le ciblage d'E12) : **1 essai** (compteur 125 → 126, reste 74). Tests : +2 (H57 v2, H57 v3).

## Métriques
- **Principale** : la corrélation de Spearman observée et son rang dans chacun des deux nuls.
- **Secondaires** :
  - IC à 95 % par bootstrap sur **grappes** d'épisodes, unité d'inférence = l'épisode (FAI-26) ; épisodes dont les creux sont à moins de 90 jours, enchaînés, dans la même grappe ; 2 000 tirages ;
  - nombre d'épisodes et de grappes ; part évitée moyenne des épisodes à choc fort et faible (moitiés au choc médian), descriptive.

## Puissance (simulation seulement, calendrier synthétique, aucun rendement de test lu)
Paramètres ajustés sur l'entraînement ; histoires de la longueur 1990–2026 ; 300 histoires par nul :

| | Épisodes (moyenne) | Spearman moyen | Écart-type | 95e centile |
|---|---|---|---|---|
| Nul GARCH | 75 | 0,24 | 0,13 | 0,45 |
| Nul GJR | 73 | 0,37 | 0,12 | 0,54 |

- **Le regroupement de la volatilité produit déjà une corrélation positive** (0,24) : un « oui, la protection croît avec le choc » sans nul ne prouverait rien.
- Si le vrai monde est GJR, H57 v2 serait démontrée **27 fois sur 100** seulement. Effet minimal détectable ≈ 0,31 au-dessus de la moyenne GARCH, pour un écart plausible (GJR − GARCH) de 0,13 : **rapport 2,5 > 1,5**.
- **Conséquence, règle 1,5** : E21 est une **estimation**, pas un test confirmatoire. Les verdicts ci-dessous sont rapportés, mais un « non démontrée » voudra dire « puissance insuffisante pour distinguer les deux nuls ».
- Sur l'entraînement seul, 31 épisodes en 11 grappes.

## Critère de décision (fixé à l'avance)
- **H57 v2 démontrée** si la corrélation observée dépasse le 95e centile du nul GARCH ; **non démontrée** sinon.
- **H57 v3** :
  - **démontrée** (l'effet de levier suffit) si elle dépasse le 95e centile GARCH sans dépasser celui du GJR ;
  - **contredite** si elle dépasse aussi le 95e centile GJR ;
  - **sans objet** si elle ne dépasse pas le 95e centile GARCH.

## Prédiction
Corrélation observée entre 0,25 et 0,45, au niveau des nuls : **H57 v2 non démontrée**, **H57 v3 sans objet**. Je l'écris d'avance : avec cette puissance, c'est le résultat le plus probable même si la conjecture est vraie.

**Conséquence écrite d'avance** : la phrase de P2 « la protection dépend du choc de volatilité » ne pourra pas s'appuyer sur E21 ; elle restera une conjecture, à tester sur la réserve avec une estimation (D12).

## Tests écrits avant le lancement (données simulées)
- Datation : alternance, phase courte retirée sauf 20 %, bords ; **tableau II de Pagan et Sossounov retrouvé exactement** ; test du test : sans l'exception des 20 %, le krach de 1987 disparaît.
- GARCH et GJR :
  - la récurrence vectorisée égale la boucle ;
  - l'estimateur atteint le maximum de vraisemblance, au moins aussi bon que les vrais paramètres, sur 3 graines ;
  - un GARCH symétrique donne un γ faible (test du test) ;
  - les chocs communs gardent la corrélation entre marchés.
- Épisodes sur un krach simulé ; grappes ; verdicts ; verrou.
- **Défauts trouvés et corrigés avant le lancement** :
  - l'optimiseur s'arrêtait parfois avant le maximum de vraisemblance (plusieurs départs) ;
  - la première version simulait les marchés indépendamment, ce qui rendait le nul trop étroit et le test trop optimiste (innovations communes).

## Risques et biais connus
- **Données déjà vues** ; épisodes groupés (2000–2002, 2008, 2020) : environ 75 épisodes, mais bien moins de grappes indépendantes.
- **Datation mensuelle** : les krachs de moins d'un mois sont lissés au mois.
- **Part évitée instable** quand la perte du buy & hold est faible (petit dénominateur) : la corrélation de rang limite cet effet.
- **Nuls à innovations rééchantillonnées** : ils gardent les queues épaisses de l'entraînement, mais pas les crises plus extrêmes (2008, 2020).
- **Placebo médian d'E12** comme seconde référence (dossier, H57 d'origine) : non repris.

## Résultat
*Lancé le 21/12/2026 après validation (`python -m experiences.e21_choc_protection`, 1 min) ; sorties `resultats/experiences/e21_episodes.csv`, `e21_nuls.csv`, `e21_verdict.csv`.*

- **70 épisodes** (Nasdaq-100 7, S&P 500 6, DAX 10, Nikkei 11, FTSE 8, Hang Seng 10, TSX 9, SMI 9) en **24 grappes**.
- **Spearman(choc, part évitée) = 0,285**, IC par grappes [−0,12 ; +0,54].
- Nul GARCH : moyenne 0,24, 95e centile 0,433 ; la valeur observée est **au rang 63 %**. Nul GJR : moyenne 0,36, 95e centile 0,547 ; rang 24 %.
- **H57 v2 non démontrée ; H57 v3 sans objet.** Prédiction juste (corrélation entre 0,25 et 0,45). Avec une puissance de 27 %, cela veut dire : la relation observée ne se distingue pas de celle que produit le seul regroupement de la volatilité, sans prévisibilité des rendements ; elle n'est pas pour autant réfutée.
- Descriptif (secondaire) : part évitée médiane de 0,12 pour les épisodes à choc fort (au-dessus de 2,85), contre 0,03 pour les chocs faibles. Plus forts chocs : mars 2020 (TSX 15, DAX 8) et 2008 (Nikkei, SMI). Plus faibles : baisses lentes de 1992–1994 et 2004, où le ciblage n'évite presque rien.
- **Conséquence (écrite d'avance)** : la phrase de P2 « la protection dépend du choc de volatilité » ne peut pas s'appuyer sur E21 ; elle reste une conjecture (D12).
- **Essais** : 1 (compteur 125 → 126) ; tests : +2 (H57 v2, H57 v3).

## Écarts au protocole
- Aucun sur le calcul. Après le lancement, `sort=True` a été rendu explicite dans l'alignement des résidus (`pd.concat`), pour faire taire un avertissement de pandas sur un changement futur de comportement ; le tri par défaut actuel était déjà celui-là, et le résultat ne change pas.
- **Date corrigée** : ce protocole et son résultat portaient la date du 22/12/2026 ; tout s'est passé le **21/12/2026**. Erreur de datation de ma part, corrigée le jour même ; aucun calcul n'est touché.

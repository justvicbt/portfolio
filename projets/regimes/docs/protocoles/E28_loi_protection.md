# E28 (génératif) — La loi de protection figée prédit-elle la part évitée par épisode mieux qu'une constante ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 22/12/2026. Origine : dossier complet v2, DEC-01, tâche 7, étape 2. **Génératif** (FAI-34) : épisodes déjà vus. **Statut : en attente de la validation finale de Victor. Rien ne sera lancé sur les données de test avant.**
- **Hypothèse testée** : **H65** ([registre](../hypotheses.md)) : *la formule de DEC-01, figée avant toute lecture des épisodes, prédit la part de perte évitée par le ciblage, épisode par épisode, mieux qu'une constante.* Décision de Victor (22/12/2026) : c'est une **loi explicative**. Ses entrées sont des descripteurs réalisés de l'épisode ; la part évitée n'est jamais utilisée pour régler la formule.
- **Papier** : P2.

## La formule (figée en `a2f46f5`, `outils/protection.py`)
- S = 1 − ((1 + perte)^w̄ − 1) / perte, où w̄ est l'exposition moyenne prédite sur l'épisode : une volatilité qui saute de σ0 à σ1, un estimateur EWM de span 20 en retard (τ ≈ 10 jours) et une position appliquée à t + 2.
- **Entrées** : σ0 (volatilité EWM au pic), σ1 (volatilité réalisée de l'épisode), T (jours), perte du buy & hold sur l'épisode, σ* (cible d'entraînement). **Aucun paramètre ajusté.**
- Vérifiée et choisie **sur données simulées seulement** ([`dec01_formule.md`](../../resultats/dec01_formule.md)). La version composée a été préférée à la version linéaire du dossier, qui surestimait la protection.

## Données
- **Les épisodes d'E21** : 70 marchés baissiers datés par Pagan et Sossounov sur les 8 marchés, 1990–2026, avec les mêmes positions (ciblage d'E12, 10 pb). Données déjà vues.
- **Ce que j'en ai déjà vu**, à déclarer :
  - les résumés d'E21 : part évitée médiane de 0,12 (chocs forts) et de 0,03 (chocs faibles), les cinq plus forts et les quatre plus faibles chocs ;
  - **pas** la formule appliquée à ces épisodes ;
  - ni la distribution des pertes du buy & hold, hormis ces neuf épisodes.

## Méthode (fixée ici)
- **Constante de comparaison** : part évitée moyenne des épisodes dont le **pic est en 1990–2007**.
- **Évaluation** : épisodes dont le **pic est en 2008–2026**.
- **Principal** : épisodes où le buy & hold perd **au moins 10 %** sur l'épisode. C'est la définition d'épisode de la revue n°2, et elle évite les parts évitées extrêmes quand la perte est proche de zéro (vu sur simulé).
- **Secondaire** : tous les épisodes.
- **R² hors échantillon** = 1 − Σ(réalisée − prédite)² / Σ(réalisée − constante)², sur les épisodes d'évaluation ; erreurs absolues moyennes de la formule et de la constante.
- **IC à 95 %** du R² hors échantillon par bootstrap sur **grappes** d'épisodes d'évaluation (creux à moins de 90 jours, enchaînés ; 2 000 tirages ; graine 20261225 ; constante fixe). Unité d'inférence : l'épisode (FAI-26).

## Variantes et nombre d'essais
Une seule formule, figée, évaluée une fois : **1 essai** (compteur 126 → 127, reste 73). Tests : +1 (H65).

## Métriques
- **Principale** : le R² hors échantillon (perte d'au moins 10 %) et son IC.
- **Co-principale** : l'erreur absolue moyenne, formule contre constante.
- **Secondaires** : les mêmes mesures sur tous les épisodes ; nombre d'épisodes et de grappes.

## Puissance (simulation seulement ; `python -m experiences.e28_loi_protection puissance`)
Mondes simulés par les nuls d'E21 (paramètres d'entraînement, calendrier synthétique), 100 histoires, mêmes règles :

| Monde | Épisodes évalués (médiane) | R² hors échantillon médian | H65 démontrée |
|---|---|---|---|
| GARCH | 37 | 0,62 | 80 % des histoires |
| GJR | 36 | 0,46 | 44 % des histoires |

- **Règle 1,5** : dans un monde GARCH, la puissance est suffisante. Dans un monde GJR, plus proche du marché réel (asymétrie), le rapport MDE / effet plausible vaut environ 1,5, à la limite.
- E28 est conduit en **génératif** : un « non démontrée » voudra dire « puissance insuffisante pour trancher », pas que la loi est fausse.

## Critère de décision (fixé à l'avance)
- **H65 démontrée** si la borne basse de l'IC du R² hors échantillon est positive **et** que l'erreur absolue de la formule est plus basse que celle de la constante.
- **Contredite** si la borne haute est négative (la formule fait pire que la constante).
- **Non démontrée** sinon, avec l'intervalle.

## Prédiction
R² hors échantillon positif, entre 0,1 et 0,5, plus bas que dans les mondes simulés : les vrais épisodes ont des sauts d'un jour et des formes de baisse que la formule ignore. IC probablement à cheval sur zéro : **H65 non démontrée**, avec un R² positif. Si la formule fait pire que la constante, l'hypothèse d'un mécanisme simple (retard de l'estimateur) ne suffit pas à expliquer la protection.

**Conséquence écrite d'avance** :
- **démontrée** : la formule, telle quelle, entre dans le préenregistrement final, appliquée aux épisodes de 1885–1984 ;
- **non démontrée avec R² positif** : elle y entre comme estimation (R² et IC rapportés, sans verdict confirmatoire) ;
- **contredite** : elle n'y entre pas.

## Tests écrits avant le lancement (données simulées)
- **Formule** (`tests/test_protection.py`) :
  - limites (pas de choc, T ≫ τ, délai) et monotonie ;
  - version composée ;
  - la stratégie réelle du projet retrouve la formule composée à 0,05 près, mieux que la version linéaire (test du test).
- **Évaluation** (`tests/test_e28_loi_protection.py`) :
  - constante calculée avant 2008, évaluation après, filtre des 10 % ;
  - une formule informative est démontrée, une formule permutée (sans information) ne l'est pas (test du test) ;
  - verdicts et verrou.

## Risques et biais connus
- **Données déjà vues, résumés d'E21 connus** (voir « Données »).
- **Loi explicative** : σ1, T et la perte décrivent l'épisode entier. Ce n'est pas une prévision utilisable en direct.
- **Découpage avant/après 2008** : la constante vient d'épisodes de 1990–2007 (dont 2000–2002), l'évaluation de 2008–2026 (dont 2008, 2020, 2022).
- **Bruit de l'estimateur ignoré** par la formule (biais connu de 0,01 à 0,04 sur simulé).

## Résultat
*(rempli après l'expérience)*

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*

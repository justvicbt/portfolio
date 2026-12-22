# E28 (génératif) — La loi de protection figée prédit-elle la part évitée par épisode mieux qu'une constante ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 21/12/2026. Origine : dossier complet v2, DEC-01, tâche 7, étape 2. **Génératif** (FAI-34) : épisodes déjà vus. **Statut : validé par Victor le 21/12/2026, avant tout lancement sur les données de test** (protocole commité tel quel en `e10f28e`, seule cette ligne a changé).
- **Hypothèse testée** : **H65** ([registre](../hypotheses.md)) : *la formule de DEC-01, figée avant toute lecture des épisodes, prédit la part de perte évitée par le ciblage, épisode par épisode, mieux qu'une constante.* Décision de Victor (21/12/2026) : c'est une **loi explicative**. Ses entrées sont des descripteurs réalisés de l'épisode ; la part évitée n'est jamais utilisée pour régler la formule.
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
*Lancé le 21/12/2026 après validation (`python -m experiences.e28_loi_protection`, 1 s) ; sorties `resultats/experiences/e28_episodes.csv`, `e28_verdict.csv`.*

- **Principal (perte d'au moins 10 %)** : 30 épisodes évalués, constante calculée sur 33 ; **R² hors échantillon −0,15**, IC [−0,63 ; +0,25] ; erreur absolue de la formule **0,232**, contre **0,204** pour la constante.
- **H65 non démontrée**, et pas contredite : l'IC contient zéro.
- **Prédiction fausse** : j'attendais un R² positif (0,1 à 0,5) ; il est négatif.
- **Secondaire (tous les épisodes)** : 32 évalués ; R² −0,23, IC [−0,84 ; +0,24] ; erreurs absolues 0,235 contre 0,198.
- **Diagnostic (contrôle descriptif fait après coup, non préenregistré)** :
  - la formule **classe bien** les épisodes (corrélation de rang 0,72 entre parts prédite et réalisée) ;
  - mais elle **surestime le niveau** de la protection de **0,23** en moyenne (prédite 0,28, réalisée 0,05). C'est ce biais, pas le classement, qui rend le R² négatif ;
  - les plus grosses erreurs sont des baisses lentes où le ciblage a perdu *plus* que le buy & hold : Nikkei 2024–2025 (part −0,63), TSX 2014–2016 (−0,27), FTSE 2015 (−0,09).
  - Sur simulé, le biais n'était que de 0,01 à 0,04 : les vrais épisodes contiennent ce que les mondes GARCH et GJR ne contiennent pas, c'est-à-dire des remontées d'exposition avant de nouvelles pertes et des sauts.
- **Conséquence (écrite d'avance)** : la formule n'entre pas telle quelle dans le préenregistrement final. Une version recalibrée en niveau serait une **nouvelle variante**. Elle ne peut pas être réglée sur ces épisodes, désormais vus avec la formule : piste NP-43, à décider.
- **Essais** : 1 (compteur 126 → 127) ; tests : +1 (H65).

## Écarts au protocole
- Aucun sur le calcul. Le diagnostic (biais, corrélation de rang, plus grosses erreurs) est un contrôle fait après coup, signalé comme tel.
- **Erratum du 22/12/2026 (FAI-47) : où est la crise de 2008.** Les épisodes sont classés par la date de leur **pic**. Celui de la crise de 2008 tombe en 2007 sur 7 marchés sur 8 (mai à décembre 2007, creux au 28/02/2009). Ces 7 épisodes sont donc dans les 33 qui fixent la constante, pas dans les 30 évalués, qui ne contiennent la crise que pour le S&P/TSX (pic en mai 2008).
  - La phrase « l'évaluation de 2008–2026 (dont 2008, 2020, 2022) », dans « Risques et biais connus », est **fausse** pour 2008.
  - La part évitée moyenne de 0,05 ne contient pas la plus grande crise de la période : 0,31 sur les 7 épisodes de 2008, 0,10 sur les 37 réunis. Chiffres de la revue n°5, non recalculés ici ; le recalcul est déclaré dans [E46](E46_timing_vitesse.md).
  - Règle et verdict préenregistrés inchangés.
- **Date corrigée** : ce protocole et son résultat portaient la date du 22/12/2026 ; tout s'est passé le **21/12/2026**. Erreur de datation de ma part, corrigée le jour même ; aucun calcul n'est touché.

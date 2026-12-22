# E40 (génératif) — D'où vient le biais de la loi de protection ? Décomposition exposition / timing

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 21/12/2026. Origine : NP-43. Décision de Victor (21/12/2026) : chercher le mécanisme par une exploration **générative** sur les épisodes déjà vus (FAI-34). Une loi v2 qui en sortirait serait figée, puis testée **une seule fois, sur la réserve 1885–1984**. **Statut : validé par Victor le 21/12/2026, avant tout lancement sur les données de test** (protocole commité tel quel en `e5a5453`, seule cette ligne a changé).
- **Hypothèse** : aucune hypothèse confirmatoire ; c'est une décomposition descriptive.
- **Papier** : P2.

## Question
Dans E28, la loi figée surestime la protection de 0,23 en moyenne sur les épisodes de 2008–2026. Les mondes GARCH et GJR ne produisent pas ce biais, ni l'effet de Jensen à l'intérieur de l'épisode, qui le fait même changer de signe sur simulé ([`np43_mecanisme.md`](../../resultats/np43_mecanisme.md)). Le biais vient-il d'une erreur de la formule sur le **niveau** d'exposition, ou du **timing** de l'exposition à l'intérieur de l'épisode ?

## Décomposition (fixée ici)
Par épisode, avec la même fenêtre qu'E21 et E28 :
- **S_réelle** : part évitée observée.
- **S_exposition** = 1 − ((1 + perte)^w̄ − 1)/perte, où w̄ est l'exposition moyenne *réellement tenue* sur l'épisode. C'est la protection d'une exposition constante égale à w̄.
- **S_formule** : prédiction de la loi figée (E28).
- **Erreur de niveau** = S_formule − S_exposition : la formule se trompe sur l'exposition moyenne.
- **Erreur de timing** = S_exposition − S_réelle : exposition plus haute les jours de baisse que les jours de hausse, et coûts.
- Les deux erreurs s'ajoutent exactement en S_formule − S_réelle.
- **Indicateurs du mécanisme** :
  - corrélation, à l'intérieur de l'épisode, entre l'exposition du jour et le rendement du jour ;
  - part des hausses de l'épisode réalisées les jours où l'exposition est sous sa médiane.

## Données
- Les épisodes d'E28 (`resultats/experiences/e28_episodes.csv`) où le buy & hold perd au moins 10 %, et les positions d'E12.
- **Principal** : pics de 2008–2026, soit les 30 épisodes d'évaluation d'E28. **Secondaire** : tous les pics de 1990–2026.
- Données déjà vues ; réserves non chargées.

## Méthode
Moyenne de chaque composante et de chaque indicateur. IC à 95 % par bootstrap sur grappes d'épisodes (creux à moins de 90 jours, enchaînés ; 2 000 tirages ; graine 20261227).

## Variantes et nombre d'essais
Aucune nouvelle configuration n'est évaluée : la décomposition réécrit les parts évitées déjà mesurées dans E28. **0 essai, 0 test.** Ce protocole existe parce que le calcul lit des données de test.

## Prédiction
- **Erreur de timing grande** (au moins 0,15 en moyenne, IC hors de zéro) ; **erreur de niveau petite** (moins de 0,08 en valeur absolue).
- **Corrélation exposition-rendement négative** dans les épisodes : l'exposition est basse quand les rendements sont hauts.
- **Plus de la moitié des hausses** réalisées les jours d'exposition basse.

Autrement dit : le ciblage tient à peu près l'exposition moyenne que prédit la formule, mais il la tient au mauvais moment. Il réduit sa position après les chutes, pendant les rebonds de marché baissier.

## Ce qui en sortira (écrit d'avance)
- **Si le timing domine** : une loi v2 ajoutera un terme de timing, construit sur simulé à partir d'un mécanisme nommé (rebonds en forte volatilité), puis figée. Elle sera testée seulement sur la réserve.
- **Si l'erreur de niveau domine** : la formule d'exposition est à revoir (retard, σ1), sur simulé, avec le même gel.
- **Dans les deux cas**, aucune version ne sera évaluée à nouveau sur 1990–2026.

## Tests écrits avant le lancement (données simulées)
- Part d'exposition : limites (w = 1, w = 0) et formule.
- Décomposition exactement additive ; exposition moyenne entre 0 et 1.
- Verrou.

## Risques et biais connus
- **Exploration sur données vues** : tout mécanisme trouvé ici est une conjecture, jusqu'au test sur la réserve.
- **Épisodes groupés** (2008, 2020, 2022) : peu de grappes indépendantes.
- **Le timing inclut les coûts** (10 pb), faibles sur un épisode.

## Résultat
*Lancé le 21/12/2026 après validation (`python -m experiences.e40_decomposition`) ; sorties `resultats/experiences/e40_decomposition.csv`, `e40_resume.csv`.*

| | Principal : pics 2008–2026 (30 épisodes) | Secondaire : 1990–2026 (63 épisodes) |
|---|---|---|
| Erreur de timing | **0,145** [0,071 ; 0,231] | 0,093 [0,048 ; 0,149] |
| Erreur de niveau | **0,086** [0,049 ; 0,127] | 0,076 [0,044 ; 0,102] |
| Corrélation exposition-rendement du jour | −0,073 [−0,107 ; −0,038] | −0,052 [−0,075 ; −0,031] |
| Part des hausses réalisées en exposition basse | 0,61 [0,56 ; 0,65] | 0,60 [0,55 ; 0,63] |

- **Le timing pèse environ deux tiers du biais** (0,145 sur 0,231) : le ciblage réalise 61 % des hausses de l'épisode quand il est peu exposé. Il réduit sa position après les chutes, pendant les rebonds de marché baissier. La corrélation entre exposition et rendement du jour est négative.
- **L'erreur de niveau compte aussi** (environ un tiers) : la formule prévoit une exposition moyenne trop basse. Elle n'est pas nulle comme sur simulé.
- **Prédiction** : juste sur le fond (le timing domine, la corrélation est négative, plus de la moitié des hausses en exposition basse), **fausse de peu sur les seuils écrits** (timing 0,145 au lieu d'au moins 0,15, niveau 0,086 au lieu de moins de 0,08).
- **Suite (écrite d'avance)** : le timing domine, donc la loi v2 ajoutera un terme de timing, construit sur simulé à partir de ce mécanisme (rebonds en forte volatilité), puis figée et testée **seulement sur la réserve**. L'erreur de niveau sera examinée en même temps.
- **Essais** : 0 ; tests : 0.

## Écarts au protocole
- Aucun.
- **Erratum du 22/12/2026 (FAI-47)** : l'échantillon principal, « pics 2008–2026 », ne contient la crise de 2008 que pour le S&P/TSX ; sur les 7 autres marchés, le pic tombe en 2007. Elle n'est complète que dans l'échantillon secondaire (63 épisodes). Aucun chiffre ne change.
- **Lecture à corriger (FAI-50)** : le « 61 % des hausses en exposition basse » a été donné sans sa valeur de référence. Sans aucun effet de timing, des mondes simulés donnent déjà 52 % (GARCH) à 57 % (GJR). La conclusion s'appuie sur l'erreur de timing (0,145), pas sur ce chiffre. Comparaison complète déclarée dans [E46](E46_timing_vitesse.md).

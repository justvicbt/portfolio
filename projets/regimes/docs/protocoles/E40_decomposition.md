# E40 (génératif) — D'où vient le biais de la loi de protection ? Décomposition exposition / timing

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 21/12/2026. Origine : NP-43. Décision de Victor (21/12/2026) : chercher le mécanisme par une exploration **générative** sur les épisodes déjà vus (FAI-34). Une loi v2 qui en sortirait serait figée, puis testée **une seule fois, sur la réserve 1885–1984**. **Statut : en attente de la validation finale de Victor. Rien ne sera lancé sur les données de test avant.**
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
*(rempli après l'expérience)*

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*

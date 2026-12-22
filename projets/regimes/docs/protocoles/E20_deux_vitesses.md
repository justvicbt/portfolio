# E20 — Défense à deux vitesses : ciblage et tendance de 200 jours contre le ciblage seul

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 21/12/2026. Origine : dossier complet v2, NP-16, tâche 12. Données déjà vues, donc confirmatoire et non découverte. **Statut : validé par Victor le 21/12/2026, avant tout lancement sur les données de test** (protocole commité tel quel en `6a725e0`, seule cette ligne a changé).
- **Hypothèse testée** : **H55 v2** ([registre](../hypotheses.md)) : *w = min(ciblage, tendance), avec une exposition de tendance de 1 au-dessus de la moyenne exponentielle de 200 jours et de 0,3 en dessous, réduit la CDaR face au ciblage seul, et le gain se concentre sur les épisodes lents.*
- **Papier** : P2.

## Règle (paramètres du dossier, fixés d'avance)
- w_ciblage : ciblage standard d'E12 (EWM span 20, cible = médiane d'entraînement).
- w_tendance : 1 si le prix est au-dessus de sa moyenne exponentielle de 200 jours (span 200), 0,3 sinon.
- Position min(w_ciblage, w_tendance), appliquée à t + 2 ; 10 pb par unité de changement.

## Données
7 marchés (Nasdaq-100 retiré : FAI-33), du 2008-01-01 au 2026-12-16, calendrier commun (union des jours ; jour fermé : rendement nul). Réserves non chargées.

## Méthode
- **Principal** : écart moyen sur les 7 marchés de CDaR 95 % (deux vitesses − ciblage). IC à 95 % par bootstrap à blocs circulaires de 60 jours, mêmes jours pour tous les marchés (test conjoint, FAI-14) ; 2 000 tirages ; graine 20261229.
- **Secondaire** : l'IC « basique » (2 × estimation − quantiles). Sur l'entraînement, l'estimation sort de l'IC percentile (FAI-25).
- **Contrôle du mécanisme** : épisodes datés par Pagan-Sossounov (pic en 2008–2026), classés selon NP-15 (rapide : au plus 60 jours et choc d'au moins 2 ; lent : au moins 120 jours et choc inférieur à 1,5 ; mixte sinon). Gain par épisode = part évitée (deux vitesses) − part évitée (ciblage). **Règle fixée ici** : avec moins de 3 épisodes dans la classe lente ou la classe rapide, le mécanisme est déclaré « non testable ».
- **Coûts** :
  - rendement annuel moyen (deux vitesses − ciblage), avec la prédiction de NP-28 : un coût de 1,4 à 3,1 % par an sous marche aléatoire ;
  - rendement sur les 120 jours qui suivent chaque creux (rebond manqué).
- **Placebo d'E12 appliqué à la combinaison** (secondaire du dossier) : non repris ici, pour garder le budget.

## Variantes et nombre d'essais
1 variante × 7 marchés = **7 essais** (compteur 141 → 148, reste 52). Tests : +1 (H55 v2).

## Puissance (entraînement 1990–2007, `python -m experiences.e20_deux_vitesses puissance`)
- Écart moyen de CDaR **+18,5 pt** ; écart-type bootstrap 3,8 pt ; **MDE 10,6 pt**. Règle 1,5 : 10,6 / 18,5 = 0,57, donc **test confirmatoire**.
- L'estimation sort de l'IC percentile ([+3,1 ; +17,2]) ; IC basique [+19,7 ; +33,9]. La décision suit l'IC percentile, règle du projet ; le basique est rapporté.
- Mécanisme sur l'entraînement : 2 épisodes lents et 2 rapides seulement, donc non testable. La règle des 3 épisodes vient de là.
- Rendement annuel : **+0,55 % par an** sur l'entraînement, le contraire du coût prédit par NP-28. La baisse lente de 2000–2002, où la tendance sort tôt, y pèse. Rendement sur 120 jours après les creux : −5,1 %.

## Critère de décision (fixé à l'avance)
- **H55 v2 démontrée** si la borne basse de l'IC percentile est positive **et** si le gain moyen sur les épisodes lents dépasse celui des rapides. Si le mécanisme n'est pas testable : « démontrée sur la CDaR, mécanisme non testable ».
- **Contredite** si la borne haute est négative.
- **Non démontrée** sinon.

## Prédiction
- **CDaR** : gain de +5 à +15 pt, IC percentile au-dessus de zéro. En 2008 et dans la baisse lente du Hang Seng, la tendance sort plus tôt et reste dehors.
- **Mécanisme** : probablement non testable (peu d'épisodes lents ou rapides au sens de NP-15) ; s'il l'est, gain lent supérieur au rapide.
- **Coûts** : rendement annuel négatif sur le test (de 0 à −2 % par an), conformément à NP-28 ; rebond manqué sur 120 jours après les creux (−3 à −8 %).

**Conséquence écrite d'avance** : si H55 v2 est démontrée, la défense à deux vitesses devient la candidate de P2 pour le test final (déjà dans la puissance de NP-35 : MDE 21 pt sur la réserve). Sinon, le ciblage seul reste la référence.

## Tests écrits avant le lancement (données simulées)
- La position à deux vitesses ne dépasse jamais celle du ciblage et reste entre 0 et 1.
- **Anticipation** : positions vérifiées par l'outil E08 ; test du test (une position lue trois jours trop tôt est détectée).
- Classes, verdicts (dont « non testable »), verrou.

## Risques et biais connus
- **Données déjà vues** ; le filtre de tendance est connu pour avoir bien fonctionné en 2008 (attente de gain).
- **Paramètres du dossier** (200 jours, 0,3), non optimisés, mais choisis par la pratique courante.
- **IC de chemin peu fiable** (FAI-25) : l'estimation peut sortir de l'IC percentile.

## Résultat
*Lancé le 21/12/2026 après validation (`python -m experiences.e20_deux_vitesses`) ; sorties `resultats/experiences/e20_verdict.csv`, `e20_episodes.csv`.*

- **Principal** : écart moyen de CDaR (deux vitesses − ciblage) **+5,1 pt**, IC percentile **[−2,9 ; +9,6]**, donc **H55 v2 non démontrée**. L'IC basique (secondaire) [+0,5 ; +13,1] exclurait zéro : la mesure de chemin n'est toujours pas centrée (FAI-25). La décision suit l'IC percentile, règle préenregistrée.
- **Mécanisme non testable** : 29 épisodes mixtes, 1 rapide, aucun lent au sens de NP-15 (moins de 3 par classe).
- **Coûts** : rendement **−1,0 % par an** (deux vitesses − ciblage), dans la fourchette prédite (0 à −2 %) et conforme à NP-28 (coût sous marche aléatoire). Rendement sur 120 jours après les creux : **−4,3 %** (rebond manqué).
- **Prédiction** : juste pour le gain de CDaR (+5,1, dans la fourchette de +5 à +15), pour le mécanisme non testable et pour les coûts ; **fausse pour l'IC**, que j'attendais au-dessus de zéro. Écart-type du test 3,2 pt (MDE 8,9), proche de l'entraînement (3,8).
- **Conséquence (écrite d'avance)** : le ciblage seul reste la référence. H55 v2 n'entre dans le préenregistrement final que comme estimation, ce qui est cohérent avec D12.
- **Essais** : 7 (compteur 141 → 148, reste 52) ; tests : +1.

## Écarts au protocole
- Aucun.
- **Limite ajoutée le 22/12/2026 (FAI-49)** : la position à deux vitesses est toujours inférieure ou égale à celle du ciblage. Une partie des +5,1 points vient donc d'une simple baisse d'exposition, et l'exposition moyenne n'a pas été publiée. À ne pas citer comme un gain de timing avant [E44](E44_exposition_egale.md) (comparaison à exposition égale).
- **Classes d'épisodes (FAI-53)** : le contrôle du mécanisme utilisait les seuils de NP-15, que le registre disait pourtant remplacés par NP-26. L'entraînement montrait déjà des classes presque vides.
- **Crise de 2008 (FAI-47)** : parmi les épisodes par pic de 2008–2026, un seul correspond à cette crise (S&P/TSX). La CDaR, elle, porte sur toute la fenêtre et la contient.

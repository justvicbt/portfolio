# E14 — Test conjoint multi-marchés : le JM ajoute-t-il, en moyenne, quelque chose au ciblage ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 20/12/2026. Origine : revue critique n°1 (FAI-03, NP-05) et n°2 (FAI-14), feuille de route du dossier complet, tâche 1 (choix de Victor du 20/12/2026). **Statut : validé par Victor le 20/12/2026, avant tout lancement sur les données de test** (protocole commité tel quel en `915e540`, seule cette ligne a changé).
- **Hypothèse testée** : **H50** ([registre](../hypotheses.md)) : *l'écart de drawdown JM × ciblage − ciblage seul est positif en moyenne sur les 8 marchés.* Ferme la piste R34 (« 8 marchés sur 8 » en estimation ponctuelle, sans aucun IC significatif).
- **Papier** : P1.

## Question
E10 a compté les marchés un par un (« 2 sur 3 », « 8 sur 8 en estimation ponctuelle »). Or les marchés sont fortement liés : la dépendance hebdomadaire, mesurée sans le biais des heures de clôture (`resultats/experiences/dependance_marches.md`), donne une corrélation moyenne de 0,66 sur 2008–2026, soit **environ 1,4 marché indépendant sur 8**. Un seul test conjoint, qui garde cette dépendance, dit-il que le JM × ciblage réduit en moyenne le risque de drawdown par rapport au ciblage seul ?

## Hypothèse et prédiction
- **Prédiction : H50 réfutée** (IC de l'écart moyen contenant zéro), au sens d'une **absence de preuve**. Les écarts ponctuels de drawdown maximal d'E04, E09 et E10 (JM × vol − vol) valent en moyenne environ +6,5 points sur les 8 marchés, bien en dessous de l'effet minimal détectable (19 à 25 points, voir Puissance).
- **Conséquence écrite d'avance** : réfutée, R34 est fermée (le « 8 sur 8 » ne survit pas à un test conjoint) et le JM reste hors du Plan F ; non réfutée, le résultat serait une surprise, à examiner avant d'y croire, et le JM × vol redeviendrait candidat (avec un nouveau protocole sur données neuves).

## Données
- **8 marchés déjà vus** (confirmatoire) : Nasdaq-100 (fichier d'E00), S&P 500, DAX, Nikkei 225, FTSE 100, Hang Seng, TSX, SMI.
- **Fenêtre commune** : 2008-01-01 → **2024-09-27** (fin du fichier Nasdaq-100 d'E00), pour que les 8 marchés soient rééchantillonnés sur les mêmes dates. Les 7 autres marchés perdent donc leurs deux dernières années de test.
- **Calendrier** : union des jours de cotation ; un jour où un marché est fermé, son rendement vaut 0 et sa position ne change pas.
- **Réservés, non chargés** : CAC 40 et US 1926–1984.

## Méthode
- **Positions d'E09/E10 sans changement** : ciblage de volatilité et JM × ciblage (`e10_jm_vol.positions`), décision en t, position appliquée à t+2, 10 pb.
- **Garde-fou** : sur sa période publiée complète, chaque marché redonne à 1e-9 près le drawdown et le Sharpe d'E04 (Nasdaq-100) ou d'E10 (les 7 autres) pour les deux stratégies. Sinon, arrêt. La fenêtre commune est appliquée ensuite.
- **Statistique** : Δ̄ = moyenne sur les 8 marchés de [CDaR 95 % (JM × vol) − CDaR 95 % (vol)] (`outils/risque.py`). Un Δ̄ positif veut dire que le JM × vol perd moins.
- **IC à 95 % par bootstrap conjoint** : blocs de **60 jours** tirés sur le calendrier commun, les mêmes pour les 8 marchés et les 2 stratégies (2 000 tirages, graine 20261220). Des blocs d'au moins 5 jours gardent le décalage d'un jour entre l'Asie et les États-Unis (FAI-14).
- **Secondaires** : même IC avec un bootstrap stationnaire (blocs de 60 en moyenne) et des blocs fixes de 20, 120 et 250 jours ; écart de CDaR marché par marché ; corrélation moyenne des séries d'écarts (même jour, corrigée des retards, hebdomadaire) et n_eff correspondant.

## Variantes et nombre d'essais
Aucune nouvelle stratégie : un seul test conjoint sur des variantes déjà comptées (E04, E09, E10). **1 essai**, compté au journal.
**Budget** : compteur 123 → 124 ; reste 76 sur le budget de 200.

## Métriques
- **Principale (une seule)** : Δ̄ et son IC à 95 % (bootstrap conjoint, blocs fixes de 60 jours).
- **Secondaires** : listées dans la méthode.

## Puissance (calculée avant le lancement, sans données de test)
- **Sur l'entraînement 1990–2007** (`python -m experiences.e14_conjoint puissance`) : erreur type de Δ̄ = 6,8 points, soit un **MDE de 19 points** de CDaR (80 % de puissance).
- **Mise en garde** : sur l'entraînement, le JM est en échantillon (ajusté sur ces années), et l'écart moyen y vaut +48,7 points. **Ce n'est pas une estimation de l'effet attendu** : c'est le biais d'un modèle évalué sur ses propres données d'ajustement. L'erreur type peut en être faussée elle aussi.
- **Recoupement** à partir des IC déjà publiés d'E10 (drawdown maximal, JM × vol − vol) et d'une corrélation de 0,66 entre marchés : erreur type de la moyenne d'environ 9 points, **MDE d'environ 25 points**.
- **Décision** : le MDE (19 à 25 points) dépasse largement l'effet plausible (environ +6,5 points en estimation ponctuelle). On lance quand même, pour un essai, parce qu'il faut fermer R34 par un test unique et non par un décompte ; il est écrit d'avance que « réfutée » voudra dire « absence de preuve ».

## Critère de décision (fixé à l'avance)
- **H50 non réfutée si** l'IC à 95 % de Δ̄ est entièrement positif.
- **H50 réfutée si** l'IC contient zéro ou est entièrement négatif.

## Tests écrits avant le lancement (données simulées uniquement)
- Calendrier commun : jours fériés à 0, mêmes dates pour toutes les colonnes.
- Bootstrap conjoint : les mêmes indices de dates pour tous les marchés ; écart moyen identique au calcul marché par marché.
- **Test du test** : sur des marchés simulés où une stratégie perd nettement moins, l'IC exclut zéro ; avec deux stratégies identiques, l'écart est nul.
- Règle de décision ; verrou de validation.

## Risques et biais connus
- **Puissance faible** (voir ci-dessus).
- **Données déjà vues** : test confirmatoire.
- **Fenêtre raccourcie** à 2024-09-27 pour 7 marchés.
- **Jours fériés à rendement nul** : un marché fermé ne bouge pas ce jour-là ; le rattrapage du lendemain est réel.
- **Le bootstrap d'une mesure de chemin (CDaR)** reste indicatif, comme celui du drawdown.

## Résultat
*Lancé le 20/12/2026 après validation (43 s). Détail : [`e14_conjoint.md`](../../resultats/experiences/e14_conjoint.md).*

- Garde-fou passé sur les 8 marchés.
- **Δ̄ = +6,7 points, IC à 95 % [−3,3 ; +21,0] : H50 réfutée** (absence de preuve). La prédiction est confirmée, y compris l'ordre de grandeur (+6,5 points attendus).
- Secondaires : même verdict avec un bootstrap stationnaire et avec des blocs de 20, 120 et 250 jours ; Hang Seng +27,2 points, FTSE −1,5 ; corrélation hebdomadaire des écarts 0,47 (n_eff ≈ 1,9).
- 1 essai au journal, compteur 123 → 124, budget restant 76. R34 fermée.

## Écarts au protocole
- Aucun. Le calcul « sans le Hang Seng » de la fiche de résultat est descriptif, fait après coup.

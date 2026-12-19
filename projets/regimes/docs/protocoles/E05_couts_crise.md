# E05 — Coûts de crise : le ciblage de volatilité garde-t-il son gain ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 18/12/2026 (brouillon de la session 2, recentré sur le Plan F). Choix de Victor du 18/12/2026 : critère « moitié du gain gardée » ; 5 marchés, conclusion à 4 sur 5 ; barème de coûts fixé d'avance ; ciblage de volatilité et JM D+1 sous 2 régimes de coûts (20 essais). Rédigé pendant son absence à partir de ces choix. **Statut : validé par Victor le 19/12/2026, avant tout lancement sur les données de test** (protocole commité tel quel en `c7b6503`, seule cette ligne a changé).
- **Hypothèse testée** : **H10** ([registre](../hypotheses.md)) : *avec des coûts de crise réalistes (×2 à ×4), l'avantage sur le drawdown survit.*
- **Piste** : P13 ([pistes](../pistes.md)) ; décision D1 = Plan F + D

## Question
Le ciblage de volatilité (`min(1, σ*/σ̂)`) est la référence du Plan F. Il réduit sa position quand la volatilité monte, donc il trade surtout en crise, au moment où les spreads sont les plus larges. Garde-t-il au moins la moitié de sa réduction de drawdown contre le buy & hold quand les coûts doublent ou quadruplent en crise ?

## Hypothèse et prédiction
- **Prédiction : H10 non réfutée sur 5 marchés sur 5, pour le ciblage de volatilité comme pour le JM.** Le ciblage de volatilité tourne son portefeuille 3,0 à 4,6 fois par an (E04, E09), soit environ 45 pb de coûts par an à 10 pb. Sa réduction de drawdown va de 11 à 28 points. Même si tout le turnover d'une crise est facturé ×4, la perte devrait se compter en points, pas en dizaines de points. Ratio attendu : au-dessus de 0,8 partout.
- C'est donc surtout un **test de robustesse** avant un éventuel forward test. Sa valeur est de chiffrer la perte, et la réfutation est peu probable. Si elle arrivait, ce serait une surprise à examiner avant d'y croire.

## Données
- **Marchés** : Nasdaq-100 (fichier d'E00) ; S&P 500, DAX, Nikkei 225, FTSE 100 (Yahoo, `data/marches/`, contrôlés dans `qualite_marches.md`). **Le CAC 40 reste réservé au test final** et n'est pas chargé.
- **Découpage** : entraînement 1990–2007, test du 2008-01-01 au 2024-09-27 (Nasdaq-100, comme E04) ou au 2026-12-16 (les 4 autres, comme E09).
- **Déjà vu** : ces périodes de test ont toutes servi dans E04 et E09. E05 n'ajuste rien sur elles : tous les paramètres sont fixés ci-dessous, avant le lancement.
- **Interdit** : changer le barème, les centiles ou le critère après avoir vu un résultat.

## Méthode
- **Positions** : celles d'E09, sans modification (`e09_replication.poids`). Ciblage de volatilité avec la cible égale à la médiane d'entraînement de la vol EWM (span 20), et JM D+1 (pénalité 50, ajusté sur l'entraînement, `predict_online`). Décision à la clôture de t, exécution sur le rendement de t+2 (`appliquer`).
- **Garde-fou** : à 10 pb constants, la chaîne doit redonner le drawdown et le Sharpe publiés par E04 (Nasdaq-100) et E09 (4 marchés) à 1e-9 près. Sinon, arrêt.
- **Coût conditionnel** (barème fixé d'avance) : un changement de position exécuté le jour s coûte 10 pb × |Δposition| × m(s), avec :
  - m(s) = **1** si la volatilité réalisée sur 20 jours, mesurée jusqu'à la veille de s, est sous son **75e centile d'entraînement** ;
  - m(s) = **2** entre le 75e et le 95e centile ;
  - m(s) = **4** au-delà du 95e.
  - Les centiles sont calculés sur 1990–2007, marché par marché.
  - La volatilité est mesurée jusqu'à s − 1, la dernière clôture connue avant l'exécution. Ce n'est pas un signal, mais le calcul reste causal et a son test de troncature.
- **Coût ×3 permanent** : 30 pb sur tous les changements. C'est le stress du plan v2, déjà rapporté dans E04 et E09 et recalculé ici pour le ratio.
- **Buy & hold** : même barème, appliqué à son unique coût d'entrée.
- **Pas de calibration sur des spreads observés.** Les spreads historiques intraday des ETF ne sont pas disponibles gratuitement (choix de Victor). Le barème 1/2/4 est donc une hypothèse, ce que les limites devront dire.

## Variantes et nombre d'essais
Par marché : {ciblage de volatilité, JM D+1} × {coût conditionnel, ×3 permanent} = **4 variantes**. Sur 5 marchés : **20 essais**, et le compteur passe de 70 à **90**. Le coût de 10 pb constant est déjà compté (E04, E09). Le buy & hold sert de référence et n'est pas compté, comme dans E04.

## Métriques
- **Principale (une seule)** : pour le **ciblage de volatilité** sous **coût conditionnel**, le **ratio de réduction de drawdown**
  `ratio = (DD_vol − DD_bh)_conditionnel / (DD_vol − DD_bh)_10 pb`.
  Les drawdowns sont négatifs, donc une réduction est positive. Un ratio de 1 veut dire aucune perte, 0,5 la moitié du gain perdue.
- **Secondaires** :
  - le même ratio pour le JM D+1, et les deux ratios sous ×3 permanent ;
  - l'écart de drawdown contre le buy & hold, avec IC à 95 % (bootstrap par blocs de 250 jours, indicatif) ;
  - l'écart de Sharpe contre le buy & hold, avec IC (blocs de 20, 60 et 120 jours) ;
  - le coût total payé par an, et la part de ce coût payée avec m = 4.

## Critère de décision (fixé à l'avance)
Par marché, pour le ciblage de volatilité sous coût conditionnel :
- le marché **soutient** H10 si le ratio est ≥ 0,5 ;
- il la **contredit** si le ratio est < 0,5, ou si la réduction à 10 pb est ≤ 0 (pas de gain à garder).

Sur les 5 marchés :
- **H10 non réfutée si** au moins 4 marchés sur 5 la soutiennent ;
- **H10 réfutée si** au moins 4 marchés sur 5 la contredisent ;
- **Non concluant** sinon.

Le JM et le ×3 permanent sont rapportés avec la même règle, à titre secondaire : ils ne changent pas le verdict.

## Tests à écrire avant le lancement (données simulées uniquement)
- **Troncature du multiplicateur** avec l'outil d'E08 (toutes les dates du test simulé, 4 perturbations). Son test du test : un multiplicateur fautif, avec des centiles calculés sur toute la série, doit être signalé.
- **Proportions du barème** sur l'entraînement : environ 75 % des jours à m = 1, 20 % à m = 2 et 5 % à m = 4.
- **Coût par jour** : `rendements` avec un vecteur de coûts donne exactement pos × ret − |Δpos| × coût du jour, calculé à la main.
- **Règle de décision** : cas limites (ratio exactement 0,5 ; réduction à 10 pb nulle ou négative ; 3 marchés sur 5).

## Risques et biais connus
- **Barème arbitraire.** Le 1/2/4 et les centiles 75/95 ne sont pas calibrés sur des spreads réels. Un vrai krach de liquidité (octobre 1987, mai 2010) peut coûter plus. On rapporte aussi le ×3 permanent comme borne simple.
- **Données déjà vues.** Le test ne cherche aucun avantage nouveau : il ne fait que changer le coût de positions déjà fixées. Le risque de sur-ajustement est faible, mais l'expérience n'est pas indépendante d'E04 et d'E09.
- **Indices, pas ETF.** Le coût réel dépend de l'instrument (ETF, futures) et de la taille de l'ordre, sans impact de marché ici.
- **Faible puissance sur le drawdown** (E09) : les IC seront larges. Le critère porte donc sur un ratio en estimation ponctuelle, ce qui est une limite assumée.

## Résultat
*Lancé le 19/12/2026 après validation. Détail : [`e05_couts_crise.md`](../../resultats/experiences/e05_couts_crise.md).*

- Garde-fou passé sur les 5 marchés (10 pb redonne E04 et E09 à 1e-9).
- **Métrique principale** (ciblage de volatilité, coût conditionnel) : ratios 0,98 (Nasdaq-100), 0,97 (S&P 500), 0,97 (DAX), 0,92 (Nikkei 225), 0,91 (FTSE 100). **H10 non réfutée sur 5 marchés sur 5.** La prédiction (5/5, ratios au-dessus de 0,8) est confirmée.
- Secondaires : ciblage de vol sous ×3 permanent 0,93 / 0,96 / 0,94 / 0,75 / 0,54 ; JM D+1 sous coût conditionnel 0,97 à 1,00 ; JM D+1 sous ×3 0,67 à 0,97. Tous non réfutés.
- Sur le FTSE sous ×3, l'écart de Sharpe du ciblage de vol contre le buy & hold est significativement négatif (−0,21, IC [−0,36 ; −0,04]).
- La prémisse « il trade surtout en crise » n'est vraie qu'en partie : le turnover est surreprésenté à m = 2, pas à m = 4 (contrôle descriptif après coup).
- 20 essais au journal, compteur 70 → 90.

## Écarts au protocole
- Aucun dans la méthode, le barème, les marchés ou le critère.
- Ajout après le lancement d'un **contrôle descriptif** (part des jours et du turnover par niveau de m, dates des drawdowns), pour comprendre des ratios si proches de 1. Aucune variante nouvelle, aucun essai compté, aucun effet sur le verdict.

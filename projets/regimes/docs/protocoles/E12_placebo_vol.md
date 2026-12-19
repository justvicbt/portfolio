# E12 — Placebo du ciblage de volatilité : son timing compte-t-il ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 19/12/2026. Origine : revue critique du 19/12/2026 (FAI-04, NP-07). Choix de Victor du 19/12/2026 : 8 marchés ; CDaR à 95 % ; conclusion à 6 marchés sur 8 ; exposition constante en secondaire (16 essais). **Statut : validé par Victor le 19/12/2026, avant tout lancement sur les données de test** (protocole commité tel quel en `c8d598b`, seule cette ligne a changé).
- **Hypothèse testée** : **H48** ([registre](../hypotheses.md)) : *le timing du ciblage de volatilité réduit le risque de drawdown au-delà de ce que donnent les mêmes poids placés au hasard.*
- **Piste** : NP-07 ([pistes](../pistes.md)).

## Question
Le détecteur de régime a été jugé par un placebo (E03). Le ciblage de volatilité, devenu la référence de production (Plan F, forward E11), ne l'a jamais été. Réduit-il le drawdown **parce qu'il réduit l'exposition au bon moment**, ou seulement parce qu’il est moins investi en moyenne (82 à 91 % selon le marché) ?

## Hypothèse et prédiction
- **Ce que montre déjà l'entraînement (1990–2007, autorisé)** : le vrai ciblage ne bat ses placebos au seuil de 95 % que sur **2 marchés sur 8** (Nasdaq-100 : 100 % des placebos battus ; TSX : 96 %). Ailleurs : DAX 87 %, SMI 59 %, S&P 500 32 %, FTSE 26 %, Hang Seng 16 %, Nikkei 10 %. Sur 1990–2007, les grandes baisses (2000–2003, Japon) ont été lentes, sans pic de volatilité assez fort pour réduire la position à temps.
- **Prédiction : non concluant** (3 à 5 marchés sur 8 soutiennent H48). Le test (2008–2026) contient deux krachs rapides avec un pic de volatilité (2008, 2020), où le ciblage aide, mais aussi des baisses lentes (2022, Hang Seng 2018–2024), où il n'aide pas. Une réfutation est possible.
- **Conséquence écrite d'avance** :
  - **non réfutée** : le Plan F garde le ciblage de volatilité comme référence, avec une preuve de plus ;
  - **réfutée** : le README et la décision D1 sont revus **avant tout micro-capital**. La réduction de drawdown du ciblage viendrait alors surtout de son exposition moyenne plus basse, et une exposition fixe plus simple pourrait faire aussi bien (voir l'écart secondaire) ;
  - **non concluant** : on le dit tel quel, et la question passe à un test plus puissant (histoire longue, E15, ou test conjoint).

## Données
- **8 marchés, tous déjà vus** (test **confirmatoire**, pas une découverte) : Nasdaq-100 (test 2008-01-01 → 2024-09-27), S&P 500, DAX, Nikkei 225, FTSE 100, Hang Seng, TSX, SMI (test 2008-01-01 → 2026-12-16). Les positions du ciblage de volatilité y ont déjà été calculées (E04, E09, E10) ; le placebo et l'exposition constante sont nouveaux.
- **Entraînement 1990–2007** : seulement pour la cible σ\* et pour la puissance ci-dessous.
- **Réservés, non chargés** : CAC 40 et US 1926–1984.
- **Interdit** : changer le seuil de 95 %, la taille des blocs, la métrique ou la règle après avoir vu un résultat.

## Méthode
- **Ciblage de volatilité, sans changement** : `w = min(1, σ*/σ̂)`, σ̂ = vol EWM (span 20), σ\* = médiane d'entraînement du marché, décision en t, position appliquée au rendement de t+2 (`appliquer`), 10 pb × |Δposition|.
- **Garde-fou** : sur chaque marché, le ciblage doit redonner à 1e-9 près le drawdown et le Sharpe publiés par E04, E09 ou E10. Sinon, arrêt.
- **Placebos (1 000 par marché, graine 20261219)** : la série des positions de test est coupée en blocs consécutifs de **60 jours**, et les blocs sont remis dans un ordre aléatoire. Les placebos ont exactement les mêmes positions, donc la même exposition moyenne et la même distribution. Seul le timing entre les blocs est détruit. Coûts de 10 pb recalculés sur chaque placebo.
- **Biais connu, en faveur du vrai ciblage** : les coutures entre blocs ajoutent un peu de turnover aux placebos. Le rang est donc aussi rapporté **sans coûts**.
- **Exposition constante** : position fixe égale à l'exposition moyenne du ciblage sur la période de test (référence, pas une stratégie investissable d'avance).

## Variantes et nombre d'essais
Par marché : **le placebo** (une famille de 1 000 tirages, comptée comme une variante, comme dans E03) et **l'exposition constante**. 2 × 8 = **16 essais**, le compteur passe de 99 à **115**. Le ciblage de volatilité lui-même est déjà compté (E04, E09, E10).

## Métriques
- **Principale (une seule)** : par marché, la **part des placebos battus** sur la **CDaR à 95 %** (moyenne des 5 % pires jours de drawdown, `outils/risque.py`), à 10 pb. Un placebo est battu si sa CDaR est strictement pire que celle du vrai ciblage.
- **Secondaires** :
  - la même part sans coûts, et sur le drawdown maximal ;
  - l'écart apparié de CDaR ciblage − exposition constante, avec IC à 95 % (blocs de 250 jours, indicatif), et l'écart de Sharpe (blocs de 20 jours) ;
  - Ulcer et durée sous l'eau du ciblage et de l'exposition constante ;
  - la corrélation moyenne des rendements entre marchés (les 8 marchés ne sont pas 8 preuves indépendantes).

## Puissance (calculée avant le lancement, sur l'entraînement 1990–2007 seulement)
`python -m experiences.e12_placebo_vol puissance` :

| Marché | MDE de l'écart de CDaR ciblage − constante | Écart type de la CDaR des placebos | Placebos battus (entraînement) |
|---|---|---|---|
| Nasdaq-100 | 21,2 pt | 4,5 pt | 100 % |
| S&P 500 | 8,1 pt | 3,4 pt | 32 % |
| DAX | 18,5 pt | 3,9 pt | 87 % |
| Nikkei 225 | 8,8 pt | 3,6 pt | 10 % |
| FTSE 100 | 11,5 pt | 3,5 pt | 26 % |
| Hang Seng | 13,3 pt | 3,9 pt | 16 % |
| TSX | 13,5 pt | 3,7 pt | 96 % |
| SMI | 14,7 pt | 4,9 pt | 59 % |

- **Test principal** : pour battre 95 % des placebos, la CDaR du vrai ciblage doit être meilleure que leur médiane d'environ 1,6 écart type, soit **6 à 8 points**. C'est un effet modeste : le test principal a de la puissance.
- **Écart secondaire contre l'exposition constante** : MDE de 8 à 21 points, donc peu de puissance. Un « non significatif » y voudra dire « absence de preuve ».

## Critère de décision (fixé à l'avance)
Par marché : le marché **soutient H48** si au moins **95 %** des placebos ont une CDaR strictement pire que celle du vrai ciblage (10 pb).

Sur les 8 marchés :
- **H48 non réfutée si** au moins **6 marchés sur 8** la soutiennent ;
- **H48 réfutée si** au moins **6 marchés sur 8** ne la soutiennent pas ;
- **Non concluant** sinon.

## Tests écrits avant le lancement (données simulées uniquement)
- Les placebos gardent exactement les mêmes positions, dans un autre ordre, et l'ordre est conservé à l'intérieur des blocs.
- **Test du test** : sur un marché simulé où la volatilité annonce les pertes, le vrai ciblage bat au moins 95 % de ses placebos. Avec des poids aléatoires, le résultat reste entre 5 et 95 %.
- Position et rendements nets identiques à E04 et E03 ; règle de décision (cas limites, égalité) ; verrou de validation.
- Pas de nouveau signal : la position du ciblage est celle de la chaîne auditée (E08, audit sur 604 dates).

## Risques et biais connus
- **Données déjà vues** : test confirmatoire. Les positions du ciblage et ses drawdowns sont connus depuis E04, E09 et E10 ; le rang face aux placebos ne l'est pas.
- **Marchés corrélés** : 2008 et 2020 frappent partout en même temps, donc les 8 marchés valent bien moins que 8 tests indépendants. La corrélation est rapportée.
- **Blocs de 60 jours** : des blocs plus longs conservent plus le timing interne (le placebo devient plus dur à battre), des blocs plus courts moins. La taille est fixée d'avance, pas réglée.
- **L'exposition constante utilise la moyenne de la période de test** : c'est une référence de comparaison, pas une stratégie qu'on aurait pu suivre.
- **Le compteur passe à 115 essais.**

## Résultat
*Lancé le 19/12/2026 après validation (8 s). Détail : [`e12_placebo_vol.md`](../../resultats/experiences/e12_placebo_vol.md).*

- Garde-fou passé sur les 8 marchés.
- **Placebos battus (CDaR 95 %, 10 pb)** : S&P 500 100 %, Nasdaq-100 99,5 %, TSX 98,6 %, FTSE 94,9 %, SMI 94,2 %, DAX 87,2 %, Nikkei 76,4 %, Hang Seng 5,4 %. **H48 non concluant (3 sur 8)**. La prédiction (non concluant, 3 à 5) est confirmée.
- Secondaires : sans coûts, 5 sur 8 (le verdict ne change pas) ; sur le drawdown maximal, 6 sur 8 au-dessus de 95 % ; contre l'exposition constante, écarts de CDaR positifs sur 7 marchés mais aucun IC n'exclut zéro ; corrélation moyenne des rendements 0,46.
- 16 essais au journal, compteur 99 → 115. Conséquence écrite d'avance pour « non concluant » : le dire tel quel et passer la question à un test plus puissant (E15, E14).

## Écarts au protocole
- Aucun dans la méthode, les paramètres ou le critère.

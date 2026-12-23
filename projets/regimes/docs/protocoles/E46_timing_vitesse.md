# E46 (génératif) — Le coût du timing du ciblage suit-il la vitesse de la baisse ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 22/12/2026. Origine : revue critique n°5 (21/12/2026), NP-57 et NP-53. **Génératif** (FAI-34) : données déjà vues et relation déjà regardée. E46 ne peut pas « démontrer » H84 ; il décide si elle mérite le test final. **Statut : validé par Victor le 22/12/2026 (protocole commité tel quel en `78d9953`, poussé avant le lancement).**
- **Hypothèse** : **H84** ([registre](../hypotheses.md)) : *dans les marchés baissiers datés (perte d'au moins 10 %), l'effet du timing du ciblage croît avec la vitesse de la baisse, au-delà de ce que produisent des nuls GARCH et GJR.*
- **Maillon du fil rouge** : 4 (où le timing aide-t-il, où coûte-t-il ?). **Papier** : P2.

## Question
Le coût du timing dépend-il de la vitesse de la baisse, au-delà de ce que produit le seul regroupement de la volatilité ?

## Ce qui a déjà été vu (à déclarer)
- La revue n°5 a relu `e40_decomposition.csv` et publié : Spearman **0,51** entre vitesse et effet du timing (IC par grappes [0,25 ; 0,68], 63 épisodes, 8 marchés), effet moyen de −16, −9 et −2 points dans les tiers lent, moyen et rapide.
- Elle a **essayé quatre descripteurs** (vitesse 0,51 ; durée −0,19 ; choc 0,15 ; perte −0,27) et présenté le meilleur.
- Ses nuls avaient des paramètres génériques : 95e centile de 0,25 (GARCH) et 0,41 (GJR), sur 7 marchés, alors que l'observé en réunit 8.

## Trois corrections par rapport au brouillon de la revue
1. **Le choix parmi quatre compte.** Le seuil porte sur le **maximum** des quatre corrélations sous chaque nul (Westfall et Young 1993), pas sur la vitesse seule.
2. **Mêmes marchés des deux côtés.** Le Nasdaq-100, doublon du S&P 500, est retiré de l'observé et des nuls (FAI-33). Les 8 marchés sont en secondaire, avec leurs propres nuls.
3. **Nuls ajustés**, ceux d'E21, au lieu de paramètres génériques.

## Données
- **7 marchés** (S&P 500, DAX, Nikkei 225, FTSE 100, Hang Seng, S&P/TSX, SMI), 1990-01-01 au 2026-12-16, positions du ciblage d'E12 (t + 2, 10 pb).
- **Épisodes** : marchés baissiers de Pagan et Sossounov (`outils/datation.py`), perte du buy & hold d'au moins 10 %. Un épisode appartient à la période de son **creux** (FAI-47).
- **Réserves** (CAC 40, US 1926–1984, US 1885–1925) : non chargées.

## Mesures par épisode (fixées ici)
- **Effet du timing** = S_réelle − S_exposition, soit l'opposé de l'erreur de timing d'E40. Négatif : le ciblage protège moins qu'une exposition constante de même moyenne.
- **Vitesse** = |perte du buy & hold| / (séances / 21), en perte par mois.
- **Autres descripteurs** : durée (séances), choc (E21), perte (valeur absolue).

## Méthode
- **Statistique principale, unique** : Spearman(vitesse, effet du timing) sur tous les épisodes des 7 marchés.
- **Nuls** : GARCH(1,1) et GJR-GARCH(1,1) d'E21, ajustés sur l'entraînement 1990–2007, innovations communes à tous les marchés, même datation, même stratégie, même filtre de 10 %. **5 000 histoires par nul**, en 10 lots de 500 (graines 20261230 et suivantes).
  - **Pourquoi 5 000** (revue n°5) : le hasard du tirage déplace la corrélation requise de 0,007 à 0,009 avec 1 000 histoires, de 0,004 avec 5 000 (mesuré sur simulé), alors que la marge attendue est de 0,01 à 0,02.
  - **Au même rang, pas à la même date** : un choc commun tombe au même rang de séance dans chaque marché, et les calendriers se décalent peu à peu (9 066 à 9 353 séances). Contrôle sous le nul GJR (3 000 histoires, vrais calendriers, aucun rendement d'après 2007) : corrélation requise de 0,49 au même rang et de 0,48 au même jour (±0,005). Le simulateur d'E21 reste donc inchangé.
- **p ajusté** : chaque corrélation est standardisée par la moyenne et l'écart-type de son nul ; p = part des histoires dont le plus grand |z| des quatre descripteurs atteint celui de la vitesse observée.
- **p brut** : part des histoires où la corrélation avec la vitesse atteint l'observé.
- **IC à 95 %** par bootstrap sur grappes d'épisodes (creux à moins de 90 jours, enchaînés ; 2 000 tirages).
- **Garde-fou** : les 63 épisodes recalculés doivent redonner l'erreur de timing publiée par E40 (tolérance 1e-9). Sinon : arrêt et avenant écrit.

## Variantes et nombre d'essais
Aucune position nouvelle : **0 essai** (compteur inchangé, 148, reste 52). Tests : **+1** (H84), 25 → 26.

## Secondaires déclarés
- Les trois autres descripteurs, avec leurs p.
- Les 8 marchés, avec leurs propres nuls.
- Sans chaque marché ; sans la crise de 2008 ; sans l'épisode au timing le plus coûteux ; creux jusqu'à fin 2007 et depuis 2008.
- **Nul du « 61 % » d'E40 (FAI-50)** : parts des hausses et des baisses réalisées en exposition basse, observées et sous les nuls ; effet moyen du timing, observé et sous les nuls.
- **Recalcul déclaré sur la crise de 2008 (NP-53)**, à partir de `e28_episodes.csv` : part évitée moyenne et erreur de la loi v1 pour « pic ≤ 2007 », « creux ≤ 2007 », « crise de 2008 », « pic ≥ 2008 » et « creux ≥ 2008 ». Il ne change **ni δ (0,1121), ni aucun verdict** ; la valeur sans 2008 sert de sensibilité.

## Puissance (simulation seulement, `python -m experiences.e46_timing_vitesse puissance`)
Paramètres d'entraînement, calendrier synthétique, 300 histoires par nul, 7 marchés :

| Nul | Épisodes | Corrélation moyenne | Écart-type | 95e centile (vitesse seule) | **Corrélation requise** (choix parmi quatre compté) |
|---|---|---|---|---|---|
| GARCH | 65 | 0,04 | 0,12 | 0,24 | **0,34** |
| GJR | 64 | 0,18 | 0,13 | 0,39 | **0,49** |

- Le 0,51 de la revue est **à peine au-dessus** du seuil GJR. Compter le choix parmi quatre relève ce seuil de 0,10.
- **Règle v2** : avec un écart au nul divisé par deux (0,18 + 0,33 / 2 = 0,35) et une dispersion d'épisodes multipliée par 1,5 (0,11 × 1,5), la puissance est d'environ 20 %. E46 est donc une **estimation**, pas un test confirmatoire.
- Effet minimal détectable sur la réserve (NP-35) : 0,45 à 0,61.

## Critère de décision (fixé à l'avance)
Dans cet ordre :
1. **H84 abandonnée** si la corrélation reste sous le 95e centile du nul GJR (p brut ≥ 0,05).
2. **H84 à porter au test final**, en tête et en estimation (D15), si le p ajusté est inférieur à 0,05 **sous les deux nuls**.
3. **H84 en réserve** sinon : la relation dépasse le nul GJR prise seule, mais pas une fois le choix parmi quatre compté. Elle n'entre pas en tête du test final.

## Prédiction
- **Corrélation** entre 0,42 et 0,55 sur 7 marchés.
- **Probabilités, première version** : à porter 45 % ; en réserve 40 % ; abandonnée 15 %. (La revue donnait 65 % de chances de dépasser les deux nuls, sans compter le choix parmi quatre.)
- **Probabilités révisées avant le lancement** (22/12/2026) : **à porter 50 % ; en réserve 45 % ; abandonnée 5 %**. La revue a relevé une incohérence : 15 % d'abandon suppose une corrélation sous 0,39, alors que ma fourchette commence à 0,42.
- **Prédiction de la revue n°5** (transmise par Victor le 22/12/2026) : corrélation de 0,50 (80 % de chances entre 0,45 et 0,55) ; p ajusté sous GJR entre 0,01 et 0,12 ; à porter 60 %, en réserve 37 %, abandonnée 3 % ; effet moyen du timing de −0,09 ; environ 25 % de chances que la réserve confirme ensuite H84. **Non indépendante** : son auteur a déjà vu 0,51 sur 8 marchés ; la valeur sur 7 marchés n'a pas été calculée.
- **61 % d'E40** : au-dessus des nuls (52 et 57 % sur simulé), mais de moins de 10 points.
- **Effet moyen du timing** : négatif, et plus bas que sous les nuls (+0,03 et 0,00 sur simulé).
- **Prédiction de Victor** (demandée par la revue, FAI-37) : *à écrire par Victor avant le lancement, s'il le souhaite.*

## Tests écrits avant le lancement (données simulées, `tests/test_e46_timing_vitesse.py`)
- **Test du test** : un monde construit pour que le timing coûte plus dans les baisses lentes (chocs suivis de rebonds) donne une corrélation supérieure à 0,5 ; des baisses lentes sans rebond ne coûtent presque rien.
- **Seuil** : en choisissant après coup le meilleur des quatre descripteurs sous le nul, le p ajusté se trompe 5 % du temps ; le p non ajusté, plus de 12 %.
- Mesures cohérentes entre elles ; corrélation requise ; décisions, dont un effet du mauvais signe ; reclassement de 2008 ; verrou.
- Le simulateur d'E21 a été extrait dans une fonction (`e21.mondes`) sans changer son résultat ; les nuls tournent par lots parallèles, chacun avec sa graine (test dédié).

## Risques et biais connus
- **Données et relation déjà vues** : l'effet est probablement surestimé (malédiction du vainqueur). Seule la réserve pourra trancher.
- **Vitesse connue après coup** : c'est une explication, pas une règle de trading.
- **Lien mécanique possible** : la perte entre dans la vitesse et dans la part évitée. Les nuls passent par le même calcul, donc ce lien est compris dans le seuil.
- **Portée d'un succès** : il dirait surtout que la relation résiste à un seuil plus sévère ; il ne la confirmerait pas.
- **Nuls sans crises extrêmes** : innovations tirées dans 1990–2007 (limite d'E21).
- **Épisodes groupés** (2000–2002, 2008, 2020, 2022) : une vingtaine de grappes.

## Résultat
*Lancé le 22/12/2026 après validation (`python -m experiences.e46_timing_vitesse`, 8 min) ; sorties `resultats/experiences/e46_verdict.csv`, `e46_nuls.csv`, `e46_robustesse.csv`, `e46_episodes.csv`, `e46_reclassement_2008.csv`. Garde-fou passé : l'erreur de timing d'E40 est retrouvée.*

**H84 est à porter au test final.** Sur 56 épisodes (21 grappes, 7 marchés), Spearman(vitesse, effet du timing) = **0,53**, IC par grappes [0,30 ; 0,72].

| Nul (5 000 histoires) | Corrélation moyenne | 95e centile | p brut | **p ajusté** (choix parmi quatre) |
|---|---|---|---|---|
| GARCH | 0,04 | 0,26 | 0,0002 | **0,001** |
| GJR | 0,18 | 0,38 | 0,002 | **0,022** |

- **Ce que cela veut dire** : le timing du ciblage coûte surtout dans les baisses lentes, plus que ne le produisent le regroupement de la volatilité et l'effet de levier seuls.
- **Ce que cela ne veut pas dire** : la relation n'est **pas démontrée**. Les épisodes et la relation étaient déjà vus. Et le timing n'aide pas pour autant dans les baisses rapides : son effet n'est positif que dans 10 épisodes sur 56.

**Secondaires**
- **Autres descripteurs** : choc (0,20) et perte (0,32) ne se distinguent pas des nuls. Durée : −0,20, alors que les nuls donnent +0,20 et +0,10 (p ajusté 0,003 et 0,059) ; c'est cohérent avec la vitesse, qui contient la durée.
- **8 marchés** : 0,51, p ajusté 0,001 et 0,024.
- **Robustesse** : entre 0,47 (sans le TSX) et 0,62 (sans le FTSE) en retirant un marché ; 0,49 sans la crise de 2008 ; 0,51 sans l'épisode le plus coûteux ; **0,39 pour les creux jusqu'à fin 2007 (22 épisodes) et 0,65 depuis 2008 (34)**. La relation vient donc davantage de la période récente. Ces sous-échantillons n'ont pas leurs propres nuls.
- **Nul du « 61 % » d'E40** : le ciblage réalise **62 %** des hausses en exposition basse sur ces 56 épisodes, contre 52 % (GARCH) et 57 % (GJR) en moyenne sous les nuls, et 55 % et 60 % à leurs 95es centiles. **L'essentiel du « 61 % » est donc mécanique** ; l'excédent, de 5 à 10 points, dépasse les deux nuls. Pour les baisses, rien de particulier : 54 % contre 52 et 54 %.
- **Effet moyen du timing** : **−0,10**, contre +0,03 et 0,00 sous les nuls. Le centile bas des nuls n'a pas été exporté : pas de p.

**Recalcul déclaré sur la crise de 2008 (NP-53)** : les chiffres de la revue sont confirmés.

| Épisodes | Nombre | Part évitée | Erreur de la loi v1 |
|---|---|---|---|
| Pic ≤ 2007 (publié : fixe δ) | 33 | 0,166 | **0,1121** |
| Creux ≤ 2007 | 26 | 0,127 | 0,1006 (sensibilité) |
| Crise de 2008 (à cheval) | 7 | 0,309 | 0,155 |
| Pic ≥ 2008 (publié : évaluation) | 30 | 0,051 | 0,231 |
| Creux ≥ 2008 | 37 | 0,100 | 0,217 |

δ reste figé à 0,1121 et aucun verdict ne change.

**Prédictions** : corrélation (0,42 à 0,55) juste ; issue « à porter » donnée à 50 % par moi et 60 % par la revue ; p ajusté GJR dans la fourchette de la revue (0,01 à 0,12) ; effet moyen annoncé par la revue (−0,09) juste. « Moins de 10 points au-dessus des nuls » : juste pour GJR (5), limite pour GARCH (10,2).

**Suite** : H84 passe en tête du test final, en estimation (D15). L'effet minimal détectable y est de 0,45 à 0,61 (NP-35) et l'effet vrai est sans doute plus faible que 0,53 : une réserve non concluante est probable (la revue estime à 25 % les chances de confirmation).

**Essais** : 0 (compteur inchangé par E46) ; tests : +1.

## Écarts au protocole
Aucun sur le calcul. Durée : 8 minutes, contre environ 6 annoncées.
- **Erratum du 23/12/2026** : la moyenne des chocs simulés n'était pas recentrée (−0,005 à −0,021 écart-type). Effet mesuré sur les nuls des sept indices (simulé, 1 500 histoires) : 0,003 au plus sur l'effet moyen ; corrélation requise sous GJR de 0,48 à 0,51 et p ajusté d'environ 0,02 à 0,03. Verdict inchangé, avec une marge plus mince ; pas de recalcul.

# E49 — H86 se retrouve-t-elle sur des indices jamais utilisés ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** le lancement. Après, on n'y change plus que la ligne de statut et les sections « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 23/12/2026. Origine : demande de Victor, NP-62.
- **Statut : validé par Victor le 23/12/2026.**
- **Hypothèse** : **H86** ([registre](../hypotheses.md)) : *pendant les baisses datées d'au moins 10 %, l'effet moyen du timing du ciblage est négatif, sous le 5e centile de nuls GARCH et GJR.*
- **Maillon du fil rouge** : 4 et 6. **Papier** : P2, dont H86 est le candidat au résultat principal.
- **Push avant lancement (D13)** : protocole poussé, relu, puis validé.

## Univers
Fixé par une [règle](../e49_univers.md) commitée (`e1372eb`) **avant tout téléchargement**, puis appliquée telle quelle ([rapport](../../resultats/donnees/e49_univers.md)).

- **Huit indices retenus** : AEX, IBEX 35, S&P/ASX 200, KOSPI, TAIEX, Bovespa (depuis juillet 1994), IPC (Mexique), Straits Times.
- **Exclu** : OMX Stockholm 30, aucune donnée avant 2008 chez Yahoo. Remplacé par le premier remplaçant, le Straits Times.
- **Non consultés** : BSE Sensex, Jakarta Composite, KLCI.
- **Déclaré** : l'AEX a contenu Unibail-Rodamco (jusqu'en mars 2023), Air France-KLM un temps et ArcelorMittal, aussi dans l'IBEX 35. Le Bovespa réinvestit les dividendes.
- **Période** : du début de chaque série (1990 à 1997) au 16/12/2026, comme E46. σ* = médiane d'avant 2008.
- **Verrou** : l'après-2007 n'est pas sur le disque. Il sera téléchargé au lancement, avec les contrôles écrits dans la règle. Un indice qui échoue est retiré sans remplaçant ; moins de six : arrêt.
- Réserves non lues.

## Ce qui a déjà été vu
- **Sur ces huit indices : rien dans ce projet.** De l'avant-2008, le code n'a tiré que la structure des séries et les paramètres GARCH et GJR (pour la puissance). Aucun rendement moyen, aucune baisse, aucun effet n'a été affiché.
- **Connaissance générale** : tout le monde sait que ces marchés ont chuté en 2008 et en 2020. L'effet du timing, lui, n'a pas été regardé.
- **H86 est née sur les sept indices d'E46** (−0,099) et sur les secteurs d'E30 (−0,076) ; E48 l'a retrouvée sur ces mêmes données.
- **Tranches de perte, déjà vues sur les sept indices, sans nul.** La revue n°5 a lu dans `e48_episodes.csv` l'écart avec l'exposition moyenne de toute la période :

| Perte | Épisodes | Écart lu par la revue | Effet du timing (lu par moi en vérifiant) |
|---|---|---|---|
| 10 à 20 % | 17 | **−15 points** | −17 |
| 20 à 35 % | 21 | **+1 point** | −8 |
| plus de 35 % | 18 | **+12 points** | −6 |

  Les tranches d'E49 ont donc été choisies en connaissant ces chiffres. Elles sont secondaires.

## Ce que cette réplication ne peut pas être
- **Pas une preuve indépendante** : les crises de 1998, 2000–2003, 2008, 2020 et 2022 sont en partie communes aux deux univers. D'où le secondaire « loin des creux d'E46 ».
- **Pas la réserve** : le test final reste US 1885–1984 (principal) et CAC 40 (secondaire). Après E49, le CAC 40 n'est plus un juge indépendant de l'AEX et de l'IBEX 35.

## Mesures
Celles d'[E48](E48_timing_moyen.md), avec le même code :
- **Effet du timing** = part évitée réelle − part évitée par une exposition constante, égale à la moyenne tenue pendant l'épisode. Avec frais (10 pb) et sans frais.
- **Écart avec l'exposition moyenne de toute la période** = effet du timing + effet d'une exposition plus basse pendant la baisse.

**Nuls** : GARCH et GJR ajustés par indice avant 2008, 5 000 histoires chacun, graine 20270601. Chaque histoire simule **les quinze indices ensemble** (les huit, et les sept d'E46), avec des chocs tirés aux mêmes dates.
- *Différence avec E46* : les nouveaux indices ne commencent pas tous la même année. Ils sont donc simulés sur un calendrier commun (celui du S&P 500), puis coupés à leur vraie première date. Sinon les crises simulées ne tomberaient plus en même temps, et les nuls seraient trop étroits.
- *Défaut trouvé et corrigé avant ce commit, sur simulé* : les chocs sont tirés sur les jours où les quinze bourses sont ouvertes (1 985 jours, juillet 1997 à 2007). Leur moyenne y est négative (−0,01 à −0,06 écart-type). Dans la première version, cela relevait les nuls des sept indices de 0,011 et rendait E49 plus facile à passer. Les chocs sont maintenant recentrés, avec un test. Contrôle : les sept indices redonnent +0,027 et −0,006, contre +0,029 et −0,001 publiés.

## Critère de décision (fixé à l'avance) : trois verdicts
**La règle** (celle d'E48, et un effet négatif) : l'effet moyen est sous le 5e centile des **deux** nuls **et négatif**, **avec frais et sans frais**.
- *Exiger un effet négatif ne déplace que le seuil sans frais, de +0,001 à 0* (seuils simulés ci-dessous). Avec frais, le seuil est déjà sous zéro.

| Verdict | Condition | Conséquence |
|---|---|---|
| **« H86 répliquée sur des indices jamais utilisés (pas démontrée) »** | la règle passe **et** l'IC à 95 % par grappes, avec frais, est entièrement sous zéro | H86 garde sa place au test final |
| **« H86 en partie répliquée : le timing protège moins que ne le prévoient GARCH et GJR ; un coût n'est pas établi »** | la règle passe seulement | H86 garde sa place au test final. P2 n'emploie pas le mot « coûte », et H86 n'y est pas présentée comme un coût |
| **« H86 non répliquée »** | sinon | H86 n'est pas le résultat principal de P2 |

**Pourquoi trois verdicts** : avec un effet vrai **nul**, la règle seule passe dans **23 à 37 %** des cas (simulé), contre **4 à 6 %** quand on exige aussi l'IC. La règle seule ne suffit donc pas pour parler d'un coût.

## Secondaires déclarés (avec leurs nuls, sans effet sur la décision)
1. **Loin des creux d'E46** : épisodes dont le creux est à plus de 90 jours de tout creux des sept indices. Dans chaque histoire simulée, le tri se fait contre les sept indices **simulés**.
2. **Pertes de 10 à 20, 20 à 35 et plus de 35 %** : effet du timing et écart avec l'exposition moyenne de toute la période.
3. **Écart avec l'exposition moyenne de toute la période**, tous épisodes.
4. **Placebo interne** d'E48, avec ses deux phrases de lecture et ses limites.
5. **Par indice**, sans correction pour huit lectures.
6. Déjà dans le code d'E48, rapportés aussi : médiane, seuils de 15 et 20 %, sans l'épisode le plus coûteux.

## Puissance (simulé, `python -m experiences.e49_replication_indices puissance`, `e49_puissance.csv`)
1 000 histoires par nul, paramètres d'avant 2008, quinze indices. Pour −0,075 et −0,05 : le plus faible des deux mondes. Aucun épisode observé n'est calculé.

| Effet moyen vrai (avec frais) | La règle passe, dispersion × 1 | × 1,5 | « Répliquée », dispersion × 1 | × 1,5 |
|---|---|---|---|---|
| −0,075 | 99,1 % | 95,5 % | 86,7 % | 67,3 % |
| **−0,05** | **93,8 %** | 85,6 % | 67,3 % | **43,5 %** |
| 0 (fausses alertes, GARCH / GJR) | 29,1 % / 22,6 % | 36,5 % / 30,8 % | 6,2 % / 4,1 % | 6,2 % / 4,1 % |

- **« Répliquée » est exigeante** : si l'effet vrai vaut −0,05 avec une dispersion × 1,5, elle sort moins d'une fois sur deux (44 %), presque à égalité avec « en partie » (42 %).
- **La condition d'arrêt (moins de 60 % à −0,05, × 1) n'est pas remplie.** 48 à 58 épisodes par histoire (médianes), dont 15 à 17 loin des creux des sept indices.
- **Règle de puissance v2** (effet d'E48 divisé par deux, soit −0,05, et dispersion × 1,5 ; 80 % exigés) : atteinte pour la règle seule (86 %), **pas pour « répliquée »** (44 %).
- **Cette puissance est haute parce que la barre est basse.** Sur ces indices, les nuls donnent un timing *favorable* en moyenne (+0,053 sous GARCH, +0,017 sous GJR, contre +0,029 et −0,001 pour les sept). Les seuils sont donc proches de zéro : environ **−0,013 avec frais et 0 sans frais** (+0,001 sans la condition de signe). Un effet très faible pourrait passer : d'où les trois verdicts.
- **La dispersion × 1,5 est la plus réaliste** : dans E48, l'écart-type par grappes (0,027) valait 1,6 fois celui du nul GJR.

## Variantes et nombre d'essais
**1 essai** (règle D14 : une statistique conjointe sur un univers fixé d'avance), 150 → 151, reste 49. **1 test** (H86), 30 → 31. Marge avant le test final : 28 → 27.

## Prédiction

| Issue | Moi | Revue n°5 |
|---|---|---|
| **La règle passe** (répliquée ou en partie) | **85 %** | **70 %** |
| **« Répliquée »** (ajoutée le 23/12/2026 avec les trois verdicts) | **55 %** | **50 %** |
| Effet moyen négatif, avec et sans frais | 90 % | — |
| Loin des creux d'E46 : sous les deux nuls | 55 % | — |
| Écart avec l'exposition moyenne : sous les deux nuls | 80 % | — |
| Effet du timing plus coûteux à 10–20 % qu'à plus de 35 % | 80 % | — |
| Placebo interne : p < 5 % | 85 % | — |
| Les huit indices négatifs | 40 % | — |

J'attends un effet entre −0,04 et −0,09. Je connaissais la prédiction de la revue et le calcul de puissance en écrivant la mienne. **Prédiction de Victor** : *à écrire avant le lancement, s'il le souhaite.*

## Garde-fous
1. Les creux et l'effet moyen des sept indices redonnent E46 (1e-9).
2. L'avant-2008 est le même dans les deux téléchargements (1e-6 en relatif).
3. Effet sans décalage du placebo interne = effet moyen sans frais (1e-9).

Si l'un échoue : arrêt et avenant écrit.

## Tests écrits avant le lancement
`tests/test_e49_univers.py` (14) et `tests/test_e49_replication_indices.py` (9) :
- règle d'univers : chaque défaut, ancienneté, ordre des remplaçants, une panne du site n'est pas une exclusion, rapport sans rendement ;
- **verrou** : après 2007, ni chargement, ni téléchargement, ni lancement sans la ligne de statut ;
- **chocs simultanés** malgré des débuts différents ; chocs recentrés sur les jours communs ; tri à 90 jours ; mesures et tranches à la main ; les trois verdicts ; puissance aux extrêmes ;
- **répétition générale** sur séries simulées, avec un indice retiré après 2007, puis arrêt si l'avant-2008 a changé.
- **Troncature** : l'exposition vient du code d'E46, déjà testé. La datation et les expositions moyennes sont connues après coup : E49 décrit, il ne décide rien en temps réel.

Durée prévue : environ 10 minutes.

## Risques et biais connus
- **Nuls peu réalistes** : passer dit que GARCH et GJR ne suffisent pas, pas pourquoi. Ils n'ont ni rebonds groupés, ni retour à la moyenne.
- **Paramètres d'avant 2008** : dix ans seulement pour le TAIEX et le KOSPI, crise asiatique comprise.
- **Fuseaux** : les chocs sont liés par date. Asie, Europe et Amérique le sont donc moins dans les nuls que dans la réalité, ce qui peut les rendre un peu trop étroits.
- **Une seule source de prix**, sans vérification croisée. Le Straits Times a changé de composition en 2008.
- **Placebo interne** : limites d'E48 (épisodes simultanés décalés séparément, sauts isolés).

## Résultat
*Lancé le 23/12/2026 après validation et push du protocole (`fedb32a`), avec `python -m experiences.e49_replication_indices` (6 min) ; sorties `resultats/experiences/e49_verdict.csv`, `e49_nuls.csv`, `e49_placebo_interne.csv`, `e49_episodes.csv`. Les trois garde-fous sont passés.*

**Verdict : « H86 répliquée sur des indices jamais utilisés (pas démontrée) ».** La règle passe et l'IC par grappes est entièrement sous zéro. **Mais 63 épisodes sur 69 tombent pendant les mêmes crises que ceux d'E46** : c'est surtout la même histoire vue depuis d'autres marchés.

### Indices retirés après 2007
**Aucun.** Les huit passent les contrôles de 2008 à 2026, et l'avant-2008 est identique dans les deux téléchargements.

### Décision (69 épisodes, 20 grappes)

| | Observé | 5e centile GARCH | 5e centile GJR | p GARCH | p GJR |
|---|---|---|---|---|---|
| **Avec frais** | **−0,069** | +0,018 | −0,013 | 0,0002 | 0,0002 |
| **Sans frais** | **−0,056** | +0,031 | +0,000 | 0,0002 | 0,0002 |

- **IC à 95 % par grappes, avec frais : [−0,108 ; −0,029]**, entièrement sous zéro.
- 0,0002 est le plus petit p possible : aucune des 5 000 histoires n'atteint l'observé.
- L'effet est plus faible que sur les sept indices (−0,099). Les frais en expliquent 18 %.

### Loin des creux d'E46
**Six épisodes seulement**, contre 15 à 17 en moyenne dans les mondes simulés (p 0,009 et 0,004 du côté bas).

| 6 épisodes | Observé | 5e centile GARCH / GJR | p GARCH / GJR |
|---|---|---|---|
| Avec frais | −0,039 | −0,004 / −0,038 | 0,005 / **0,0496** |
| Sans frais | −0,033 | +0,009 / −0,025 | 0,002 / 0,031 |

- L'effet garde son signe et passe sous les deux seuils, mais **au ras du seuil GJR**, avec six épisodes. Il n'en sort presque rien.
- **Les vraies crises sont plus communes aux deux univers que les crises simulées.** Les nuls sous-estiment donc sans doute la dépendance entre marchés, et leurs p sont trop petits. L'IC par grappes, qui tient compte de ces crises communes, est le chiffre le plus sûr.

### Tranches de perte et écart avec l'exposition moyenne

| Perte (épisodes) | Effet du timing | 5es centiles GARCH / GJR | p | Écart avec l'exposition moyenne | 5es centiles GARCH / GJR | p | *Sept indices (déjà vu)* |
|---|---|---|---|---|---|---|---|
| 10 à 20 % (20) | −0,149 | −0,048 / −0,102 | 0,0002 / 0,005 | **−0,170** | −0,058 / −0,097 | 0,0002 / 0,002 | *−0,15* |
| 20 à 35 % (28) | −0,044 | −0,004 / −0,042 | 0,001 / 0,043 | **−0,007** | +0,053 / +0,021 | 0,001 / 0,007 | *+0,01* |
| plus de 35 % (21) | −0,025 | +0,044 / +0,025 | 0,0004 / 0,0008 | **+0,115** | +0,192 / +0,153 | 0,001 / 0,003 | *+0,12* |
| **Tous (69)** | **−0,069** | +0,018 / −0,013 | 0,0002 / 0,0002 | **−0,017** | +0,093 / +0,065 | 0,0002 / 0,0002 | *−0,005* |

- **Le même profil que sur les sept indices** : le ciblage protège moins bien que son exposition moyenne dans les petites baisses, et mieux dans les grandes.
- **Ce profil est en partie mécanique** : les nuls l'ont aussi (−0,03, +0,08 et +0,22 en moyenne sous GJR). Ce qui dépasse les nuls, c'est le niveau, plus bas de 0,09 à 0,14 dans chaque tranche.
- **Le ciblage n'a pas réduit l'exposition autant que prévu** : 83 % pendant les baisses contre 89 % sur toute la période. L'effet « entre » est de +0,052, sous les nuls (+0,089 et +0,087 en moyenne ; p 0,037 et 0,013).

### Placebo interne
Observé −0,056 (sans frais), moyenne des décalages +0,012, 5e centile −0,013, **p 0,0002**. Lecture d'E48 : « le calendrier précis des positions a coûté plus que les mêmes positions décalées ». Mêmes limites que dans E48.

### Par indice

| Indice | Épisodes | Effet du timing | p GARCH | p GJR | Écart avec l'exposition moyenne |
|---|---|---|---|---|---|
| Straits Times | 10 | −0,148 | 0,0002 | 0,0002 | −0,118 |
| KOSPI | 9 | −0,083 | 0,001 | 0,006 | −0,083 |
| IBEX 35 | 10 | −0,077 | 0,018 | 0,047 | +0,006 |
| ASX 200 | 7 | −0,073 | **0,066** | **0,162** | +0,044 |
| TAIEX | 7 | −0,072 | 0,005 | 0,018 | −0,045 |
| AEX | 7 | −0,057 | 0,026 | **0,087** | +0,054 |
| IPC (Mexique) | 10 | −0,032 | **0,074** | **0,131** | +0,011 |
| Bovespa | 9 | −0,0002 | **0,153** | **0,401** | +0,023 |

- **Aucun n'est positif, mais le Bovespa est à zéro.** Quatre sur huit passent sous les deux nuls pris seuls. Pas de correction pour huit lectures.
- **Le Straits Times pèse le plus**, et il est entré comme remplaçant, par la règle écrite avant le téléchargement. Sans lui, la moyenne serait de −0,055 (−0,044 sans frais) : calcul non déclaré, sans nul.
- Autres mesures d'E48 : médiane −0,052, au moins 15 % −0,052, au moins 20 % −0,036, sans l'épisode le plus coûteux −0,061 ; toutes sous les deux nuls (p 0,0004 au plus).

### Bilan
- **Ce que cela veut dire** : le coût moyen du timing pendant les baisses ne tenait pas au choix des sept indices. Il se retrouve, plus faible, sur huit marchés choisis par une règle écrite d'avance.
- **Ce que cela ne veut pas dire** : ni que H86 est démontrée, ni qu'elle vaut pour d'autres crises que celles de 1990–2026. Seule la réserve américaine 1885–1984 peut le dire.
- **Prédictions** : la règle passe (85 %) et « répliquée » (55 %) se sont produites, contre 70 % et 50 % pour la revue. Les six autres aussi, dont deux de justesse : loin des creux d'E46 (p 0,0496) et huit indices négatifs (Bovespa −0,0002). Effet attendu entre −0,04 et −0,09 : juste.
- **Essais** : 1 (150 → 151, reste 49) ; tests : 30 → 31.

### Contrôles après le lancement
- **Valeurs observées** (décision, tranches, loin des creux, par indice) et placebo interne refaits par un second calcul, depuis les réponses brutes de Yahoo : mêmes valeurs.
- **Nuls** : rejoués avec les mêmes graines, moyennes identiques.
- **Défaut des nuls, découvert après le lancement** : dans 4 % des histoires (208 sous GARCH, 201 sous GJR, sur 5 000), un indice, surtout le KOSPI, perd plus de 100 % en un jour, ce qui est impossible. Sans ces histoires, les seuils bougent de 0,001 au plus et **aucun résultat ne change**, y compris loin des creux d'E46 (p 0,0496).

## Écarts au protocole
- Aucun sur les données, la règle, les mesures ou les nuls. Durée : 6 minutes, contre 10 annoncées.
- **Ajouts non déclarés, descriptifs** : la moyenne sans le Straits Times, l'exposition moyenne pendant les baisses, et le rejeu des nuls sans les histoires impossibles.

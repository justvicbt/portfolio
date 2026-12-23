# E45c — Le simulateur du test final, corrigé et recalibré

*Demandé par Victor le 23/12/2026. Données simulées, et entraînement 1990–2007 seulement : 0 essai, 0 test, aucune réserve lue. Les sections jusqu'à « Résultat » ont été écrites avant le calcul ; la règle, le code et le résultat sont dans le même commit.*

## Pourquoi
Dans 4 % des histoires d'[E49](E49_replication_indices.md), un indice perdait plus de 100 % en un jour. Les modèles GARCH et GJR étaient ajustés sur des rendements **simples**, qu'aucune formule n'empêche de passer sous −100 %.

## Le simulateur corrigé (`experiences/simulateur_final.py`)
1. GARCH et GJR **réajustés sur les rendements logarithmiques**, avec le même code d'ajustement qu'E21.
2. Chocs tirés dans les résidus, **recentrés** (moyenne nulle, variance de 1).
3. Retour aux rendements simples, exp(x) − 1 : une perte de plus de 100 % est impossible par construction.

**Contrôle publié** : la pire journée simulée face à la pire journée réelle de l'entraînement, pour les quinze indices, à longueur égale (500 histoires), ancien et nouveau simulateur. Cette comparaison ne sert pas à choisir : le simulateur est fixé ci-dessus.

**Ce simulateur servira au test final.** Les résultats publiés (E21, E28, E46 à E49) ne sont pas recalculés.

## Recalibrage de H84 et H86
**Mêmes règles de choix qu'[E45](E45_intervalle_final.md) et [E45b](E45b_intervalle_h86.md)** : mêmes familles, mêmes facteurs, 90 % de couverture dans tous les mondes sur la moitié « choix », contrôle sur l'autre moitié. Seuls les mondes GARCH et GJR changent de simulateur. 1 000 histoires par cellule, graine 20270801.
- **H86** : US 1885–1984 et CAC 40 ; mondes GARCH, GJR, bootstrap et effets observés ; contrôle « monde agité ».
- **H84** : US 1885–1984 ; mondes GARCH, GJR, bootstrap et relation forte.

**Puissance**, 1 000 histoires par monde, la plus faible des deux :
- **H86** : effet moyen sous le plus bas des deux 5es centiles, comme dans [E48](E48_timing_moyen.md), à −0,10, −0,075 et −0,05 ; puis avec la règle d'E49 (avec et sans frais, effet négatif), et avec l'intervalle retenu entièrement sous zéro.
- **H84** : corrélation au-dessus du plus haut des deux 95es centiles, pour un lien vrai de 0,50, 0,35 et 0,27 (la moitié d'E46). Lien ajouté aux épisodes simulés comme dans E30.
- Dispersion × 1 et × 1,5.

## D19 : sur quelle période ajuster les nuls du test final ?
**Proposition de Victor** : nuls ajustés sur chaque fenêtre de la réserve, au lancement, par le même code ; paramètres 1990–2007 en secondaire ; σ* du S&P 500 1990–2007, inchangé.

**Étude, sur de fausses réserves simulées** (200 par monde, graine 20270901) :
- chaque fausse réserve a les longueurs de 1885–1925 et de 1926–1984 ; elle vient du GJR 1990–2007, puis d'un **monde agité** (volatilité × 1,5), car la vraie réserve contient 1929–1932 ;
- **option « réserve »** : GARCH et GJR réajustés sur chacune des deux fenêtres, 200 histoires par nul ;
- **option « 1990–2007 »** : seuils tirés des paramètres d'entraînement ;
- pour les deux : part des fausses réserves sous les seuils sans effet ajouté (fausses alertes), puis à −0,10, −0,075 et −0,05, dispersion × 1 et × 1,5.

## Prédiction
- Intervalles inchangés pour H86 et H84 : 75 %.
- Puissance de H86 à −0,05 (× 1) entre 25 et 45 % : 80 %.
- Fausses alertes des deux options entre 2 et 8 % dans le monde calme : 80 %. Dans le monde agité, l'option « 1990–2007 » s'éloigne plus de 5 % que l'option « réserve » : 65 %.

## Résultat
*Calculé le 23/12/2026 : `python -m experiences.simulateur_final` (4 s), `python -m experiences.e45c_simulateur_final calibrer` (75 s) et `d19` (22 min). Sorties `simulateur_pire_journee.csv`, `e45c_choix.csv`, `e45c_couverture.csv`, `e45c_puissance.csv`, `e45c_d19.csv` dans `resultats/experiences/`.*

### Pire journée, simulée et réelle (entraînement, longueur égale)

| Indice (GJR) | Pire journée réelle | Simulée, ancien (médiane) | Simulée, corrigé (médiane ; 5e centile) | Histoires impossibles, ancien → corrigé |
|---|---|---|---|---|
| S&P 500 | −6,9 % | −8,5 % | −8,3 % ; −18,1 % | 0,2 % → **0** |
| DAX | −9,2 % | −12,3 % | −11,9 % ; −20,9 % | 0 → 0 |
| KOSPI | −12,0 % | −16,7 % | −14,7 % ; −40,5 % | 1,2 % → **0** |
| Straits Times | −8,7 % | −12,0 % | −11,4 % ; −28,4 % | 0,2 % → **0** |

- **Plus aucune perte impossible**, sur les quinze indices et les deux modèles.
- **Le simulateur reste un peu plus dur que la réalité** pour ces quatre indices, mais la pire journée réelle est dans la plage simulée. Seule exception, à la limite : le Nikkei sous GARCH, plus doux que 96 % des histoires.
- **Il reste des journées extrêmes** : une perte de plus de 50 % en un jour dans 2 à 5 % des histoires du KOSPI, 0,2 % de celles du S&P 500 sous GJR.

### Intervalles : un échec, et un changement

| | Ancien (E45, E45b) | **Avec le simulateur corrigé** | Pire cellule, choix / contrôle |
|---|---|---|---|
| **H86, US 1885–1984** | percentile ×1 | **aucun : le percentile ×1 est choisi, puis échoue au contrôle** | 91,0 % / **86,8 %** (87,3 % exigés) |
| H86, CAC 40 | Student ×1 | **percentile ×1,75** | 91,6 % / 90,8 % |
| H84, US 1885–1984 | Fisher ×1 | **Fisher ×1** | 93,4 % / 94,6 % |

- **Échec du contrôle : avenant requis, pas de second choix improvisé** (règle d'E45). L'échec est mince et vient du monde GARCH. À titre d'information, le Student ×1 couvre 95,2 % puis 93,6 %, et le percentile ×1,25 96,6 % puis 95,4 %.
- **Proposition d'avenant (P38)** : même règle, mêmes familles, 4 000 histoires nouvelles par cellule et une graine neuve. L'erreur d'échantillonnage serait divisée par deux.

### Puissance (la plus faible des deux mondes ; dispersion × 1 / × 1,5)

| H86, effet vrai | US : ancien (E48) | US : corrigé | US : règle d'E49 | US : règle et intervalle* | CAC 40 : ancien | CAC 40 : corrigé |
|---|---|---|---|---|---|---|
| −0,10 | 91 / 81 % | **89 / 80 %** | 88 / 80 % | 86 / 68 % | 51 / 51 % | 42 / 43 % |
| −0,075 | 69 / 62 % | **64 / 59 %** | 63 / 58 % | 62 / 46 % | 32 / 38 % | 25 / 32 % |
| −0,05 | 32 / 37 % | **28 / 35 %** | 27 / 34 % | 26 / 25 % | 17 / 27 % | 13 / 22 % |

*\* Avec le percentile ×1, qui n'est pas retenu : à refaire après l'avenant.* CAC 40 : seules les histoires d'au moins 3 épisodes comptent ici, 75 % sous GARCH et 90 % sous GJR.

| H84, lien vrai | 0,50 | 0,35 | 0,27 |
|---|---|---|---|
| Puissance (US 1885–1984) | 41 / 46 % | 15 / 26 % | 7 / 19 % |

- **H86 perd 1 à 5 points** sur les États-Unis : 17 à 21 épisodes par histoire au lieu de 22 à 23, et un seuil un peu plus bas (−0,065 contre −0,061).
- **H84** : seuil à 0,57. E45 annonçait « environ 25 % » pour un lien de 0,50, par un calcul rapide ; la simulation donne 41 %. Elle reste très peu puissante.
- **Les deux restent des estimations** au test final.

### D19 : ajuster les nuls sur la réserve, ou sur 1990–2007 ?
200 fausses réserves par monde, règle d'E49 ; dispersion × 1 / × 1,5.

| | Fausses alertes | −0,10 | −0,075 | −0,05 |
|---|---|---|---|---|
| **Monde calme**, nuls ajustés sur la réserve | 5,5 % | 89 / 79 % | 63 / 59 % | 32 / 38 % |
| Monde calme, paramètres 1990–2007 | 6,0 % | 87 / 78 % | 64 / 61 % | 31 / 39 % |
| **Monde agité**, nuls ajustés sur la réserve | **5,5 %** | 96 / 92 % | **82 / 70 %** | 46 / 46 % |
| Monde agité, paramètres 1990–2007 | **1,5 %** | 93 / 80 % | **59 / 55 %** | 30 / 35 % |

- **Si la réserve ressemble à 1990–2007, les deux options se valent.**
- **Si elle est plus agitée, l'option « réserve » est meilleure** : elle garde ses 5 % de fausses alertes, alors que les paramètres 1990–2007 deviennent trop sévères (1,5 %) et perdent jusqu'à 23 points de puissance.
- **Ces chiffres soutiennent la proposition de Victor.** Précision : environ ± 3 points sur les fausses alertes, ± 7 points au milieu de l'échelle.
- **Limite** : les fausses réserves viennent elles-mêmes d'un GJR. L'étude ne dit rien d'une réserve qui ne ressemblerait à aucun GARCH.
- **À écrire dans le dépôt** : l'ajustement lit les rendements de la réserve, mais pas l'effet du timing. Il est mécanique, fait une seule fois, au lancement, par un code déjà commité.

### Prédictions
Fausse pour les intervalles (75 % qu'ils ne bougent pas : celui du CAC 40 a changé et celui des États-Unis a échoué). Justes pour la puissance à −0,05, les fausses alertes et le monde agité.

**Non recalibrés à cette étape** : H49 et H55 v2 (E45). H49 l'est dans l'avenant ci-dessous ; H55 v2 est retirée du test final.

**Essais** : 0 ; tests : 0. Compteurs inchangés (151 et 31).

## Avenant P38 et H49 (accepté par Victor le 23/12/2026 ; règle écrite avant le calcul)
**H86, US 1885–1984** : même règle, mêmes familles, mêmes mondes, **4 000 histoires nouvelles** par cellule (2 000 pour le choix, 2 000 pour le contrôle), graine neuve 20271001, **un seul tirage**.
- Contrôle : au moins 90 % moins deux erreurs types, soit 88,7 % avec 2 000 histoires.
- **S'il échoue au contrôle : Student ×1, sans autre tirage.**
- La puissance « règle et intervalle » est ensuite refaite avec l'intervalle retenu, sur les histoires déjà tirées pour la puissance.
- Le CAC 40 et H84 ne sont pas retirés : leurs intervalles ont passé le contrôle.

**H49, descriptive** (deux fenêtres américaines séparées) : règle, familles et mondes d'E45, avec le simulateur corrigé ; 1 000 histoires par cellule, graine 20271101. Si un contrôle échoue : la fenêtre est donnée sans intervalle, sauf avenant.

### Résultat de l'avenant
*Calculé le 23/12/2026, un seul tirage ; sorties `e45c_avenant_*.csv` et `e45c_h49_*.csv`.*

**H86, US 1885–1984 : le percentile ×1 est retenu.** Pire cellule : 90,2 % au choix, **90,1 % au contrôle**, pour 88,7 % exigés. Le repli (Student ×1) n'a pas servi.
- La marge est mince : la couverture vraie est proche de 90 %, pas de 95 %. Le premier échec (86,8 % sur 500 histoires) et ce passage sont tous deux à citer.
- **Puissance « règle et intervalle »** : même intervalle, donc mêmes chiffres que ci-dessus : 86 / 68 % à −0,10, 62 / 46 % à −0,075, 26 / 25 % à −0,05.

**H49** : deux intervalles, aucun échec.

| Fenêtre | Ancien (E45) | **Simulateur corrigé** | Pire cellule, choix / contrôle | Largeur moyenne selon le monde |
|---|---|---|---|---|
| US 1926–1984 | percentile ×1,25 | **percentile ×1,25** | 92,8 % / 91,4 % | 17 à 37 points |
| US 1885–1925 | percentile ×1,25 | **percentile ×1,5** | 91,2 % / 91,6 % | 20 à 45 points |

- Ces intervalles sont très larges : même là où l'écart vrai simulé atteint 12 à 15 points, ils n'excluent zéro que dans 3 à 51 % des histoires. C'est une raison de plus de ne donner aucun verdict.

## CAC 40 : datation depuis 1990 (demandé par Victor le 24/12/2026 ; règle écrite avant le calcul)
**Pourquoi** : dater le CAC sur 2008–2026 seulement perdait la crise de 2008, dont le pic est en 2007 (FAI-47). Il est maintenant **daté sur la série entière depuis 1990**, et seuls les **creux après 2007** sont gardés, comme les secteurs d'E30.
- **Simulation** : 9 346 séances du 02/03/1990 au 16/12/2026 (structure publiée, aucun rendement lu), modèles du DAX, même datation, même tri.
- **Si le nombre médian d'épisodes change**, l'intervalle et la puissance sont refaits : règle, familles et mondes d'E45b, simulateur corrigé, 1 000 histoires par cellule, graine 20271301. Le monde « effets observés » prend le nombre médian d'épisodes du GJR.
- Si le contrôle échoue : pas d'intervalle pour le CAC, sauf avenant.

### Résultat pour le CAC 40
*Calculé le 24/12/2026 (12 s) ; sorties `e45c_cac_*.csv`.*

**Le nombre d'épisodes augmente un peu** : 3,5 → 3,7 en moyenne sous GARCH, 4,2 → 4,5 sous GJR ; les histoires de moins de 3 épisodes passent de 24 à 18 % et de 9 à 6 %. La médiane reste à 4. La règle ci-dessus parlait de la médiane ; la demande de Victor porte sur le nombre d'épisodes. **Le recalibrage est donc adopté.**

| | Avant (2008–2026 seul) | **Daté depuis 1990** |
|---|---|---|
| Intervalle | percentile ×1,75 | **centré ×1,75** (estimation ± 1,75 × 1,96 écart-type bootstrap) |
| Pire cellule, choix / contrôle | 91,6 / 90,8 % | 90,4 / 91,4 % |
| Largeur moyenne selon le monde | 0,23 à 0,36 | 0,23 à 0,37 |
| Puissance, la règle, à −0,10 (× 1 / × 1,5) | 41 / 42 % | 41 / 44 % |
| Puissance, la règle, à −0,05 | 12 / 21 % | 13 / 23 % |
| Puissance, règle et intervalle, à −0,10 | 29 / 19 % | 23 / 17 % |

Le CAC 40 garde l'épisode de 2008, mais n'apprend toujours presque rien sur H86.

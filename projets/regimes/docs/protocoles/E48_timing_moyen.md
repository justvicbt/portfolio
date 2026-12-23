# E48 (génératif) — Le timing du ciblage coûte-t-il, en moyenne, pendant les baisses ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** le lancement. Après, on n'y change plus que la ligne de statut et les sections « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 23/12/2026. Origine : P32 et NP-61 (proposition reçue de Victor).
- **Statut : validé par Victor le 23/12/2026.**
- **Hypothèse** : **H86** ([registre](../hypotheses.md)) : *pendant les baisses datées d'au moins 10 %, l'effet moyen du timing du ciblage est négatif, sous le 5e centile de nuls GARCH et GJR.*
- **Maillon du fil rouge** : 4 (où le timing coûte-t-il ?). **Papier** : P2, dont H86 est le **candidat** au résultat principal.
- **Push avant lancement (D13)** : protocole poussé, relu, puis validé.

## Ce qui a déjà été vu : la réponse à a) est presque connue
**H86 est née après coup.** Elle vient d'un secondaire d'E46 et d'un secondaire d'E30, sur les données mêmes qu'E48 réutilise.

| Déjà publié | Effet moyen | Nul GARCH : moyenne (95e centile) | Nul GJR : moyenne (95e centile) |
|---|---|---|---|
| Indices, 56 épisodes (E46) | **−0,099** | +0,029 (+0,056) | −0,001 (+0,029) |
| Secteurs propres, 141 épisodes (E30) | **−0,076** | +0,029 (+0,054) | +0,005 (+0,030) |

- **Indices** : les 5es centiles n'ont pas été publiés. Si les nuls sont à peu près symétriques, ils valent environ 0,00 (GARCH) et −0,03 (GJR). L'observé est loin en dessous.
- **Secteurs propres** : les p publiés (1,000 du côté droit) impliquent que les 5 000 histoires de chaque nul, ou presque, sont au-dessus de l'observé.
- **Conséquence** : passer a) n'apprendra presque rien. b) est probable aussi, car les frais sont faibles. **Le critère de décision est donc presque acquis d'avance**, et « H86 portée au test final » ne sera pas une preuve. Ce qu'E48 apporte vraiment : le poids des frais, la solidité (c), la réconciliation avec E36 (d) et la puissance au test final (e).
- **Vu par la revue n°5** : elle a lu dans `e46_episodes.csv` la **médiane**, la **part d'épisodes négatifs**, l'**IC par grappes** et les **moyennes par période et par marché**. Pour la revue, ces lignes d'E48 ne sont donc plus des inconnues. L'idée de H86 vient des moyennes publiées par E46 et E30. La revue a lu ces valeurs avant d'écrire sa proposition et la liste des analyses. Elle a aussi lu l'exposition moyenne pendant les épisodes et les parts évitées, réelle et à exposition constante. Elle n'a calculé ni l'effet sans frais, ni les seuils de 15 et 20 %, ni la réconciliation, ni le placebo interne observé.
- **Ce que je savais moi-même en écrivant mes prédictions** : E46 avait publié que l'effet n'est positif que dans **10 épisodes sur 56**, donc que la médiane n'est pas positive. E40, sur 8 marchés, avait publié l'effet moyen pour les pics de 2008–2026 (−0,145) et pour toute la période (−0,093, IC par grappes [−0,149 ; −0,048]). Je n'ai lu ni la valeur de la médiane, ni les moyennes par marché. **Mes prédictions ne changent pas.**
- **Pas encore vu, ni par la revue (à ma connaissance) ni par moi** : l'effet sans frais, les seuils de 15 et 20 %, la réconciliation, le placebo interne.

## Antériorité (recherche du 23/12/2026)
Sept fiches. Aucun texte trouvé ne mesure l'effet du timing **à l'intérieur** des baisses datées, à exposition moyenne égale, contre un modèle nul. **Ce n'est pas une preuve de nouveauté** : les quatre articles les plus proches n'ont été lus qu'en résumé.

| Texte | Accès | Ce qu'il fait déjà | Ce qu'il ne fait pas, d'après ce que j'ai lu |
|---|---|---|---|
| [Girgin 2026](../fiches/2026_girgin_baisses-lentes.md) (SSRN) | résumé, et précisions de la revue n°5 | ciblage dans les baisses lentes et rapides, 2000–2025 ; six baisses de 15 % ou plus, treize autres ETF | exposition égale, modèle nul |
| [Lai 2026](../fiches/2026_lai_cout-ciblage.md) (SSRN) | résumé | **coût du ciblage** séparé en occasions manquées et frais | séparer niveau d'exposition et timing ; baisses datées ; modèle nul |
| [Imai 2026](../fiches/2026_imai_levier-vol.md) | résumé | ciblage contre levier constant de **même exposition moyenne** | analyse des baisses |
| [Xu 2026](../fiches/2026_xu_target-timing.md) (JPM) | résumé | décomposition en effets de timing, dont un négatif lié aux krachs | même mécanisme (sa cible varie) |
| [Rickenberg 2019](../fiches/2019_rickenberg_cible-cvar.md) | intégral, en partie | crise contre reprise, sur le DAX | exposition égale |
| [Dreyer et Hubrich 2019](../fiches/2019_dreyer_queue-vol-geree.md) | intégral, en partie | dit que réduire le risque en crise fait perdre des occasions | mesure de ce coût |
| [Moreira et Muir 2017](../fiches/2017_moreira_vol-geree.md) | intégral, en partie | **thèse opposée** : la stratégie sort au krach et rachète à temps | baisses datées |

À lire aussi : Bongaerts et al. 2020 et Harvey et al. 2018 (fiches existantes). Un billet de MSCI (2020, lu dans des extraits) montre par simulation qu'une limite de risque coûte dans une reprise en V.

## Données
- **Indices** (sur eux porte la décision) : 7 marchés, 1990-01-01 au 2026-12-16, les 56 épisodes d'E46.
- **Secteurs, à part, sans effet sur la décision** : 49 secteurs de K. French, **1990–2007 seulement**, épisodes d'E30 (tous, et propres). **L'après-2007 reste verrouillé.**
- Réserves non lues.

## Mesures
- **Effet du timing** (définition d'E46) = part évitée réelle − part évitée par une exposition constante, égale à l'exposition moyenne tenue **pendant l'épisode**. Négatif : les mouvements d'exposition ont coûté.
- **Effet sans frais** : la même chose, avec une part évitée réelle calculée sans les 10 pb par changement de position. Les nuls sont recalculés sans frais aussi.
- **Effet entre** = part évitée par l'exposition moyenne de l'épisode − part évitée par l'exposition moyenne de toute la période. Positif : le ciblage est moins investi pendant les baisses que d'habitude.
- **Nuls** : mêmes mondes GARCH et GJR qu'E46 (indices) et qu'E30 (secteurs), mêmes graines, 5 000 histoires chacun. **p du côté négatif** = part des histoires au niveau de l'observé ou en dessous.

## Analyses
- **a)** Effet moyen, médiane, 5e centile des deux nuls, p du côté négatif. IC à 95 % par grappes (descriptif).
- **b)** Même calcul sans frais.
- **c)** Baisses d'au moins 15 %, puis 20 % ; sans l'épisode le plus coûteux (retiré aussi dans chaque histoire simulée) ; par marché (indices). Avec leurs nuls.
- **d) Réconciliation avec E36.** E36 trouve un ciblage plutôt meilleur que ses placebos sur toute la période (+6,4 points de CDaR, non démontré), alors qu'E46 trouve un timing coûteux pendant les baisses. Les deux ne se contredisent pas si le gain vient du **niveau** d'exposition pendant les baisses :
  - *par épisode* : effet entre + effet du timing = écart avec l'exposition moyenne de toute la période, avec les nuls ;
  - *sur la CDaR d'E36* (7 marchés, 2008–2026) : ciblage réel, ciblage dont l'exposition est **figée à sa moyenne dans chaque épisode**, exposition constante. Réel − figé = mouvements à l'intérieur des baisses ; figé − constante = niveau pendant les baisses, et tout ce qui se passe en dehors. La somme est exacte. L'écart d'E36 face aux placebos est rappelé à côté ; il ne lui est pas égal, car un placebo garde les variations d'exposition.
  - Ces contrefactuels utilisent des dates connues après coup : ce ne sont pas des stratégies.
- **e)** Puissance au test final (ci-dessous, déjà calculée sur simulé).
- **f) Placebo interne (secondaire déclaré, sans effet sur la décision).** Dans chaque épisode, les positions sont décalées en cercle d'un nombre de jours tiré au hasard (1 à durée − 1). Les vrais rendements ne changent pas, et l'exposition moyenne non plus. Sans frais, 5 000 tirages, un décalage par épisode. p = part des moyennes au niveau de l'observé ou en dessous. Indices, et secteurs à part (tous, propres).
  - *Ce qu'il ajoute* : a) compare à des marchés simulés ; f) garde les vrais rendements et ne casse que le calendrier des positions.
  - *Lecture fixée d'avance* : p < 5 %, « le calendrier précis des positions a coûté plus que les mêmes positions décalées » ; sinon, « le coût observé ne se distingue pas d'un calendrier décalé ». Aucune des deux phrases ne change la décision.

## Critère de décision (fixé à l'avance, sur les 56 épisodes des indices)
- **H86 est portée au test final** si l'effet **moyen** est sous le 5e centile des deux nuls **et** si l'effet moyen **sans frais** l'est aussi.
- **H86 est abandonnée** sinon.
- La médiane, c), d), f) et les secteurs ne changent pas la décision : ils sont rapportés, favorables ou non.
- H84 garde sa place en tête du test final (D15). « Portée au test final » ne fait pas de H86 un résultat : le papier ne la présentera pas comme établie.

## Puissance au test final (simulé, `python -m experiences.e48_timing_moyen puissance`, `e48_puissance.csv`)
1 000 histoires par nul, aux longueurs des réserves, paramètres d'entraînement (S&P 500 pour les réserves américaines, DAX pour le CAC 40, comme dans E45). **Aucune réserve n'est lue.** La moyenne des histoires est placée sur l'effet voulu ; seuil = le plus bas des deux 5es centiles ; la plus faible puissance des deux mondes est retenue.

| Fenêtre | Épisodes simulés (médiane) | Seuil | −0,10 (× 1 / × 1,5) | −0,075 (× 1 / × 1,5) | −0,05 (× 1 / × 1,5) |
|---|---|---|---|---|---|
| **US 1885–1984** (fenêtre d'H84) | 22 | −0,061 | **91 % / 81 %** | **69 % / 62 %** | **32 % / 37 %** |
| US 1926–1984 | 13 | −0,078 | 72 % / 65 % | 46 % / 47 % | 17 % / 27 % |
| US 1885–1925 | 9 | −0,087 | 62 % / 59 % | 37 % / 43 % | 14 % / 24 % |
| CAC 2008–2026 | 4 | −0,100 | 51 % / 51 % | 32 % / 38 % | 17 % / 27 % |
| Les trois réserves | 26 | −0,054 | 96 % / 88 % | 80 % / 72 % | 42 % / 45 % |

- **Sous 50 %, une dispersion plus forte augmente la puissance** : c'est mécanique (l'effet est au-dessus du seuil), pas une bonne nouvelle.
- **Règle v2** (effet d'E46 divisé par deux, soit −0,05, dispersion × 1,5) : **37 %** sur US 1885–1984, 45 % sur les trois réserves, sous les 80 % exigés. **Au test final, H86 serait une estimation, pas un test confirmatoire.** Le test ne verrait bien qu'un effet proche de −0,10, celui d'E46, sans doute surestimé.
- **Épisodes simulés contre dates publiées** : Maheu, McCurdy et Song datent 31 baisses sur 1885–1984 (NP-35), sans filtre de 10 %. La simulation en garde 22 à 23.
- La fenêtre de H86 au test final n'est pas choisie ici : ce sera à écrire dans le préenregistrement final.

## Placebo interne : fausses alertes (simulé, `python -m experiences.e48_timing_moyen fausses_alertes`, `e48_fausses_alertes.csv`)
1 000 histoires par monde, paramètres d'entraînement, **chocs communs aux marchés**. Aucun épisode observé n'est lu. Part des histoires où p < 5 % :

| Épisodes | GARCH | GJR |
|---|---|---|
| Indices | 0,0 % | 3,5 % |
| Secteurs, propres | 0,0 % | 4,5 % |
| Secteurs, tous | 0,0 % | 4,1 % |

- **La condition est tenue** (5 % ou moins). Erreur d'échantillonnage : environ ± 1,3 point.
- **Pourquoi si peu sous GARCH** : le vrai calendrier y protège un peu mieux que le calendrier décalé (+0,05 contre +0,01), donc le test est prudent du côté négatif.

## Variantes et nombre d'essais
Aucune position nouvelle : **0 essai** (compteur 150, reste 50). Tests : **+1** (H86), 29 → 30.

## Prédiction

| Issue | Moi |
|---|---|
| a) sous les deux 5es centiles | 98 % |
| b) sans frais, sous les deux | 95 % |
| **H86 portée au test final** | **95 %** |
| Médiane sous les deux | 85 % |
| Baisses d'au moins 20 % : moyenne sous les deux | 85 % |
| Les sept marchés négatifs | 45 % |
| d) effet entre positif ; sur la CDaR, mouvements intérieurs négatifs en moyenne | 85 % ; 75 % |

**Placebo interne** (prédiction ajoutée le 23/12/2026 avec ce secondaire ; les lignes du tableau n'ont pas bougé) : p < 5 % sur les indices, 90 % ; sur les secteurs propres, 90 %.

Ces chiffres sont hauts parce que la réponse est presque connue, pas parce que la preuve est forte. **Prédiction de Victor** : *à écrire avant le lancement, s'il le souhaite.*

## Garde-fous (tolérance 1e-9)
1. Effet moyen des indices = E46 ; effet moyen des secteurs propres = E30.
2. Moyennes des quatre nuls = celles publiées par E46 et E30 (mêmes mondes simulés).
3. CDaR du ciblage de chaque marché = E36.
4. Effet sans décalage du placebo interne = effet moyen sans frais.

Si l'un échoue : arrêt et avenant écrit.

## Tests écrits avant le lancement (`tests/test_e48_timing_moyen.py`)
- **Test du test** : dans un monde où chaque choc est suivi de hausses, l'effet est nettement plus négatif que si les **mêmes jours** sont remis au hasard (3 graines).
- Effets sans frais et entre recalculés à la main ; leur somme redonne l'écart avec l'exposition de toute la période.
- Réconciliation additive, et mouvements intérieurs nuls si l'exposition ne bouge pas dans l'épisode.
- **Placebo interne** : décalages recalculés à la main ; p = 1 si l'exposition ne bouge pas ; p < 5 % quand chaque choc est suivi de hausses ; au plus 5 % de fausses alertes en mondes GARCH et GJR (à l'erreur d'échantillonnage près) ; limite des sauts vérifiée.
- Décision qui exige les deux nuls, avec et sans frais ; p du côté négatif ; puissance aux extrêmes ; verrou.
- **Répétition générale** sur séries simulées : le lancement va au bout, puis s'arrête si un chiffre publié diffère. Les secteurs ne sont jamais demandés après 2007.
- **Troncature** : l'exposition vient du code d'E46, déjà testé. L'exposition moyenne de la période et la datation sont connues après coup, par définition : E48 décrit, il ne décide rien en temps réel.

Durée prévue : environ 20 minutes.

## Risques et biais connus
- **Hypothèse née des données** : l'effet est probablement surestimé. Seules les réserves peuvent la confirmer.
- **Baisses choisies après coup** : dater du pic au creux sélectionne des chemins. Les nuls subissent la même datation, ce qui corrige ce biais **si** leurs baisses ressemblent aux vraies.
- **Ce que les nuls n'ont pas** : GARCH et GJR n'ont ni rebonds groupés après les chocs, ni retour à la moyenne. Passer sous les nuls dit que quelque chose de cet ordre existe, pas quoi.
- **Exposition constante approchée** : la formule (1 + perte)^w ignore un petit terme de volatilité, présent aussi dans les nuls.
- **Placebo interne, épisodes simultanés** : ils sont décalés séparément, comme s'ils étaient indépendants. Le p est donc sans doute trop petit sur les secteurs (49 séries, mêmes crises), et un peu sur les indices. Dans les mondes simulés à chocs communs, cela ne fait pas dépasser 5 %, mais de vraies crises peuvent être plus synchrones.
- **Placebo interne, sauts isolés** : un choc ne tombe jamais dans son propre sillage, alors qu'un calendrier décalé peut l'y placer. Dans un monde artificiel à chocs rares et indépendants, sans rebond ni volatilité groupée, le placebo donne environ **27 % de fausses alertes** (54 histoires sur 197). Un p sous 5 % ne prouve donc pas des rebonds après les chocs.
- **Secteurs et indices partagent des crises** (E30 : 49 % des creux propres sont proches d'un creux d'E46). Les secteurs ne sont pas une confirmation indépendante.
- **Portée économique** : un timing coûteux pendant les baisses ne rend pas le ciblage inutile. Il peut rester gagnant par son niveau d'exposition ; c'est l'objet de d).

## Résultat
*Lancé le 23/12/2026 après validation et push du protocole (`25a3fb5`), avec `python -m experiences.e48_timing_moyen` (19 min) ; sorties `resultats/experiences/e48_verdict.csv`, `e48_nuls.csv`, `e48_reconciliation.csv`, `e48_placebo_interne.csv`, `e48_episodes.csv`. Les quatre garde-fous sont passés.*

**Décision : H86 est portée au test final.** Ce n'est **pas une démonstration** : l'hypothèse est née de ces données, et la réponse à a) était presque connue. Au test final, ce sera une estimation (règle v2 non atteinte).

### d) Réconciliation avec E36
**Par épisode** (56 baisses des indices, 1990–2026, moyennes) :

| | Observé | Moyenne GARCH / GJR | 5es centiles GARCH / GJR | Part des histoires au niveau de l'observé ou en dessous |
|---|---|---|---|---|
| Effet entre (exposition plus basse pendant la baisse) | **+0,094** | +0,045 / +0,065 | +0,024 / +0,043 | 99,9 % / 97,1 % |
| Effet du timing (mouvements à l'intérieur) | **−0,099** | +0,029 / −0,001 | +0,003 / −0,029 | 0,02 % / 0,02 % |
| **Somme** : écart avec l'exposition moyenne de toute la période | **−0,005** | +0,075 / +0,064 | +0,041 / +0,028 | 0,02 % / 0,06 % |

- **Les deux effets s'annulent.** Le ciblage est investi à 75 % en moyenne pendant ces baisses, contre 86 % sur toute la période. Il évite 11 % de la perte. Ces 75 % tenus constants en éviteraient 21 % ; les 86 % tenus constants, 12 %.
- **Par marché** (moyennes, sans nul, descriptif) :

| Marché | Épisodes | Entre | Timing | Somme |
|---|---|---|---|---|
| S&P 500 | 4 | +0,208 | −0,055 | +0,152 |
| DAX | 9 | +0,099 | −0,043 | +0,055 |
| Nikkei 225 | 10 | +0,018 | −0,183 | **−0,165** |
| FTSE 100 | 7 | +0,102 | −0,088 | +0,014 |
| Hang Seng | 10 | +0,064 | −0,090 | −0,026 |
| TSX | 8 | +0,140 | −0,067 | +0,073 |
| SMI | 8 | +0,115 | −0,132 | −0,017 |

**Sur la CDaR d'E36** (2008–2026, points de pourcentage, positif = mieux) :

| Marché | Mouvements à l'intérieur (réel − figé) | Niveau pendant les baisses, et tout le dehors (figé − constante) | Total (réel − constante) | *Rappel E36 : contre placebos* |
|---|---|---|---|---|
| S&P 500 | **+1,8** | +11,6 | +13,4 | *+15,8* |
| DAX | −2,8 | +7,0 | +4,2 | *+5,6* |
| Nikkei 225 | −6,6 | +7,6 | +1,0 | *+3,2* |
| FTSE 100 | −3,6 | +7,8 | +4,2 | *+6,6* |
| Hang Seng | −5,3 | **−3,9** | −9,3 | *−6,3* |
| TSX | −4,0 | +14,8 | +10,8 | *+12,9* |
| SMI | −4,7 | +10,8 | +6,1 | *+7,6* |
| **Moyenne** | **−3,6** | **+8,0** | **+4,3** | *+6,5* |

- **E36 et E46 ne se contredisent pas.** L'avantage de CDaR vient du niveau d'exposition et de ce qui se passe hors des baisses (+8,0). Les mouvements à l'intérieur des baisses en reprennent près de la moitié (−3,6).
- **Exceptions** : sur le S&P 500, les mouvements intérieurs aident ; sur le Hang Seng, tout est défavorable.
- **Prudence** : cette décomposition de la CDaR n'a ni IC ni nul, et l'avantage d'E36 n'était pas démontré. Les deux tableaux ne couvrent pas la même période et ne pèsent pas les épisodes de la même façon.

### a) et b) Effet moyen, avec et sans frais (décision)

| Indices, 56 épisodes | Observé | 5e centile GARCH | 5e centile GJR | p GARCH | p GJR |
|---|---|---|---|---|---|
| **Avec frais** | **−0,099** | +0,003 | −0,029 | 0,0002 | 0,0002 |
| **Sans frais** | **−0,082** | +0,021 | −0,011 | 0,0002 | 0,0002 |

- 0,0002 est le plus petit p possible : aucune des 5 000 histoires n'atteint l'observé, pour aucun des deux nuls.
- IC à 95 % par grappes (descriptif, 21 grappes) : [−0,159 ; −0,052].
- **Les frais n'expliquent que 17 % de l'effet** (0,017 sur 0,099).

### f) Placebo interne

| Épisodes | Observé, sans frais | Moyenne des décalages | 5e centile | p |
|---|---|---|---|---|
| Indices | −0,082 | +0,015 | −0,016 | 0,0002 |
| Secteurs, tous | −0,067 | +0,016 | +0,002 | 0,0002 |
| Secteurs, propres | −0,060 | +0,014 | −0,001 | 0,0002 |

**Lecture fixée d'avance** : « le calendrier précis des positions a coûté plus que les mêmes positions décalées ». Limites déjà écrites : épisodes simultanés décalés séparément, et fausses alertes si les chocs sont isolés. Ce p ne prouve pas que des rebonds suivent les chocs.

### c) Médiane, seuils, épisode le plus coûteux, marchés

| Indices | Observé | 5e centile GARCH / GJR | p GARCH / GJR |
|---|---|---|---|
| Médiane (sans frais : −0,050) | −0,064 | −0,002 / −0,027 | 0,0002 / 0,0002 |
| Baisses d'au moins 15 % (49 épisodes) | −0,086 | +0,009 / −0,022 | 0,0002 / 0,0002 |
| Baisses d'au moins 20 % (39 épisodes) | −0,067 | +0,016 / −0,014 | 0,0002 / 0,0002 |
| Sans l'épisode le plus coûteux | −0,087 | +0,009 / −0,023 | 0,0002 / 0,0002 |
| Nikkei 225 | −0,183 | −0,003 / −0,046 | 0,0002 / 0,0002 |
| SMI | −0,132 | −0,036 / −0,078 | 0,0006 / 0,006 |
| Hang Seng | −0,090 | −0,021 / −0,051 | 0,001 / 0,007 |
| FTSE 100 | −0,088 | −0,027 / −0,075 | 0,0004 / 0,024 |
| TSX | −0,067 | −0,056 / −0,077 | 0,032 / **0,076** |
| S&P 500 | −0,055 | −0,047 / −0,087 | 0,033 / **0,171** |
| DAX | −0,043 | −0,033 / −0,067 | 0,027 / **0,159** |

- **Les sept marchés sont négatifs**, mais trois (S&P 500, DAX, TSX) ne passent pas sous le nul GJR pris seuls. Le Nikkei pèse le plus. Pas de correction pour sept lectures.
- **L'effet est plus faible dans les baisses plus profondes** : −0,099, puis −0,086, puis −0,067.

### Secteurs, 1990–2007 (à part, sans effet sur la décision)

| | Tous (164 épisodes) | 5es centiles GARCH / GJR | Propres (141 épisodes) | 5es centiles GARCH / GJR |
|---|---|---|---|---|
| Effet moyen | −0,082 | +0,007 / −0,015 | −0,076 | +0,005 / −0,019 |
| Sans frais | −0,067 | +0,023 / +0,000 | −0,060 | +0,021 / −0,002 |
| Médiane | −0,062 | +0,000 / −0,013 | −0,058 | −0,001 / −0,015 |
| Baisses d'au moins 15 % | −0,086 | +0,011 / −0,010 | −0,081 | +0,010 / −0,013 |
| Baisses d'au moins 20 % | −0,084 | +0,016 / −0,004 | −0,080 | +0,015 / −0,006 |
| Sans le plus coûteux | −0,080 | +0,009 / −0,013 | −0,074 | +0,008 / −0,015 |
| Effet entre | +0,060 | +0,024 / +0,037 | +0,040 | +0,018 / +0,029 |
| Entre + timing | −0,022 | +0,042 / +0,033 | −0,036 | +0,037 / +0,024 |

- Tous les p sont à 0,0002, sauf ceux de l'effet entre (0,79 et 0,51 ; 0,42 et 0,18), qui est ordinaire sous les nuls.
- Même signe et même ordre de grandeur que sur les indices. Ce **n'est pas une confirmation indépendante** : l'hypothèse vient aussi de là, et les crises sont partagées.

### Bilan
- **Ce que cela veut dire** : sur ces données, le ciblage réduit bien l'exposition pendant les baisses, mais au mauvais moment à l'intérieur. En moyenne, il n'y protège pas plus que sa propre exposition moyenne tenue constante. Ni les frais, ni un épisode, ni GARCH ou GJR ne suffisent à l'expliquer.
- **Ce que cela ne veut pas dire** : ni que H86 est démontrée, ni que le ciblage est inutile (CDaR : +4,3 points contre une exposition constante, non testé ici), ni que le mécanisme est connu.
- **Prédictions** : toutes les issues annoncées se sont produites, y compris les sept marchés négatifs (45 %). C'était attendu, puisque la réponse principale était presque connue. Victor n'a pas écrit de prédiction.
- **Contrôle** : valeurs observées, réconciliation et placebo interne refaits par un second calcul (mêmes valeurs ; placebo avec une autre graine). Les nuls n'ont pas été refaits ; leurs moyennes redonnent celles d'E46 et d'E30.
- **Essais** : 0 (compteur 150) ; tests : 29 → 30.

## Écarts au protocole
Aucun. Le tableau par marché de la réconciliation par épisode a été ajouté à la demande de Victor, à partir de `e48_episodes.csv` : il est descriptif.
- **Erratum du 23/12/2026** : la moyenne des chocs simulés n'était pas recentrée. Effet mesuré sur les nuls des sept indices (simulé, 1 500 histoires) : 0,003 au plus sur les moyennes, 0,007 au plus sur les 5es centiles, qui seraient plus bas. Verdict inchangé (−0,099 contre −0,034 ; −0,082 contre −0,017 sans frais) ; pas de recalcul.
- **Renvoi du 23/12/2026** : recalibré avec le simulateur corrigé dans [E45c](E45c_simulateur_final.md) (puissance au test final). Le tableau de puissance ci-dessus reste celui de l'ancien simulateur. Ordre changé par D18 : H86 en tête, H84 en secondaire.

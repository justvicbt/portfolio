# Brouillon du préenregistrement OSF du test final

> **Brouillon du 23/12/2026. RIEN N'EST DÉPOSÉ.** Il suit le modèle « Secondary Data Preregistration » de l'OSF (questions lues le 23/12/2026 dans une [copie non officielle](https://docs.google.com/document/d/1p6UE2b0D0ON4XEccOCOU1pdaCTiyGLOfP-g-8Ayxylk/), à comparer au formulaire en ligne). Version anglaise : fichier `osf_draft_en.md`. En cas d'écart, le texte français compte jusqu'au dépôt. **Après le dépôt, seul le texte déposé sur l'OSF fait foi.**

## Métadonnées
- **Titre** : Le ciblage de volatilité bouge-t-il au mauvais moment pendant les baisses ? Test sur la bourse américaine, 1885–1984
- **Contributeur** : Victor Bessaguet, chercheur indépendant. Code, rédaction et relecture assistés par deux IA ; relecture humaine par l'auteur ; aucune relecture humaine externe à ce jour. Décisions et protocoles validés par l'auteur.
- **Licence du texte** : CC BY 4.0. **Mots-clés** : ciblage de volatilité, baisses, timing, exposition constante.

## Questions de recherche
1. Pendant les baisses datées d'au moins 10 %, les mouvements d'exposition du ciblage de volatilité protègent-ils moins qu'une exposition constante de même moyenne ?
2. Cet effet dépend-il de la vitesse de la baisse ?

## Hypothèses (directionnelles)
- **H86, principale (D18)** : l'effet moyen du timing est négatif, et sous le 5e centile de nuls GARCH et GJR. *Origine : née sur sept indices (E46, E48), répliquée mais pas démontrée sur huit autres (E49).*
- **H84, secondaire** : l'effet du timing croît avec la vitesse de la baisse, au-dessus du 95e centile des deux nuls. *Origine : E46 ; non répliquée sur 49 secteurs (E30).*
- **H49, descriptive** : écart de CDaR à 95 % entre le ciblage et le buy & hold, sur chacune des deux fenêtres américaines. Intervalle donné, **aucun verdict**.

**Hypothèses retirées avant toute lecture de la réserve : non testées, pas réfutées.**

| Hypothèse | Ce qu'elle disait | Raison du retrait |
|---|---|---|
| H49 étendue v2 | ciblage contre buy & hold sur 1885–1925, avec cash et variantes | hors de la question ; la fenêtre reste décrite par H49 |
| H55 v2 | un filtre de tendance réduit la CDaR | puissance trop faible : l'intervalle n'exclut zéro que dans 5 % des histoires au plus (E45) |
| H65 v2 | une loi prédit la protection par épisode | puissance trop faible : il faudrait une corrélation d'environ 0,68 (NP-35) ; hors de la question |
| H73 | l'écart de CDaR du CAC 40 tombe dans un intervalle prédit | hors de la question |
| H78 | l'écart de CDaR de 1926–1984 tombe dans un intervalle tiré de la littérature | hors de la question |

**Ordre décidé avant toute lecture de la réserve** (D18, 23/12/2026) : H86 passe devant H84 parce que H84 n'a pas été répliquée (E30), que la marge d'E46 est plus mince depuis son erratum, et qu'E49 a répliqué H86.

## Données
| Données | Rôle | Accès | Téléchargées le | Empreinte SHA-256 |
|---|---|---|---|---|
| Schwert (1990), rendements quotidiens, 17/02/1885 au 31/12/1925, 12 155 jours | principal | page de l'auteur ; usage privé, pas de redistribution | 21/12/2026 | `34841bb769160902e088b3cfe4ed34704cd1190db2811024f8f01fce03f71289` |
| Kenneth French, marché américain quotidien, 01/07/1926 au 31/12/1984, 15 821 jours | principal | public, usage académique, pas de redistribution | 19/12/2026 | `22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa` |
| CAC 40, mars 1990 au 16/12/2026 (creux après 2007), Yahoo Finance | secondaire | public | 19/12/2026 | `1160f19e2e16f5f46208fbe1c6137d6e1b654947b544c10e5cbba1f52b2dce06` |

- **État** : téléchargées et figées. Seule la structure a été lue (dates, nombre de lignes, champs vides). **Aucun rendement n'a été calculé.** Janvier à juin 1926 n'est pas couvert.
- **Contrôle de format, le 24/12/2026** : le texte brut des trois fichiers a été comparé à un motif attendu (nombre de lignes et de champs, en-têtes, forme des nombres, partie entière nulle chez Schwert). Aucune valeur n'a été convertie ni affichée ; le programme a seulement répondu « conforme » aux neuf contrôles. Il sera refait au lancement, avant la lecture.
- **Collecte** : Dow Jones composite puis S&P composite chez Schwert (dividendes estimés à partir du mensuel) ; indice pondéré par la capitalisation chez French, dividendes compris.
- **Données manquantes** : aucune cellule vide. Bourse fermée du 30/07 au 12/12/1914 (135 jours) : **aucune interpolation**. Le rendement de la réouverture compte pour une séance, avec la position fixée avant la fermeture.
- **Valeurs extrêmes** : aucune n'est retirée. Les samedis comptent comme des séances.

## Variables
- **Exposition** : min(1 ; σ*/σ̂), σ̂ = volatilité exponentielle (span 20), appliquée au rendement de t + 2, 10 pb par unité de changement. σ* = médiane 1990–2007 du S&P 500, inchangée (D19) : **12,68 % par an** (0,126762). Pour le CAC 40, sa propre médiane 1990–2007, qui ne sera connue qu'à la lecture. **Cash à 0 %**, comme dans E46 à E49.
- **Annualisation** : la volatilité est annualisée avec **252 séances par an**, comme dans E46 à E49. La réserve en compte davantage, à cause des samedis : environ 297 par an sur 1885–1925 et 270 sur 1926–1984. La volatilité annuelle y est donc sous-estimée d'environ 8 % et 3 %, et l'exposition un peu plus haute qu'avec le bon nombre de séances. Les nuls ont le même calendrier et le même calcul.
- **Épisode** : baisse datée par Pagan et Sossounov, perte d'au moins 10 %, dans chaque fenêtre américaine séparément. **CAC 40 : daté sur la série entière depuis 1990, seuls les creux après 2007 sont gardés**, pour ne pas perdre la crise de 2008, dont le pic est en 2007.
- **Effet du timing** = part de la perte évitée − part évitée par une exposition constante, égale à la moyenne tenue pendant l'épisode. Avec et sans frais.
- **Écart avec l'exposition moyenne de toute la période** ; **vitesse** = perte par mois de 21 séances.
- **Unité d'analyse** : l'épisode. Nombre attendu : 17 à 21 sur US 1885–1984 (simulé) ; 31 baisses sans filtre de perte d'après des dates publiées. Environ 4 sur le CAC 40.

## Connaissance préalable des données
**Travaux de l'auteur sur ces données** : aucun.

**Ce que l'auteur et le projet savent déjà**
- **Dates des baisses** : les pics et creux mensuels de 1885–2010 publiés par Maheu, McCurdy et Song (2010, tableau 2) ont été recopiés dans le code pour calculer la puissance. Le nombre et les dates approximatives des baisses sont donc connus.
- **Exploration ailleurs** : l'effet a été mesuré sur quinze indices, 1990–2026 (−0,099, puis −0,069), et sur 49 secteurs, 1990–2007 (−0,08).
- **Le CAC 40 n'est pas indépendant** : l'AEX et l'IBEX 35, dans E49, partagent ses crises et quelques sociétés.
- **Prédictions** : voir plus bas.

**Ce que les deux IA savent déjà**
- **L'assistant** a écrit le code et proposé des analyses. Ses données d'apprentissage contiennent l'histoire boursière américaine.
- **La revue n°5** est aussi une IA. Elle a proposé des analyses et connaît également l'histoire boursière américaine. **Elle n'a eu accès à aucun fichier de réserve.** Ce qui suit vaut pour les deux.

Écrit par l'assistant de mémoire, sans vérification ni consultation des fichiers :
- **1929–1932** : sommet début septembre 1929 ; chutes d'environ 13 % et 12 % les 28 et 29 octobre ; remontée de près de moitié jusqu'en avril 1930 ; puis baisse jusqu'à l'été 1932, soit près de −90 % sur le Dow Jones ; volatilité très forte, et rebonds violents pendant la baisse (dont l'été 1932 et mars 1933).
- **Autres baisses** : paniques de 1893 et 1907, fermeture de 1914, 1919–1921, 1937–1938, 1973–1974.
- **Conséquence probable** : des rebonds violents pendant que la volatilité est haute, donc l'exposition basse, **favorisent H86**. On ne peut pas exclure que cette connaissance ait influencé leurs propositions.
- **L'effet lui-même n'est pas connu** : aucune mesure du timing à l'intérieur de ces baisses n'a été trouvée dans la littérature lue.

**A priori contraire à H86** : Moreira et Muir (2017, *Journal of Finance*) étudient le marché américain depuis 1926, donc une partie de la réserve. Ils soutiennent que la stratégie réduit le risque au krach et rachète quand la volatilité retombe, en captant une grande partie du rendement attendu. Ils écrivent qu'elle a bien fonctionné pendant plusieurs crises, dont la Grande Dépression. Leur mesure n'est pas la nôtre (Sharpe et alpha mensuels, pas de baisses datées), mais leur conclusion va dans l'autre sens.

**Études lues dont les données recoupent la réserve ou le CAC 40** (toutes les fiches du projet ont été revues le 24/12/2026 ; « contraire » = plutôt contre H86) :

| Étude | Données et période | Ce qui a été lu | Résultat | Sens pour H86 |
|---|---|---|---|---|
| **Moreira et Muir 2017** | marché américain (French), mensuel et variance quotidienne, 1926–2015 ; sous-périodes 1926–1955 et 1956–1985 | version de travail, en partie | alpha positif sur le marché ; portefeuilles de facteurs : alphas positifs dans chaque sous-période, plus faibles sur 1956–1985 ; moins de risque en récession | **contraire** |
| **Harvey et al. 2018** | actions américaines, quotidien French depuis juillet 1926 (**même source que la fenêtre 1926–1984**), statistiques 1927–2017 | texte de l'auteur, en partie ; suppléments en ligne non lus | Sharpe de 0,40 à 0,48–0,51 ; pertes extrêmes mensuelles plus faibles ; perte maximale plus faible, affirmé sans chiffre dans le texte ; détail dans un supplément non lu | plutôt contraire ; exposition moyenne non égale (plus haute avec le ciblage) |
| **Dreyer et Hubrich 2019** | actions américaines, quotidien, données depuis 1926, résultats 1929–2018 | texte en ligne, en partie ; annexes non lues | Sharpe meilleur de 20 à 30 % jusqu'à un trimestre de détention ; queues réduites ; des occasions perdues en réduisant le risque pendant les crises, sans mesure | plutôt contraire ; reconnaît un coût |
| **Rickenberg 2019** | marché américain (French), novembre 1929 à 2018, en annexe ; DAX sinon | texte intégral, en partie | stratégies alternant cible de volatilité et cible de CVaR : rendement proche du marché, volatilité et perte maximale nettement plus basses | plutôt contraire ; exposition moyenne non égale |
| **Cederburg et al. 2020** | marché américain (French), août 1926 à 2016, parmi 103 stratégies | texte intégral, en partie | marché : Sharpe de 0,42 à 0,51 sur tout l'échantillon (p = 0,30), mais 0,42 contre 0,46 en temps réel (marché avec et sans version gérée) | mitigé ; ne mesure pas les baisses |
| **Wang et Yan 2021** | marché américain (French), août 1926 à 2018, parmi 103 stratégies | texte intégral, en partie | alpha positif du ciblage sur le marché | plutôt contraire ; ne mesure pas les baisses |
| **Xu 2024** (document de travail lié à l'article de 2026) | marché américain (French), juillet 1926 à 2020 | texte intégral, en partie | la stratégie simple subit une forte baisse au début des années 1940 ; gains finaux proches du marché | mitigé ; autre mécanisme (cible variable) |
| **Bongaerts et al. 2020** | futures ou indices de 10 marchés, dont **France** et États-Unis, quotidien 1972–2019, stratégies 1982–2019 | texte intégral, en partie | ciblage classique : perte maximale réduite de 3,6 points en France et 7,0 aux États-Unis ; Sharpe inchangé en France | plutôt contraire ; exposition moyenne non égale |
| **Liu, Tang et Zhou 2019** | marché américain, **période non vérifiée** | résumé seulement | pertes maximales de 68 à 93 % une fois le biais corrigé ; ne bat le marché que pendant la crise financière | plutôt favorable ; ne mesure pas le timing |
| **Kaminski et Lo 2014** | actions américaines, mensuel, 1950–2004, et 1926–2004 pour un modèle à régimes | version de travail de 2007, en partie | des règles d'arrêt, pas de ciblage | neutre |
| **Shu et al. 2024** | S&P 500 et deux autres indices, 1970–2023, test 1990–2023 | prépublication | un détecteur de régimes, pas de ciblage | neutre |
| **Dao et al. 2016** | futures S&P 500, 1983–2015 | texte lu par un agent | suivi de tendance ; deux ans de recoupement | neutre |
| **Chen 2026** | S&P 500 depuis 1950 et **CAC 40**, quotidien | texte lu en partie, par un agent | durée des baisses et des reprises, pas de ciblage | neutre |
| **Pagan et Sossounov 2003** | États-Unis, mensuel, 1835–1997 | texte intégral | méthode de datation ; durée et ampleur des baisses | neutre ; fournit la datation |
| **Maheu, McCurdy et Song 2010** | États-Unis, 1885–2010 | version de travail | dates des pics et des creux | neutre ; dates connues |

- **Recoupement impossible à vérifier** (période ou marchés non lus) : Kim, Tse et Wald 2016 ; Imai 2026 ; Lai 2026 ; Kurth et al. 2026 ; les treize ETF de Girgin 2026.
- **Des résultats globaux du ciblage sur 1926–1984 sont donc connus. Aucune étude lue ne mesure l'effet du timing à l'intérieur des baisses, à exposition moyenne égale. Aucune étude du ciblage lue ne porte sur 1885–1925** : toutes celles dont la période est connue commencent en 1926 ou après. La période n'a pas pu être vérifiée pour les quatre études lues sur résumé (Liu, Kim, Imai, Lai).

## Analyses
**Nuls** : GARCH(1,1) et GJR ajustés sur les rendements logarithmiques, chocs recentrés, retour aux rendements simples ([E45c](https://github.com/justvicbt/portfolio/blob/359cf810a753c1f85fa10eb5c3f56cc55acdd153/projets/regimes/docs/protocoles/E45c_simulateur_final.md)) ; 5 000 histoires chacun, même datation, même stratégie, aux longueurs réelles.
- **Période d'ajustement (D19, décidée le 23/12/2026)** : chaque fenêtre de la réserve, au lancement, par le même code ; paramètres 1990–2007 en secondaire. Sur simulé, cette option garde 5,5 % de fausses alertes dans un monde calme comme dans un monde agité ; l'autre tombe à 1,5 % dans un monde agité et y perd jusqu'à 23 points de puissance. L'ajustement lit les rendements de la réserve, jamais l'effet du timing.
- **CAC 40** : nuls ajustés sur toute la série datée (1990–2026), simulés, datés et triés comme l'observé ; paramètres 1990–2007 en secondaire.

**H86, règle de décision**, celle d'E49, sur US 1885–1984 :

| Verdict | Condition |
|---|---|
| **« Soutenue par la réserve »** | effet moyen négatif et sous le 5e centile des deux nuls, avec et sans frais, **et** intervalle entièrement sous zéro |
| **« En partie soutenue : un coût n'est pas établi »** | la même règle, sans l'intervalle |
| **« Contredite »** | effet moyen positif **et** intervalle entièrement au-dessus de zéro |
| **« Non soutenue »** | sinon. *Avec 27 % de puissance à −0,05, ce résultat ne réfute pas H86.* |

**Secondaires de H86 (D18), avec leurs nuls, sans effet sur le verdict** : écart avec l'exposition moyenne de toute la période ; pertes de 10 à 20, 20 à 35 et plus de 35 % ; CAC 40. *Les tranches ont déjà été vues sur les quinze indices : −15, +1 et +12 points, puis −17, −1 et +11.*

**H84** : corrélation de Spearman entre vitesse et effet du timing, au-dessus du 95e centile des deux nuls ; intervalle de Fisher. Le verdict de H86 n'en dépend pas.

**Taille d'effet** : E49 donne −0,069 ; plus petit effet d'intérêt −0,05.

**Intervalles et puissance** (simulé, [E45c](https://github.com/justvicbt/portfolio/blob/359cf810a753c1f85fa10eb5c3f56cc55acdd153/projets/regimes/docs/protocoles/E45c_simulateur_final.md)) :

| | Intervalle | Puissance, dispersion × 1 (× 1,5) |
|---|---|---|
| H86, US 1885–1984, la règle | — | 88 % (80 %) à −0,10 ; 63 % (58 %) à −0,075 ; 27 % (34 %) à −0,05 |
| H86, US 1885–1984, « soutenue » | percentile ×1 (après un premier échec au contrôle, puis un avenant sur 4 000 histoires neuves) | 86 % (68 %) à −0,10 ; 62 % (46 %) à −0,075 ; 26 % (25 %) à −0,05 |
| H86, CAC 40, la règle | centré ×1,75 ; aucun sous 3 épisodes | 41 % (44 %) à −0,10 ; 13 % (23 %) à −0,05 |
| H84, US 1885–1984 | Fisher ×1 | 41 % (46 %) pour un lien de 0,50 ; 15 % (26 %) pour 0,35 |
| H49, par fenêtre | percentile ×1,25 sur 1926–1984 ; percentile ×1,5 sur 1885–1925 | sans verdict |

**H86 et H84 sont donc des estimations, pas des tests confirmatoires** : aucune n'atteint 80 % avec l'effet prudent.

**Critères d'inférence** : tests unilatéraux à 5 %, sans correction : une seule hypothèse principale, tout le reste est secondaire et dit comme tel.

**Problèmes prévus**
- **Fenêtre de moins de 3 épisodes** : elle n'est pas rapportée seule, l'analyse continue.
- **Ajustement GARCH ou GJR à sa borne** : gardé et signalé.
- **Erreur dans un secondaire** : signalée, sans arrêter le reste. Le résultat principal est enregistré avant tous les secondaires.
- **Panne technique** (coupure, mémoire) : reprise permise seulement avec le même commit, les mêmes empreintes et les mêmes graines, et notée dans le journal de lecture. **Toute autre relance demande un avenant écrit.**
- Avant la lecture, un garde-fou vérifie que le code redonne E48 à 1e-9.

**Robustesse, déclarée, sans effet sur le verdict** : frais × 2 et × 3 ; paramètres 1990–2007 ; chaque fenêtre seule ; sans l'épisode qui contient la fermeture de 1914 ; sans les épisodes dont le creux tombe entre octobre 1929 et décembre 1932.

**Exploratoire** : tout le reste, signalé comme tel. La réserve n'est lue qu'une fois.

**Prédictions pour H86**

| | Soutenue | En partie | Non soutenue | Contredite |
|---|---|---|---|---|
| Revue n°5 : IA, Claude (Anthropic), conversation séparée de l'assistant qui a écrit le code ; version non précisée | 40 % | 5 % | 52 % | 3 % |
| Assistant (IA), écrite après avoir lu celle de la revue | 42 % | 7 % | 49 % | 2 % |
| Victor | pas de prédiction | — | — | — |

Les deux prédictions d'IA ne sont pas indépendantes : même fournisseur, connaissances d'entraînement proches, et la seconde a été écrite après lecture de la première.

**Code**
- `experiences/e15_test_final.py`, verrouillé ([E15](https://github.com/justvicbt/portfolio/blob/359cf810a753c1f85fa10eb5c3f56cc55acdd153/projets/regimes/docs/protocoles/E15_test_final.md)). **Commit `63b5017`** (`63b50177d0d078ac04292cc38b5dfeb5b4a8dfdf`, dépôt public `justvicbt/portfolio`, dossier `projets/regimes`), le même que dans E15. Le code refuse de tourner s'il diffère de ce commit.
- **Première archive jointe, le code** : `osf_code_63b5017.zip`, 112 fichiers (code, tests, intervalles retenus), **sans aucune donnée de marché**. SHA-256 : `21c2970d3008471deda298a7929ea2bf01e8a7abeaf4e9ece30715523f26b14d`.
- **Seconde archive jointe, les protocoles et résultats cités** : `osf_protocoles_359cf81.zip`, 51 fichiers (E15, E30, E45, E45b, E45c, E46, E48, E49, NP-35, registre des hypothèses, règle d'univers d'E49), tirés du commit `359cf810a753c1f85fa10eb5c3f56cc55acdd153`, en français. Aucune série de prix ni de rendements : seulement des résultats calculés, dont les dates et pertes des baisses déjà étudiées. SHA-256 : `32c3dc3731c910397d610ca24003c00e9c4e26aa6e0c7e3b08a4391c33b494c8`.
- **Versions du Mac qui fera le lancement** (relevées le 24/12/2026) : **Python 3.14.10, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5**, macOS 27.3 (arm64). `requirements.txt` donne les mêmes versions de ces trois bibliothèques, testées avec Python 3.13 sous Linux.

## Avant le dépôt
1. Fait : l'auteur ne donne pas de prédiction ; la version de l'IA de la revue n°5 n'est pas précisée.
2. Relire le texte à déposer, découpé selon les questions du formulaire (`osf_deposit_en.md`), et le comparer au formulaire en ligne de l'OSF.
3. Vérifier que les versions de Python et des bibliothèques n'ont pas changé.
4. Dépôt par Victor, avec les deux archives. L'adresse du dépôt et sa validation, écrites dans E15, ouvrent le verrou.

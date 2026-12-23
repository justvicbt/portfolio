# Brouillon du préenregistrement OSF du test final

> **Brouillon du 23/12/2026. RIEN N'EST DÉPOSÉ.** Il suit le modèle « Secondary Data Preregistration » de l'OSF (questions lues le 23/12/2026 dans une [copie non officielle](https://docs.google.com/document/d/1p6UE2b0D0ON4XEccOCOU1pdaCTiyGLOfP-g-8Ayxylk/), à comparer au formulaire en ligne). **[OUVERT]** = à trancher avant le dépôt. Une version anglaise sera à écrire.

## Métadonnées
- **Titre** : Le ciblage de volatilité bouge-t-il au mauvais moment pendant les baisses ? Test sur la bourse américaine, 1885–1984
- **Contributeur** : Victor Bessaguet, chercheur indépendant. Code et rédaction assistés par une IA ; décisions et protocoles validés par l'auteur.
- **Licence** : **[OUVERT]**. **Mots-clés** : ciblage de volatilité, baisses, timing, exposition constante.

## Questions de recherche
1. Pendant les baisses datées d'au moins 10 %, les mouvements d'exposition du ciblage de volatilité protègent-ils moins qu'une exposition constante de même moyenne ?
2. Cet effet dépend-il de la vitesse de la baisse ?

## Hypothèses (directionnelles)
- **H86, principale (D18)** : l'effet moyen du timing est négatif, et sous le 5e centile de nuls GARCH et GJR. *Origine : née sur sept indices (E46, E48), répliquée mais pas démontrée sur huit autres (E49).*
- **H84, secondaire** : l'effet du timing croît avec la vitesse de la baisse, au-dessus du 95e centile des deux nuls. *Origine : E46 ; non répliquée sur 49 secteurs (E30).*
- **Autres hypothèses du même test final, à rattacher ensuite** : H49 et H49 étendue v2, H55 v2, H73, H78, H65 v2 **[OUVERT]**. Leur texte n'est pas écrit ici (NP-33, NP-48, NP-60).

**Ordre décidé avant toute lecture de la réserve** (D18, 23/12/2026) : H86 passe devant H84 parce que H84 n'a pas été répliquée (E30), que la marge d'E46 est plus mince depuis son erratum, et qu'E49 a répliqué H86.

## Données
| Données | Rôle | Accès | Téléchargées le | Empreinte SHA-256 |
|---|---|---|---|---|
| Schwert (1990), rendements quotidiens, 17/02/1885 au 31/12/1925, 12 155 jours | principal | page de l'auteur ; usage privé, pas de redistribution | 21/12/2026 | `34841bb7…f71289` |
| Kenneth French, marché américain quotidien, 01/07/1926 au 31/12/1984, 15 821 jours | principal | public, usage académique, pas de redistribution | 19/12/2026 | `22ddbe90…e0199fa` |
| CAC 40, 2008 au 16/12/2026, Yahoo Finance | secondaire | public | 19/12/2026 | `1160f19e…2dce06` |

- **État** : téléchargées et figées. Seule la structure a été lue (dates, nombre de lignes, champs vides). **Aucun rendement n'a été calculé.** Janvier à juin 1926 n'est pas couvert.
- **Collecte** : Dow Jones composite puis S&P composite chez Schwert (dividendes estimés à partir du mensuel) ; indice pondéré par la capitalisation chez French, dividendes compris.
- **Données manquantes** : aucune cellule vide. Bourse fermée du 30/07 au 12/12/1914 (135 jours) : traitement **[OUVERT]** (NP-48).
- **Valeurs extrêmes** : aucune n'est retirée. Les samedis comptent comme des séances.

## Variables
- **Exposition** : min(1 ; σ*/σ̂), σ̂ = volatilité exponentielle (span 20), appliquée au rendement de t + 2, 10 pb par unité de changement. σ* = médiane 1990–2007 du S&P 500, inchangée **[OUVERT : D19]**.
- **Épisode** : baisse datée par Pagan et Sossounov, perte d'au moins 10 %, dans chaque fenêtre séparément.
- **Effet du timing** = part de la perte évitée − part évitée par une exposition constante, égale à la moyenne tenue pendant l'épisode. Avec et sans frais.
- **Écart avec l'exposition moyenne de toute la période** ; **vitesse** = perte par mois de 21 séances.
- **Unité d'analyse** : l'épisode. Nombre attendu : 17 à 21 sur US 1885–1984 (simulé) ; 31 baisses sans filtre de perte d'après des dates publiées. Environ 4 sur le CAC 40.

## Connaissance préalable des données
**Travaux de l'auteur sur ces données** : aucun.

**Ce que l'auteur et le projet savent déjà**
- **Dates des baisses** : les pics et creux mensuels de 1885–2010 publiés par Maheu, McCurdy et Song (2010, tableau 2) ont été recopiés dans le code pour calculer la puissance. Le nombre et les dates approximatives des baisses sont donc connus.
- **Exploration ailleurs** : l'effet a été mesuré sur quinze indices, 1990–2026 (−0,099, puis −0,069), et sur 49 secteurs, 1990–2007 (−0,08).
- **Le CAC 40 n'est pas indépendant** : l'AEX et l'IBEX 35, dans E49, partagent ses crises et quelques sociétés.
- **Prédictions personnelles de l'auteur** : **[OUVERT]**, à écrire par Victor.

**Ce que l'assistant (IA) sait déjà.** Il a écrit le code et proposé des analyses. Ses données d'apprentissage contiennent l'histoire boursière américaine. De mémoire, sans vérification ni consultation des fichiers :
- **1929–1932** : sommet début septembre 1929 ; chutes d'environ 13 % et 12 % les 28 et 29 octobre ; remontée de près de moitié jusqu'en avril 1930 ; puis baisse jusqu'à l'été 1932, soit près de −90 % sur le Dow Jones ; volatilité très forte, et rebonds violents pendant la baisse (dont l'été 1932 et mars 1933).
- **Autres baisses** : paniques de 1893 et 1907, fermeture de 1914, 1919–1921, 1937–1938, 1973–1974.
- **Conséquence probable** : des rebonds violents pendant que la volatilité est haute, donc l'exposition basse, **favorisent H86**. L'assistant ne peut pas exclure que cette connaissance ait influencé ses propositions.
- **Il ne connaît pas l'effet lui-même** : aucune mesure du timing à l'intérieur de ces baisses n'a été trouvée dans la littérature lue (sept fiches, dont quatre sur résumé seulement).

**A priori contraire à H86** : Moreira et Muir (2017, *Journal of Finance*) étudient le marché américain depuis 1926, donc une partie de la réserve. Ils soutiennent que la stratégie réduit le risque au krach et rachète quand la volatilité retombe, en captant une grande partie du rendement attendu. Leur mesure n'est pas la nôtre (Sharpe et alpha mensuels, pas de baisses datées), mais leur conclusion va dans l'autre sens.

## Analyses
**Nuls** : GARCH(1,1) et GJR ajustés sur les rendements logarithmiques, chocs recentrés, retour aux rendements simples ([E45c](protocoles/E45c_simulateur_final.md)) ; 5 000 histoires chacun, même datation, même stratégie, aux longueurs réelles.
- **Période d'ajustement [OUVERT : D19]**. Proposition de Victor : chaque fenêtre de la réserve, au lancement, par le même code ; paramètres 1990–2007 en secondaire. Sur simulé, cette option garde 5,5 % de fausses alertes dans un monde calme comme dans un monde agité ; l'autre tombe à 1,5 % dans un monde agité et y perd jusqu'à 23 points de puissance. L'ajustement lit les rendements de la réserve, jamais l'effet du timing.

**H86, règle proposée [OUVERT]**, celle d'E49, sur US 1885–1984 :

| Verdict | Condition |
|---|---|
| « Soutenue par la réserve » | effet moyen négatif et sous le 5e centile des deux nuls, avec et sans frais, **et** intervalle retenu entièrement sous zéro |
| « En partie soutenue : un coût n'est pas établi » | la règle sans l'intervalle |
| « Non soutenue » | sinon |

**Secondaires de H86 (D18), avec leurs nuls, sans effet sur le verdict** : écart avec l'exposition moyenne de toute la période ; pertes de 10 à 20, 20 à 35 et plus de 35 % ; CAC 40. *Les tranches ont déjà été vues sur les quinze indices : −15, +1 et +12 points, puis −17, −1 et +11.*

**H84** : corrélation de Spearman entre vitesse et effet du timing, au-dessus du 95e centile des deux nuls ; intervalle de Fisher. Le verdict de H86 n'en dépend pas.

**Taille d'effet** : E49 donne −0,069 ; plus petit effet d'intérêt −0,05.

**Intervalles et puissance** (simulé, [E45c](protocoles/E45c_simulateur_final.md)) :

| | Intervalle | Puissance, dispersion × 1 (× 1,5) |
|---|---|---|
| H86, US 1885–1984 | **[OUVERT : P38]** : le percentile ×1 a échoué à son contrôle, avenant à écrire | règle : 88 % (80 %) à −0,10 ; 63 % (58 %) à −0,075 ; 27 % (34 %) à −0,05 |
| H86, CAC 40 | percentile ×1,75 ; aucun sous 3 épisodes | règle : 41 % (42 %) à −0,10 ; 12 % (21 %) à −0,05 |
| H84, US 1885–1984 | Fisher ×1 | 41 % (46 %) pour un lien de 0,50 ; 15 % (26 %) pour 0,35 |

**H86 et H84 sont donc des estimations, pas des tests confirmatoires** : aucune n'atteint 80 % avec l'effet prudent.

**Critères d'inférence** : tests unilatéraux à 5 %, sans correction : une seule hypothèse principale, tout le reste est secondaire et dit comme tel.

**Problèmes prévus** : si un ajustement GARCH ou GJR ne converge pas, ou si une fenêtre compte moins de 3 épisodes : arrêt et avenant écrit avant de continuer. Un garde-fou vérifie d'abord que le code redonne E48 à 1e-9.

**Robustesse** : frais × 2 et × 3 ; paramètres de l'autre option de D19 ; chaque fenêtre seule ; sans 1929–1932 **[OUVERT]**.

**Exploratoire** : tout le reste, signalé comme tel. La réserve n'est lue qu'une fois.

## Avant le dépôt
1. Trancher les points **[OUVERT]** : D19, intervalle de H86, fermeture de 1914, licence, noms des verdicts, hypothèses à rattacher.
2. Écrire et tester le code du test final sur données simulées, puis citer son commit.
3. Prédictions de Victor, de la revue et de l'assistant.
4. Traduction, relecture, dépôt par Victor.

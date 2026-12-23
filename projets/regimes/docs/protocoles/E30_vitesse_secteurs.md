# E30 — Le coût du timing suit-il la vitesse de la baisse sur 49 secteurs américains ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** chaque lancement. Après, on n'y change plus que les lignes de statut et les sections « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 23/12/2026. Origine : NP-56 et P30 (décision de Victor, sur proposition de la revue n°5). Préparation : [`e30_preparation.md`](../e30_preparation.md).
- **Statut de l'étape A : validé par Victor le 23/12/2026.**
- **Statut de l'étape B : n'a pas lieu (étape A non passée).**
- **Hypothèse** : **H84** ([registre](../hypotheses.md)), sur de nouvelles séries : *dans les baisses d'au moins 10 %, l'effet du timing du ciblage croît avec la vitesse de la baisse, au-delà de nuls GARCH et GJR.*
- **Maillon du fil rouge** : 4 (où le timing coûte-t-il ?). **Papier** : P2.
- **Push avant lancement (D13)** : protocole poussé, puis relu, puis validé ; une validation par étape.

## Question
Le lien trouvé par E46 sur 7 indices nationaux (0,53) se retrouve-t-il sur les secteurs américains, **hors des baisses datées du S&P 500** ?

## Ce qui a déjà été vu (à déclarer)
- **E46** : le lien lui-même, sur 56 épisodes de 7 indices, dont le S&P 500. Il valait 0,39 avant 2008 et 0,65 depuis.
- **Secteurs, 1990–2007** : levier de chaque secteur et valeur du timing sur 1999–2007 (préparation d'E30). **Aucun épisode sectoriel n'a été daté**, aucune vitesse calculée.
- **Secteurs après 2007** : rien n'a été lu.

## Deux étapes

| | Étape A | Étape B |
|---|---|---|
| Données lues | secteurs 1990–2007 | secteurs 1990 → fin du fichier (au plus le 16/12/2026) |
| Épisodes | tous ceux de la période | **creux après le 31/12/2007** (la crise de 2008 est donc dans B) |
| Essais | **0** | **1** (150 → 151) |
| Tests d'hypothèses | +1 (28 → 29) | +1 (29 → 30) |
| Condition | validation de A par Victor | **A passée ET validation séparée de B par Victor** |

**Verrou, dans le chargeur** (`e30_secteurs.apres_2007_autorise`) : toute lecture après 2007 est refusée sauf si le verdict de A dépasse les deux nuls (recalculé depuis ses chiffres) **et** si la ligne de statut de B porte la validation datée de Victor. L'ancien statut unique n'ouvre plus rien. Avant 1990 (réserve), la lecture est toujours refusée.

## Données
- **49 secteurs** de K. French, pondérés par la capitalisation, retenus d'avance (aucune valeur manquante sur 1990–2007). Usage académique : **aucune série dans le dépôt**, seulement des statistiques. Le détail des épisodes par secteur reste dans `data/`.
- **S&P 500** (Yahoo), pour le tri des épisodes seulement.

## Méthode
- **Définitions d'E46, reprises par le même code** : datation de Pagan-Sossounov, perte d'au moins 10 %, position à t + 2, 10 pb ; vitesse = |perte| par mois de 21 séances ; effet du timing = part évitée réelle − part évitée à exposition constante égale. σ* de chaque secteur = médiane de sa volatilité sur 1990–2007 (comme E46 ; en A, la cible est donc réglée sur la même période).
- **Épisode propre** : creux à **plus de 90 jours** de tout creux du S&P 500 daté dans E46 (30/09/2002, 28/02/2009, 30/09/2011, 30/09/2022).
- **Statistique unique** : Spearman entre vitesse et effet du timing, **sur les épisodes propres**.
- **Nuls** : GARCH et GJR ajustés à chaque secteur et au S&P 500 sur 1990–2007, chocs tirés **aux mêmes dates** pour les 50 séries, **5 000 histoires par nul** (environ 10 min pour A et 25 min pour B). Chaque histoire a son S&P 500 simulé et subit le même tri.
- **IC à 95 %** par grappes d'épisodes (creux à moins de 90 jours, 2 000 tirages, code d'E46) : **descriptif**. Avec 49 secteurs, une grappe peut réunir beaucoup d'épisodes : le nombre de grappes est publié.

## Critère de décision (fixé à l'avance, le même pour A et B)
**Une étape est passée si le ρ observé dépasse le 95e centile des deux nuls**, avec au moins 30 épisodes propres. Le seuil de B est recalculé sur la période de B, par la même règle (lecture confirmée par Victor). Moins de 30 épisodes : étape non testable, donc non passée.

| Issue | Conséquence écrite d'avance |
|---|---|
| **A échoue** | Pas d'étape B ; l'après-2007 reste verrouillé. **H84 garde sa place au test final (D15), mais P2 ne la présente plus comme résultat principal** |
| **A passe, B échoue** | Même conséquence pour H84 et pour P2 |
| **A et B passent** | H84 est « **répliquée sur des secteurs américains** », **pas « démontrée »** |

Dans tous les cas, H84 reste en tête du test final, en estimation.

## Lectures fixées d'avance, écrites à côté du verdict (ajoutées le 23/12/2026, avant la validation de A, à la demande de Victor)
Elles valent pour A et pour B et **ne changent jamais la décision**.
- **Nuls ressemblants ?** Le nombre de grappes propres est calculé dans chaque histoire simulée, et la position du nombre observé est publiée pour chaque nul (part des histoires qui en ont autant ou moins). S'il est **sous le 5e centile d'au moins un des deux nuls**, le verdict porte : « **nuls peu ressemblants : seuil sans doute trop bas** ». Raison : avec moins de grappes, ρ varie plus que les nuls ne le prévoient.
- **Lien porté par les krachs ?** Si l'étape passe mais que le ρ strict **ne dépasse pas la moyenne de son nul GJR**, elle reste passée, et le texte dit : « **lien vu surtout pendant les krachs du marché** ». Si le ρ strict n'est pas calculable (moins de 3 épisodes), le texte le dit.

## Secondaires déclarés (sans effet sur la décision)
- **Tous les épisodes**, proches ou non d'un creux du S&P 500, avec leurs nuls.
- **Épisodes propres au sens strict** (confirmé par Victor le 23/12/2026) : épisodes propres pendant lesquels le S&P 500 a perdu **moins de 10 %**, avec leurs nuls. La perte du S&P 500 est mesurée **entre le pic et le creux du secteur**. **Un krach suivi d'une reprise dans l'intervalle n'est donc pas exclu.** Raison de ce secondaire : voir le premier risque.
- **Poids d'une seule grappe** (descriptif, sans nul) : ρ des épisodes propres sans la grappe la plus nombreuse (la plus ancienne en cas d'égalité), puis la plus petite valeur de ρ quand on retire chaque grappe à son tour.
- Effet moyen du timing sur les épisodes propres ; part de leurs creux situés à 90 jours au plus d'un creux d'E46, tous marchés confondus.

## Puissance (simulé seulement, `python -m experiences.e30_vitesse_secteurs puissance`, `e30_puissance.csv`)
500 histoires par nul, paramètres d'entraînement. Un lien est ajouté aux épisodes propres simulés, réglé pour que ρ vaille en moyenne 0,50 ou 0,35 ; le bruit et la dépendance entre secteurs restent ceux des mondes simulés. « Dispersion × 1,5 » : écarts de ρ à sa moyenne multipliés par 1,5, seuil inchangé. La plus faible des deux valeurs (monde GARCH ou GJR) est retenue.

| Vrai lien | Dispersion | **Étape A** | **Étape B** | A et B (produit) |
|---|---|---|---|---|
| 0,50 | × 1 | > 99 % | > 99 % | > 99 % |
| **0,50** | **× 1,5** | **97 %** | **99 %** | 96 % |
| 0,35 | × 1 | 83 % | 92 % | 76 % |
| 0,35 | × 1,5 | 74 % | 82 % | 61 % |

- **Règle d'arrêt de Victor** (moins de 50 % à 0,50 avec × 1,5) : **non déclenchée**.
- **Seuils attendus** : environ 0,25 pour A et 0,23 pour B, fixés par le nul GJR (moyenne 0,08). Sous GARCH : 0,16 et 0,13.
- **Taille simulée** : 125 à 133 épisodes propres en A (23 grappes), 147 à 153 en B (25 grappes), en médiane. **Le nombre réel n'a pas été regardé.**
- **Règle v2** (effet d'E46 divisé par deux, soit 0,27, dispersion × 1,5) : environ 53 % pour A et 61 % pour B (approximation normale), sous les 80 % exigés. **E30 est donc une estimation, pas un test confirmatoire.**
- **Limite** : cette puissance est sans doute optimiste. Le vrai S&P 500 a peu de creux datés, et les épisodes propres réels peuvent se concentrer sur quelques krachs (1990, 1998, 2020), donc former moins de grappes que dans les simulations. Le nombre de grappes observé sera comparé aux nuls (voir les lectures fixées d'avance).

## Prédiction

| Issue | Moi | Revue n°5 |
|---|---|---|
| A passe | 60 % | 60 % |
| B passe, si A est passée | 75 % | 70 % |
| Les deux passent | 45 % | 42 % |

- **ρ attendu** : 0,3 à 0,4 en A, plus bas que dans E46, dont la relation était plus faible avant 2008 (0,39).
- Les prédictions ne sont pas indépendantes : j'ai lu celle de la revue avant d'écrire la mienne.
- **Prédiction de Victor** : *à écrire avant le lancement, s'il le souhaite.*

## Garde-fous
1. Les creux du S&P 500 recalculés sur la période de l'étape doivent être **exactement** ceux d'E46.
2. Aucune valeur manquante dans un secteur retenu, après 2007 compris.

Si l'un échoue : arrêt et avenant écrit.

## Tests écrits avant le lancement
- **Verrou** : l'après-2007 ne s'ouvre que si A est passée et B validée. Refus vérifié pour : A seule, B validée sans A, A sous un nul ou juste au seuil, moins de 30 épisodes, ancien statut unique, phrase du protocole qui cite le statut, statut d'une étape pris pour l'autre.
- **Tri** : 90 jours exclus, 91 gardés ; étape B retenue par le creux, pas par le pic ; épisode de 1998 propre mais pas strict.
- **Test du test** : un lien injecté de 0, 0,35 ou 0,50 est retrouvé.
- **Lectures** : phrases déclenchées aux bonnes bornes (5e centile, égalité avec la moyenne du nul GJR, étape non passée) ; grappes comptées sur les épisodes propres seulement ; ρ sans une grappe recalculé à la main ; krach effacé par une reprise non exclu du sens strict.
- **Répétition générale** : le lanceur de A tourne de bout en bout sur des séries simulées, sans aucun secteur réel.
- Chaque histoire simulée est triée par son propre S&P 500 ; graines de A et de B disjointes ; décision qui exige les deux nuls.
- **Troncature** : la datation est faite après coup, par nature. L'exposition vient du code d'E46, déjà testé, et le chargeur ne convertit rien hors de sa fenêtre.

## Risques et biais connus
- **« Propre » ne veut pas dire « indépendant du marché ».** Le S&P 500 n'a qu'**un creux daté avant 2008** (septembre 2002). Les krachs de 1990, de 1998 et de 2020 n'y sont pas datés, car trop près du bord ou trop courts. Un épisode sectoriel né de l'un d'eux compte donc comme propre. Le test reste valide, car les nuls subissent le même tri, mais l'interprétation est plus faible ; le secondaire strict mesure ce point.
- **Crises partagées avec E46** : ces secteurs composent le marché américain, et leurs baisses partagent des crises avec les 56 épisodes d'E46, même hors des creux du S&P 500 (autres marchés, creux décalés de quelques mois). **E30 n'est donc pas une confirmation indépendante.** La part des creux proches de ceux d'E46 est publiée.
- **Secteurs liés entre eux** : environ 2,3 secteurs effectifs (préparation). Les chocs communs des nuls en tiennent compte, sauf pour une dépendance qui changerait dans le temps.
- **Étape A dans l'échantillon** : σ* et nuls ajustés sur 1990–2007, comme E46.
- **Fausse alerte** : au plus 5 % par étape si les nuls sont justes ; bien moins pour les deux ensemble.
- **Rendements différents** : secteurs avec dividendes, S&P 500 sans.

## Résultat de l'étape A
*Lancée le 23/12/2026 après validation et push du protocole (`7571f11`), avec `python -m experiences.e30_vitesse_secteurs A` (13 min) ; sorties `resultats/experiences/e30_a_verdict.csv` et `e30_a_nuls.csv`. Garde-fous passés.*

**L'étape A n'est pas passée : l'étape B n'a pas lieu et l'après-2007 reste verrouillé.** Le lien d'E46 ne se retrouve pas sur les épisodes propres aux secteurs. H84 garde sa place au test final (D15), mais **P2 ne la présente plus comme résultat principal**.

| Mesure (5 000 histoires par nul) | Observé | Seuil GARCH (95e centile) | Seuil GJR | Moyenne GARCH / GJR | p GARCH | p GJR |
|---|---|---|---|---|---|---|
| **ρ, épisodes propres** (décision) | **0,08** | 0,15 | 0,25 | −0,01 / 0,08 | 0,183 | 0,523 |
| ρ, tous les épisodes | 0,06 | 0,14 | 0,24 | 0,00 / 0,10 | 0,244 | 0,658 |
| ρ, épisodes stricts | 0,10 | 0,18 | 0,27 | −0,02 / 0,07 | 0,151 | 0,396 |

- **IC à 95 % par grappes** (descriptif) : [−0,11 ; +0,27]. Il contient zéro et la valeur moyenne du nul GJR ; il ne contient ni 0,35 ni 0,50.
- **Ce que cela veut dire** : 0,08 est à peu près ce que produit en moyenne un monde GJR sans autre mécanisme. Avec 74 à 97 % de chances de voir un lien de 0,35 à 0,50 (dispersion × 1,5), un lien de la taille d'E46 est peu plausible sur ces épisodes. Un lien plus faible reste possible.
- **Ce que cela ne veut pas dire** : H84 n'est pas contredite sur les indices nationaux, ni après 2008, où E46 la voyait plus forte (0,65 contre 0,39 avant). Rien n'a été testé ici après 2007.

**Les nuls ressemblent-ils aux données ?** Oui sur la taille de l'échantillon.

| | Observé | Moyenne GARCH / GJR | Position |
|---|---|---|---|
| Épisodes propres | 141 (49 secteurs) | 132 / 127 | 34 % et 24 % des histoires en ont autant ou plus |
| Grappes propres | 23 | 23 / 23 | 62 % et 63 % des histoires en ont autant ou moins (5e centile : 18) |

**Phrases de lecture déclenchées : aucune.** Le nombre de grappes n'est pas sous le 5e centile, et la phrase sur les krachs ne s'applique que si l'étape passe.

**Autres secondaires**
- **Poids d'une grappe** : ρ = 0,11 sans la grappe la plus nombreuse ; au plus bas, 0,00 en retirant une grappe. Aucune grappe ne cache un lien.
- **Creux proches de ceux d'E46** (90 jours au plus) : 49 % des épisodes propres.
- **Effet moyen du timing** : −0,08, contre +0,03 et 0,00 sous les nuls. Le timing coûte donc aussi sur les secteurs ; c'est son lien avec la vitesse qui manque.

**Prédictions** : « A passe » (60 % pour moi, 60 % pour la revue) ne s'est pas produit. ρ attendu entre 0,3 et 0,4 : **faux**. Ma crainte d'un échantillon réel concentré sur quelques krachs ne s'est pas vérifiée non plus. Victor n'a pas écrit de prédiction.

**Contrôle** : les trois ρ observés ont été refaits par un second calcul sur le détail des épisodes (mêmes valeurs). Les nuls n'ont pas été refaits.

**Essais** : 0 (compteur 150) ; tests : 28 → 29. L'essai prévu pour B est libéré.

## Résultat de l'étape B
**N'a pas lieu** (étape A non passée, 23/12/2026). Aucune donnée sectorielle après 2007 n'a été lue.

## Écarts au protocole
Aucun écart. Après le verdict, j'ai regardé le détail des épisodes par grappe pour le contrôle ; rien n'en est tiré.

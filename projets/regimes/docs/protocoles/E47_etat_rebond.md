# E47, étape 1 (génératif) — Le timing coûte-t-il plus en état de rebond ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** le lancement. Après, on n'y change plus que les sections « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 22/12/2026. Origine : NP-58 (revue critique n°5), critère réécrit à la demande de Victor. **Génératif** (FAI-34) : données et épisodes déjà vus. E47 ne peut pas « démontrer » H85 v2 ; il décide si l'étape 2 a lieu. **Statut : validé par Victor le 22/12/2026.**
- **Hypothèse** : **H85 v2** ([registre](../hypotheses.md)) : *pendant les baisses datées, le timing du ciblage coûte plus par jour en état de rebond que dans les autres états, au-delà de nuls GARCH et GJR.*
- **Remplace H85** (« plus de la moitié du coût tombe en rebond ») : ce critère est instable selon la revue n°5, sur simulé. Je n'ai pas refait cette simulation.
- **Maillon du fil rouge** : 4 (où le timing coûte-t-il ?). **Papier** : P2.

## Question
Le coût du timing se concentre-t-il dans un état que l'on connaît **en temps réel** ? E46 l'a relié à la vitesse de la baisse, qui n'est connue qu'après coup.

## Ce qui a déjà été vu (à déclarer)
- Les 56 épisodes, leur erreur de timing (0,10 en moyenne) et son lien avec la vitesse (E46 : 0,53).
- 62 % des hausses d'un épisode sont réalisées à faible exposition (E46). Cela rend H85 v2 plausible d'avance.
- **Pas encore vu** : la répartition du coût entre les états. Rien n'a été calculé sur les épisodes observés.

## Données
7 marchés, 1990-01-01 au 2026-12-16, et les 56 épisodes d'E46 (Pagan-Sossounov, perte d'au moins 10 %, positions t + 2, 10 pb). Réserves non chargées ; fichier des 49 secteurs non utilisé.

## Mesures (fixées ici)
**État d'un jour**, fixé à la fin du mois **précédent**, sur les clôtures de fin de mois :

| État | Momentum de 12 mois | Momentum d'un mois |
|---|---|---|
| Hausse | ≥ 0 | > 0 |
| Correction | ≥ 0 | ≤ 0 |
| Baisse | < 0 | ≤ 0 |
| **Rebond** | **< 0** | **> 0** |

Les jours sans 12 mois d'historique n'ont pas d'état et sont exclus. Aucun épisode observé n'est concerné (le premier commence en mai 1992) ; quelques-uns le sont sous les nuls.

**Coût d'un jour** = (exposition moyenne de l'épisode − exposition du jour) × rendement / |perte de l'épisode|. Positif : le timing a coûté ce jour-là.

## Méthode
- **Statistique unique** : coût moyen par jour en rebond − coût moyen par jour dans les trois autres états, tous les jours des 56 épisodes réunis.
- **Nuls** : mondes GARCH et GJR d'E46 (mêmes ajustements, mêmes graines, 5 000 histoires chacun), même datation, même filtre, même calcul d'état.
- **IC à 95 %** par bootstrap sur grappes d'épisodes (creux à moins de 90 jours ; 2 000 tirages ; graine 20261231), descriptif.

## Garde-fous
1. Les 56 épisodes et leur erreur de timing doivent redonner E46 à 1e-9 près.
2. **La somme des coûts doit redonner à peu près l'erreur de timing d'E46.** L'égalité n'est pas exacte : la formule additionne des rendements au lieu de les composer, et ignore les frais. Tolérances écrites d'avance : **écart absolu moyen d'au plus 0,07 par épisode, et corrélation de rang d'au moins 0,90**. Elles viennent des mondes simulés (écart : médiane 0,032, 99e centile 0,049 sous GARCH et 0,058 sous GJR ; rang : médiane 0,97, 5e centile 0,94).

Si l'un échoue : arrêt et avenant écrit.

## Variantes et nombre d'essais
Aucune position nouvelle : **0 essai** (compteur 150, reste 50). Tests : **+1** (H85 v2), 27 → 28.

## Secondaires déclarés (sans effet sur la décision)
- **Écart intra-épisode, avec ses deux nuls** (ajouté le 22/12/2026 avant la validation, à la demande de Victor) : coût moyen par jour en rebond − coût moyen par jour des autres jours du **même** épisode, pondéré par les jours de rebond. Les épisodes sans rebond, ou entièrement en rebond, n'y entrent pas.
  - **Raison** (revue n°5, sur simulé, non refait ici) : les rebonds tombent surtout dans les baisses longues et lentes. Un coût lié à la seule vitesse abaisse l'écart principal d'environ 0,7 × 10⁻⁴ par jour. L'écart intra-épisode élimine cet effet.
  - **Lecture fixée d'avance** : si l'écart principal échoue et que celui-ci dépasse ses deux nuls, H85 v2 est **quand même abandonnée** et l'étape 2 n'a pas lieu. Le désaccord est seulement rapporté.
- Coût moyen par jour et part des jours dans chacun des quatre états, avec leurs nuls.
- Écart sans chaque marché (avec ses nuls) ; écart sans la crise de 2008 (sans nul).
- Corrélation entre vitesse et timing, calculée avec tous les jours puis **sans les jours de rebond**, avec leurs nuls : si elle s'effondre, le rebond explique une partie d'E46.

## Puissance (simulation seulement, `python -m experiences.e47_etat_rebond puissance`)
Calendrier synthétique, paramètres d'entraînement, 300 histoires par nul. Unité : part de la perte de l'épisode, par jour, × 10⁻⁴.

| Nul | Écart moyen | Écart-type | **95e centile (seuil)** | Jours en rebond |
|---|---|---|---|---|
| GARCH | +0,2 | 1,4 | **2,5** | 20 % |
| GJR | −0,5 | 1,7 | **2,0** | 20 % |

- **Écart intra-épisode** (secondaire) : 95es centiles de 2,8 (GARCH) et 2,3 (GJR), écarts-types de 1,5 et 1,9.
- **Repère** : l'erreur de timing moyenne d'E46 (0,10) sur 282 jours en moyenne donne environ 3,5 par jour. Pour passer le seuil, un jour de rebond doit coûter environ **1,6 fois** le coût moyen ; pour être vu 8 fois sur 10, environ **1,8 fois** (écart de 3,6 à 3,9).
- **Règle v2** : aucun effet plausible n'est connu d'avance, donc pas de puissance à annoncer. E47 est une **estimation**. « Abandonnée » voudra dire « pas assez d'indices pour dépenser 7 essais », pas « effet nul ».

## Critère de décision (fixé à l'avance)
- **H85 v2 retenue** si l'écart observé dépasse le 95e centile des **deux** nuls. L'étape 2 peut alors être préparée, avec son propre protocole.
- **H85 v2 abandonnée** sinon : **l'étape 2 (7 essais) n'a pas lieu**.
- Dans les deux cas, H84 garde sa place au test final. H84 sur les secteurs (E30) sera réexaminée ensuite.

## Prédiction
| Issue | Moi | Revue n°5 |
|---|---|---|
| L'écart dépasse les deux nuls (H85 v2 retenue) | 35 % | 30 % |

- **Signe de l'écart** : positif, 75 %.
- **Vitesse et timing sans les jours de rebond** : la corrélation reste au-dessus de 0,35 (65 %).
- Les deux prédictions ne sont pas indépendantes : j'ai lu celle de la revue avant d'écrire la mienne.
- **Prédiction de Victor** : *à écrire avant le lancement, s'il le souhaite.*

## Tests écrits avant le lancement (`tests/test_e47_etat_rebond.py`)
- **Test du test** : dans un monde où le timing coûte surtout dans les rebonds, l'écart dépasse le seuil des nuls ; dans le monde témoin, sans hausse à manquer, il est négatif (3 graines).
- **Troncature** : changer tout le mois en cours et la suite ne change pas l'état du jour. Une version fautive, qui lit le mois en cours, est bien attrapée.
- Écart intra-épisode : nul quand le coût ne dépend que de l'épisode, alors que l'écart principal bouge ; pondération vérifiée à la main.
- États recalculés à la main ; coûts et jours qui s'additionnent ; exposition constante sans coût ; décision qui exige les deux nuls ; verrou.

## Risques et biais connus
- **Épisodes datés après coup** : l'état est connu en temps réel, pas le fait d'être dans une baisse. Un coût élevé en rebond **pendant les baisses datées** ne dit pas ce que vaut une règle appliquée tout le temps. C'est l'objet de l'étape 2.
- **Fin d'épisode** : l'épisode s'arrête au creux, donc le vrai rebond final n'y est pas. On mesure les rebonds internes aux baisses.
- **Données déjà vues** : effet probablement surestimé.
- **Coût approché** : voir le garde-fou 2.
- **Longs épisodes** : ils pèsent plus, car la moyenne est prise par jour. S'ils sont lents et riches en rebonds, l'écart principal est abaissé (voir l'écart intra-épisode) : le critère est donc plutôt sévère pour H85 v2.
- **Épisodes groupés** : une vingtaine de grappes.

## Résultat
*Lancé le 23/12/2026 après validation et push du protocole (`745c2ba`), avec `python -m experiences.e47_etat_rebond` (4 min 30) ; sorties `resultats/experiences/e47_verdict.csv`, `e47_nuls.csv`, `e47_episodes.csv`. Garde-fous passés : les 56 épisodes d'E46 sont retrouvés ; somme des coûts contre erreur de timing : écart absolu moyen 0,048 (limite 0,07), rang 0,93 (limite 0,90).*

**H85 v2 est abandonnée : l'étape 2 (7 essais) n'a pas lieu.** L'écart observé est négatif : un jour de rebond coûte plutôt **moins** qu'un autre jour. Il ne dépasse aucun des deux seuils, et n'en est pas proche.

Unité : part de la perte de l'épisode, par jour, × 10⁻⁴. 5 000 histoires par nul.

| Mesure | Observé | Seuil GARCH (95e centile) | Seuil GJR | p GARCH | p GJR |
|---|---|---|---|---|---|
| **Écart principal** (décision) | **−1,62** | 2,49 | 2,16 | 0,918 | 0,781 |
| Écart intra-épisode (secondaire) | −0,45 | 2,89 | 2,60 | 0,752 | 0,586 |

IC à 95 % par grappes de l'écart principal : [−4,14 ; +1,54]. Il contient zéro : E47 ne montre pas non plus que le rebond coûte moins. 3 224 jours de rebond, dans 38 épisodes sur 56.

**Secondaires**
- **Coût par jour dans les quatre états** (moyenne et 95e centile des nuls entre parenthèses) :

| État | Coût par jour | GARCH | GJR | Part des jours | Part du coût total |
|---|---|---|---|---|---|
| Hausse | **11,7** | −1,5 (1,3) | 2,8 (5,7) | 19 % | 45 % |
| Correction | 4,4 | −1,3 (1,0) | 0,3 (2,9) | 23 % | 20 % |
| Baisse | 2,7 | −1,5 (0,1) | −1,6 (0,6) | 37 % | 20 % |
| Rebond | 3,8 | −1,2 (0,6) | −0,4 (1,7) | 20 % | 15 % |

- **Le rebond coûte, mais les autres états aussi** : les quatre coûts dépassent leurs nuls. Le coût du timing n'est donc pas propre au rebond.
- **L'état le plus coûteux est la hausse** (54 épisodes sur 56 en contiennent). Constat fait après coup, sur des données déjà vues, sans hypothèse écrite. Explication possible, **non vérifiée** : au début d'une baisse, l'exposition est encore élevée.
- **Vitesse et timing** : corrélation de 0,46 avec tous les jours et de **0,48 sans les jours de rebond** (95es centiles sans rebond : 0,21 et 0,32 ; p bruts 0,0002 et 0,0014). Elle ne s'effondre pas : le rebond n'explique pas E46. Elle est calculée sur la somme des coûts, d'où 0,46 au lieu du 0,53 d'E46.
- **Sans un marché** : l'écart reste négatif dans les sept cas (de −2,9 sans le FTSE à −0,8 sans le Nikkei). Sans la crise de 2008 : −1,6.

**Prédictions** : « dépasse les deux nuls » (35 % pour moi, 30 % pour la revue) ne s'est pas produit. Signe positif (75 %) : **faux**. Corrélation sans rebond au-dessus de 0,35 (65 %) : juste. Victor n'a pas écrit de prédiction.

**Limite** : la somme des coûts vaut 0,142 en moyenne par épisode, contre 0,099 pour l'erreur de timing d'E46. Les coûts par jour sont donc surestimés en niveau ; c'est l'approximation annoncée au garde-fou 2, dans les tolérances.

**Contrôle** : les écarts observés, principal et intra-épisode, ont été refaits par un second calcul écrit séparément (différence nulle à 1e-9 près). Les nuls n'ont pas été refaits.

**Essais** : 0 (compteur 150) ; tests : 27 → 28.

## Écarts au protocole
Aucun.

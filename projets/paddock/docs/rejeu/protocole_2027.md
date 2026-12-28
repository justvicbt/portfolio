# Protocole de confirmation sur les courses de 2027

Écrit le 28 décembre 2026, avant la première course de 2027 (Bahreïn, le 14 mars d'après le calendrier d'OpenF1). Le moteur et ses paramètres sont figés au commit `f33ca7a`.

## La question

Le règlement technique a changé en 2026. La version 2 a passé sa [validation](protocole_v2.md) sur des voitures d'avant, celles de 2023 et 2024. Les courses de 2026 ont servi à la régler, elles ne peuvent donc pas la juger. Le même moteur, sans aucun réglage de plus, prévoit-il aussi bien les nouvelles voitures ?

## Ce que j'ai déjà vu, et ce que j'attends

Voici la version 2 sur 2026 seulement, chaque course étant réglée sans elle. Ce n'est pas une validation.

| | 2026, 333 cas | Condition |
|---|---|---|
| C1, secondes face au repère 1 | −5,4 s [−6,5 ; −4,2] | serait remplie |
| C2, couverture de l'intervalle à 80 % | 71 % [65 ; 77] | **ne serait pas remplie** |
| C3, places face au repère 1 | −0,6 [−0,7 ; −0,4] | serait remplie |
| C4, secondes face au repère 2 | −0,6 s [−1,4 ; +0,1] | apport non démontré |

**Je m'attends donc à un résultat serré sur C2, peut-être à un échec.** La couverture est de 79 % quand rien ne neutralise la course après l'arrêt, et de 53 % sinon. En 2026, une neutralisation a suivi 30 % des arrêts, contre 7 % en 2023 et 2024. Si 2027 ressemble à 2026, C2 devrait échouer. Elle devrait passer si cette part reste sous 15 % environ. J'écris ce chiffre maintenant pour ne pas l'expliquer après coup.

## Ce qui est figé

| Élément | Source |
|---|---|
| Dépassement | `results/parametres_2027.csv` : 2025 et 2026, effet de saison de 2026, effet du circuit s'il est connu |
| Air sale, coût sous safety car et VSC | même fichier, saison 2026 |
| Gommes, tau, file derrière la safety car, largeur des courses fragiles | ligne « toutes » de `results/parametres_v2.csv` |
| Pentes, niveaux, tendance, perte aux stands | la course testée, sans le pilote |

Un circuit jamais vu, Portimão ou Istanbul, prend la ligne « inconnu » : la moyenne des circuits, avec une incertitude plus grande. **Rien n'est réglé en cours de saison**, même si les chiffres sont mauvais. Une correction ne peut toucher que la lecture des données, par exemple un nouveau libellé de la direction de course. Elle a son test, et 2025 et 2026 doivent rester identiques. Tous les cas de 2027 sont alors recalculés, et les deux résultats publiés.

## Les cas et les mesures

Ce sont ceux de la version 2, avec le même code : tous les changements de pneus avec tour d'entrée et tour de sortie sous drapeau vert, dans les courses solides et fragiles. Tout ce que le pilote a fait ensuite est caché, sauf ses pneus. Les repères, les 1 001 tirages et leurs graines ne changent pas. Aucun cas n'est retiré à cause de son résultat.

**Les quatre conditions**, à 10 tours, intervalles à 95 % par bootstrap de courses entières :

| | Condition |
|---|---|
| C1 | Erreur absolue en secondes, moteur moins repère 1 : intervalle entièrement sous zéro |
| C2 | Entre 75 et 85 % des temps réels dans l'intervalle à 80 % |
| C3 | Erreur absolue en places, moteur moins repère 1 : borne haute d'au plus +0,1 place |
| C4 | Erreur absolue en secondes, moteur moins repère 2 : apport démontré sous zéro, non démontré si l'intervalle contient zéro, aucun gain affiché au-dessus |

## Quand le verdict est rendu

- **Pas de verdict avant 400 cas à 10 tours.** Il est rendu une seule fois, au premier passage de l'automatisation où les courses closes atteignent 400 cas. Une course est close quand ses 7 jours de corrections sont passés.
- Ce verdict ne bouge plus. Les courses suivantes entrent dans les chiffres cumulés, pas dans le verdict.
- **La saison peut ne pas suffire.** Les quatre dernières ont donné 369, 470, 406 et 333 cas. Si 2027 finit sous 400, il n'y a pas de verdict : le compte continue en 2028 avec les mêmes paramètres.
- Le protocole de la version 2 demandait aussi 25 courses. Une saison en a 24 : je garde seulement le nombre de cas, et je publie le nombre de courses à côté.

**D'ici là, les chiffres cumulés sont publiés sans verdict**, sur la page Fiabilité et dans `results/confirmation_2027.csv`. Ils sont recalculés après chaque course. En dessous de 5 courses, seul le nombre de cas est publié : un intervalle tiré de deux ou trois courses ne veut rien dire. Les voir passer ne change rien, ni au moteur, ni à la date du verdict.

## Ce que le verdict change

Les conséquences sont celles du [protocole de la version 2](protocole_v2.md), pour les courses à partir de 2026 seulement. Si C2 échoue, ces courses affichent la couverture mesurée au lieu de 80 %. Si C1, C3 ou C4 manque, le site le dit comme prévu. Le moteur ne change pas tout seul : une version 3 demanderait un nouveau protocole et d'autres courses.

## Ce que ce test ne dira pas

- Si les rivaux auraient réagi, si la place à l'arrivée est juste, si chaque pourcentage est exact : mêmes limites que la version 2.
- Pourquoi une condition échoue. Avec 400 cas, les tranches (circuit, gomme, neutralisation) sont trop petites pour conclure.

# Protocole de validation du rejeu

Écrit le 27 décembre 2026, avant tout calcul d'erreur. Le moteur et ses paramètres sont figés au commit `7489c44`. La validation n'est pas lancée : elle attend l'accord de Victor.

## La question

Quand un pilote s'arrête, le moteur sait-il dire où il sera 3 puis 10 tours plus tard, mieux qu'un calcul sans modèle de pneus ?

Je ne peux pas vérifier ce que le site affiche vraiment : personne n'a vu la course où Norris s'arrête au tour 18. Je vérifie donc les pièces du moteur sur de vrais arrêts, en lui cachant la suite.

| | Sur le site | Dans ce test |
|---|---|---|
| Rythme du pilote | connu, ses vrais tours | caché après le tour précédant l'arrêt, donc plus difficile |
| Arrêt étudié | imaginaire | réel |
| Rivaux et neutralisations | course réelle | course réelle |

## Ce que j'ai déjà vu

Ces données ne sont pas neuves pour moi. À garder en tête en lisant le résultat :
- le prototype a mesuré sur les mêmes courses l'erreur d'un relais au suivant : 0,27 s par tour avec le modèle, 0,36 s sans ;
- tau est réglé pour que 80 % des écarts entre deux trains tombent dans l'intervalle. C'est fait sans la course testée, mais cela aide la couverture ;
- la forme du modèle de dépassement et l'écart de 0,5 s derrière un rival ont été choisis en regardant toutes les courses. Seuls les coefficients sont estimés sans la course testée ;
- j'ai compté les cas évaluables, sans calculer une seule erreur ;
- le contrôle de vraisemblance du moteur (arrêts décalés de 1 à 5 tours) ne comparait rien à la réalité.

## Les cas

Tous les changements de pneus des 40 courses solides et fragiles, avec tour d'entrée et tour de sortie sous drapeau vert.

| Étape | Cas |
|---|---|
| Arrêts sous drapeau vert | 842 |
| Une gomme sans pente estimée | − 59 |
| Moins de 3 tours connus avant l'arrêt | − 8 |
| Moins de 5 arrêts mesurés sans le pilote (Spa 2026) | − 5 |
| **Évaluables, dans 39 courses** | **770** |
| Encore en course 3 tours après l'arrêt | 762 |
| Encore en course 10 tours après l'arrêt | **739** (633 en course solide, 106 en fragile) |

Un cas n'est jamais retiré à cause de son résultat. Crevaisons, arrêts ratés et pénalités purgées après l'arrêt restent dans le test. Un pilote non modifiable sur le site, par exemple parce qu'il abandonne plus tard, reste aussi s'il a couru jusqu'à l'horizon (111 cas).

## Ce que le moteur a le droit de savoir

| Élément | Estimé sur |
|---|---|
| Pentes, niveaux des gommes, tendance, bruit d'un tour | la course testée, sans le pilote |
| Perte aux stands et part du tour d'entrée | les arrêts des autres pilotes de la course ; en course « perte reprise », même circuit, autre saison |
| Tau | les autres courses de même niveau de confiance |
| Dépassement | toutes les autres courses |
| Air sale, coût sous safety car et VSC | les autres courses de la saison |
| Rythme du pilote | ses 8 derniers tours normaux avant l'arrêt, 3 au moins |
| Plan de pneus du pilote | le vrai, arrêts suivants compris |
| Rivaux | leur course réelle, comme sur le site |

Les pentes utilisent les tours que les rivaux ont courus après l'arrêt. C'est un outil d'analyse a posteriori, pas une prévision en direct, et le site doit le dire.

## La prévision

- 1 001 tirages par cas, avec la graine `[2025, course, pilote, tour d'arrêt]`.
- La prévision est la **médiane** des tirages, en temps comme en place. Le scénario central ne sert pas : à Suzuka, il annonce +6,5 s pour un arrêt au tour 19, alors que la médiane des tirages est de 0,0 s.
- L'intervalle à 80 % va du 10e au 90e centile.
- Horizons : fin du 3e et du 10e tour après le tour d'entrée.
- Le futur rythme étant caché, le bruit d'un tour et l'erreur sur le rythme de référence s'ajoutent aux tirages. Sur le site ils n'ont pas lieu d'être.

**Le repère à battre.** Le pilote garde le rythme moyen des mêmes tours de référence et perd la perte médiane aux stands. Ni pneus, ni air sale, ni duels. Les neutralisations et les arrêts suivants sont traités comme dans le moteur.

## Les mesures

À chaque horizon, pour le moteur et pour le repère :
- erreur en secondes (prévu moins réel) : médiane et moyenne de la valeur absolue, et biais ;
- erreur en places sur la piste : mêmes mesures ;
- pour le moteur, part des temps réels dans l'intervalle à 80 %, et largeur médiane de cet intervalle.

Intervalles à 95 % par bootstrap de courses entières (10 000 tirages, graine 2025). Les pilotes d'une même course partagent les pentes, la météo et les safety cars : les traiter comme indépendants donnerait des intervalles trop étroits.

## Le critère de réussite

Il se juge à **10 tours**, sur tous les cas évaluables. Les trois conditions sont nécessaires.

| | Condition | Si elle n'est pas remplie, le site |
|---|---|---|
| C1. Secondes | La différence moyenne d'erreur absolue, moteur moins repère, a un intervalle à 95 % entièrement sous zéro | dit que le modèle ne fait pas mieux qu'un rythme constant, et n'affiche pas de gain en secondes |
| C2. Couverture | L'intervalle à 80 % contient entre 75 et 85 % des temps réels | affiche la couverture mesurée à la place de « 80 % » |
| C3. Places | La différence moyenne d'erreur absolue en places a une borne haute à 95 % d'au plus +0,1 place | n'affiche pas de place, seulement des secondes |

Avec 739 cas, la couverture se mesure à environ ± 3 points près, un peu plus si les cas d'une même course se ressemblent. Une couverture de 74 % ne prouvera donc pas un défaut, mais elle comptera comme un échec : la règle est fixée d'avance.

Le résultat à 3 tours est publié avec les mêmes mesures, sans compter dans le verdict.

## Analyses descriptives

Prévues d'avance, sans verdict : courses solides ou fragiles, 2025 ou 2026, avec ou sans neutralisation avant l'horizon (123 cas à 10 tours), avec ou sans autre arrêt avant l'horizon (27 cas), et les dix plus grosses erreurs, expliquées une par une.

## Test secondaire : les undercuts

Les 68 tentatives déjà évaluées par le simulateur d'undercut (36 en 2025, 32 en 2026, 30 réussies). Trop peu pour un verdict : ce test est descriptif.

- Les **deux** pilotes sont en prévision à partir du tour précédant l'attaque. Le moteur ne connaît ni leur rythme ni leur trafic, et les pentes sont estimées sans eux. Il connaît leurs plans de pneus, donc le tour de réponse du rival, comme le simulateur.
- Probabilité de réussite : part des tirages où l'attaquant est devant à la fin du tour de sortie du rival.
- Comparaison au simulateur existant et au taux de réussite de l'autre saison : score de Brier et aire sous la courbe, avec intervalle par bootstrap des courses, sur les tentatives évaluées par les deux.
- Les 3 tentatives neutralisées, toutes en 2026, sont comptées à part : le moteur verrait la neutralisation à travers les rivaux.

## Règles d'exécution

1. Le code de validation est écrit après l'accord de Victor, et essayé seulement sur une course fictive.
2. La validation est lancée une fois. Ses résultats sont versionnés tels quels, bons ou mauvais.
3. Le moteur ne change pas ensuite pour améliorer le score. Si un défaut du moteur apparaît, je le dis et je propose une version 2, clairement nommée, à côté des résultats de la version 1.
4. Une version 2 jugée sur les mêmes courses n'aura plus de test propre. Seules les courses de 2027 pourront la valider.
5. Si l'erreur est dans le code de validation, je la corrige, je relance tout et je publie les deux résultats avec l'explication.

## Ce que ce test ne dira pas

- Si les rivaux auraient réagi. Ils sont figés, et c'est le plus gros écart avec la réalité.
- Si la place à l'arrivée est juste. L'horizon s'arrête à 10 tours, et l'erreur grandit avec la distance.
- Si le moteur vaut pour un arrêt très éloigné de ceux qu'on a vus. Les vrais arrêts tombent aux moments choisis par les équipes, pas au hasard.

## À trancher avant de lancer

Le repère demandé est facile à battre à 10 tours : il ignore qu'un pneu neuf est plus rapide. Je propose un second repère, descriptif : le même rythme constant, plus le gain médian constaté après l'arrêt chez les autres pilotes de la course. Il dirait si le modèle de pneus apporte quelque chose de plus qu'une simple moyenne.

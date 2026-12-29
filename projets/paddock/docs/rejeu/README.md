# Rejeu : et si l'arrêt avait eu lieu plus tôt ?

**Le site : [paddock-rejeu.vercel.app](https://paddock-rejeu.vercel.app)**

[![L'écran Rejouer : l'arrêt de Norris à Suzuka en 2025, avancé du tour 21 au tour 17](ecran_rejouer.png)](https://paddock-rejeu.vercel.app)

> Ce module fait partie de [Paddock](../../README.md), le hub F1 de ce portfolio. Les chemins cités partent de la racine de Paddock (`projets/paddock/`).

Je reprends une vraie course, je déplace l'arrêt d'un pilote, et je calcule où il aurait fini si les autres n'avaient rien changé. Cette page dit surtout jusqu'où on peut croire la réponse : j'ai testé le moteur sur de vrais arrêts, avec des critères écrits avant de lancer chaque test.
- La version 1, testée sur 739 arrêts de 2025 et 2026, prévoit mieux que les deux calculs simples auxquels je la compare, mais ses intervalles sont trop étroits. **Elle a échoué.**
- La version 2, testée une seule fois sur 839 arrêts de 2023 et 2024 qu'elle n'avait jamais vus, **remplit les quatre conditions**. La couverture passe de peu : 77 % des temps réels sont dans l'intervalle à 80 %. Le site utilise cette version.

![Version 2 : erreur du moteur et des deux repères, et couverture de l'intervalle](validation.png)

## Pourquoi ce projet

À Suzuka en 2025, Norris s'arrête au même tour que Verstappen et finit deuxième, à 1,3 s. McLaren a été critiquée pour ne pas l'avoir arrêté avant. Tout le monde a un avis, mais personne ne donne la marge d'erreur du sien.

Mon premier prototype répondait que Norris gagnait dans 62 % des simulations en s'arrêtant au tour 17. Ce chiffre dépendait d'un seuil de dépassement choisi à la main. Je voulais un calcul dont chaque pièce soit mesurée, puis savoir s'il mérite qu'on le montre.

## Ce que j'ai fait

**Le moteur.** Il ne simule pas une course théorique : il part des vrais tours et ne change que ce que la stratégie change.

```
tour rejoué = tour de référence + (pneus choisis - pneus de référence) + air sale + arrêt + duels
```

- L'usure des pneus vient du modèle B du [moteur de stratégie](../strategie/README.md). Ses pentes ne dépendent pas de l'hypothèse de carburant.
- La perte aux stands est tirée parmi les arrêts mesurés de la course.
- Derrière une safety car, seule la place dans la file compte. Un arrêt sous drapeau rouge est gratuit.
- Chaque résultat repose sur 1 000 tirages : usure, perte aux stands, niveau de chaque train de pneus, dépassements.

Avec le vrai plan de pneus, le moteur recalcule tout et redonne la course exacte des 562 pilotes modifiables. Ils étaient 563 avant les pénalités : Hülkenberg, à Mexico en 2026, a purgé la sienne sans changer de pneus, et je ne sais pas déplacer cette purge. C'est un contrôle de cohérence, pas une preuve qu'il prévoit bien.

**Le dépassement.** J'ai relevé 8 145 tours où une voiture suit la précédente à moins d'une seconde, dont 1 101 dépassements. La chance de passer dépend de l'avantage de rythme, de l'écart, de la durée du duel, de la saison et du circuit. Chaque course est prédite sans elle : 1 092 dépassements attendus pour 1 101 observés. À Suzuka, Norris arrêté au tour 17 ne gagne plus que dans 32 % des tirages.

**La validation.** Le [protocole](protocole.md) a été écrit et accepté avant le premier calcul d'erreur, et le moteur figé avant. Pour chaque arrêt sous drapeau vert, je cache au moteur tout ce que le pilote a fait ensuite, sauf son plan de pneus, et je lui demande où il sera 3 puis 10 tours plus tard. Je compare à deux repères :
- repère 1 : le pilote garde son rythme et perd la perte médiane aux stands ;
- repère 2 : le même, plus le gain de rythme médian constaté chez les autres pilotes après leur arrêt.

Je l'ai lancée une fois. Les résultats sont versionnés tels quels, cas par cas, dans `results/validation_cas.csv`.

**La version 2.** Les erreurs de la version 1 m'ont donné trois changements, et pas un de plus : une file derrière la safety car qui tient compte des tours de retard, des intervalles plus larges là où ils manquaient, des gommes mal mesurées ramenées vers la moyenne des autres courses. Je les ai réglés sur 2025 et 2026. Ces deux saisons ne pouvaient donc plus servir de test : j'ai écrit un [nouveau protocole](protocole_v2.md), puis téléchargé 2023 et 2024, [contrôlé les données](controle_2023_2024.md) sans calculer aucune erreur, et lancé les deux versions une seule fois, sur les mêmes arrêts. Les résultats bruts sont dans `results/v2_validation_cas.csv`.

**Les pénalités en temps.** Une pénalité de 5 ou 10 s se purge au premier arrêt qui suit la sanction, sinon elle s'ajoute au temps final. J'applique cette règle à la vraie course et au rejeu : déplacer un arrêt déplace la purge avec lui. Je compare les heures, pas les numéros de tour, parce que la direction de course donne le tour du premier. C'est une donnée de plus, que la validation n'utilise pas : ses résultats n'ont pas bougé.

**Les arrêts ratés.** Un arrêt sous drapeau vert est raté s'il coûte plus de 5 s de plus que la perte médiane de la course, hors pénalité : 21 sur 632 chez les pilotes modifiables. Alonso, à Austin en 2026, y perd 29,4 s. Avant, déplacer cet arrêt d'un tour les effaçait, et la stratégie en recevait le mérite. Désormais, ce temps perdu suit l'arrêt de même rang. Une option le retire, et un arrêt supprimé l'emporte avec lui. Comme pour les pénalités, la validation ne s'en sert pas.

**Les tours perdus ou gagnés.** Un pilote finit à son premier passage sur la ligne après l'arrivée du premier. S'il perd ou reprend un tour, un écart en secondes n'a plus de sens. Quand c'est le cas dans la majorité des simulations, le site le dit sur une deuxième ligne et ne donne aucune seconde. Sinon, les secondes ne portent que sur les simulations au même nombre de tours, et l'écran donne la part des autres.

**L'export et le portage.** Chaque course tient dans un fichier de 32 Ko au plus, avec tout ce qu'il faut pour la rejouer sans la base. Le site refait les calculs dans le navigateur, avec un second moteur écrit en TypeScript. Python reste la référence : il écrit les cas que TypeScript doit retrouver.

**L'écran.** La course se joue sur une maquette du circuit, qu'on fait tourner. Chaque voiture a son drapeau, et « Vous » roule à côté du vrai pilote. C'est du SVG, sans bibliothèque 3D : le tracé vient des vraies positions, mais il est à plat. Seul le pont de Suzuka est surélevé, pour montrer quel passage est au-dessus. À Monaco et en Hongrie en 2026, OpenF1 n'a pas de positions utilisables : le tracé vient de 2025.

On fait glisser un arrêt sur la bande des relais, et la réponse change pendant le geste. Le « pourquoi » décompose le gain en pneus, arrêts, trafic et neutralisations, tour par tour, en moyenne sur les simulations. Le double montré sur le circuit suit la simulation du milieu, pas le scénario central : à Suzuka, arrêt au tour 17, le scénario central annonce +4,2 s quand la moyenne est de +0,1 s.

La phrase principale donne toujours les deux côtés : « Norris aurait fait mieux que 2e dans 32 % des simulations, et moins bien dans 35 %. » Un test vérifie qu'elle cite chaque issue, favorable ou non, dès qu'elle atteint 1 %.

**Les deux langues.** Le français garde ses adresses, l'anglais est sous `/en`, et c'est l'adresse qui choisit. Les textes sont dans `site/src/langues/`, un fichier par langue, avec le même type : un texte oublié empêche la compilation. Les raisons écrites par le Python sont traduites à l'affichage. Un test les relit dans le code, et une raison sans traduction s'affiche en français au lieu de bloquer une publication.

**Les trois autres pages.** Courses donne la liste et le niveau de confiance. Méthode explique le principe. Fiabilité reprend cette page en plus court et en langage simple. Tous ses chiffres viennent de `site/public/fiabilite.json`, écrit à partir des CSV : un test change chaque nombre du fichier et vérifie que chacun change à l'écran. Seules les causes des dix pires cas sont écrites à la main, dans `results/v2_validation_pires_causes.csv`.

## Ce que ça donne

### Le verdict, sur 2023 et 2024

34 courses, horizon de 10 tours, intervalles à 95 % calculés en tirant des courses entières :

| Condition fixée d'avance | Cas | Version 1 | Version 2 |
|---|---|---|---|
| C1. Erreur en secondes plus faible que le repère 1 | 839 | −8,4 s [−9,3 ; −7,4], remplie | −8,4 s [−9,3 ; −7,5], remplie |
| C2. L'intervalle à 80 % contient 75 à 85 % des temps réels | 839 | 74,97 % [70,7 ; 78,9], **non remplie** | 77,1 % [72,7 ; 81,2], remplie |
| C3. Pas plus de 0,1 place d'erreur de plus que le repère 1 | 839 | −1,4 place [−1,6 ; −1,2], remplie | −1,4 place [−1,6 ; −1,2], remplie |
| C4. Erreur en secondes plus faible que le repère 2 | 836 | −0,7 s [−1,1 ; −0,4], apport démontré | −0,8 s [−1,1 ; −0,5], apport démontré |

La version 1 échoue encore sur la couverture, cette fois à un cas près : 629 arrêts dans l'intervalle, il en fallait 630. La règle était fixée d'avance, je ne l'arrondis pas.

**La version retenue est la 2.** Son erreur moyenne diffère de celle de la version 1 de −0,06 s [−0,17 ; +0,04]. Le protocole demandait une borne haute d'au plus +0,1 s. Elle ne prévoit donc pas moins bien, mais rien ne montre qu'elle prévoit mieux : son intérêt est dans les intervalles.

| Erreur à 10 tours | Version 2 | Repère 2 | Repère 1 |
|---|---|---|---|
| Secondes, médiane | 2,9 | 3,7 | 12,2 |
| Secondes, moyenne | 4,3 | 5,1 | 12,7 |
| Places, moyenne | 0,7 | 0,8 | 2,1 |

### Ce qui échoue ou reste fragile

- **La couverture passe, sans certitude.** Son intervalle, de 72,7 à 81,2 %, descend sous 75 %. À 3 tours, hors verdict, elle n'est que de 73 % [69 ; 76].
- **Les prévisions sont trop prudentes.** Sur les 192 arrêts hors de l'intervalle, le pilote arrive plus tôt que prévu 141 fois et plus tard 51 fois. L'écart médian est de 1,2 s [0,6 ; 1,6]. Le moteur sous-estime donc un peu ce que rapporte un arrêt.
- **Les VSC seules** restent mal couvertes : 60 % sur 20 cas. Ce défaut était connu et laissé tel quel. Il n'existe que dans le test, où le tour du pilote sous VSC est caché.
- **Spa 2023** : 15 arrêts sur 34 dans l'intervalle, soit 44 %.
- **Ces saisons ont été calmes** : 7 % des cas voient une neutralisation, contre 17 % en 2025 et 2026. La nouvelle file n'est testée que sur 38 cas.

### La couverture par situation

Sans verdict. « SC » compte aussi les drapeaux rouges.

| Situation | Cas | Version 1 | Version 2 |
|---|---|---|---|
| Tous les cas | 839 | 75 % [71 ; 79] | 77 % [73 ; 81] |
| Course solide | 791 | 75 % [70 ; 79] | 76 % [72 ; 81] |
| Course fragile | 48 | 75 % [59 ; 84] | 90 % [82 ; 97] |
| Sans neutralisation | 781 | 76 % [72 ; 80] | 77 % [73 ; 82] |
| Avec neutralisation | 58 | 57 % [42 ; 71] | 76 % [57 ; 94] |
| dont SC | 38 | 58 % [41 ; 70] | 84 % [67 ; 95] |
| dont VSC seule | 20 | 55 % [30 ; 91] | 60 % [31 ; 100] |
| Solide, sans neutralisation | 754 | 76 % [71 ; 80] | 77 % [72 ; 81] |
| Solide, avec neutralisation | 37 | 54 % [35 ; 76] | 68 % [43 ; 96] |
| Fragile, sans neutralisation | 27 | 85 % [75 ; 100] | 89 % [75 ; 100] |
| Fragile, avec neutralisation | 21 | 62 % [33 ; 82] | 90 % [73 ; 100] |
| **Sans les VSC seules** | 819 | 76 % [71 ; 79] | 77 % [73 ; 82] |
| **Sans Spa 2023** | 805 | 76 % [73 ; 80] | 79 % [75 ; 82] |
| **Sans les deux** | 785 | 77 % [73 ; 80] | 79 % [75 ; 82] |

Le gain de la version 2 se voit surtout derrière la safety car, là où la version 1 échouait. Avant de lancer, j'avais écrit que j'attendais environ 76 % hors effet de Spa. J'en mesure 78,5 %.

Sans Spa 2023, la version 1 passerait la condition C2, avec 76,3 %. Ce calcul est publié sans verdict : la course compte, c'était décidé avant.

### Le dosage

Pente du gain observé sur le gain annoncé : 1 veut dire bien dosé, moins de 1 que le moteur exagère.

| Cas | Nombre | Version 1 | Version 2 |
|---|---|---|---|
| Tous | 839 | 0,89 [0,78 ; 0,99] | 0,96 [0,85 ; 1,07] |
| **Sans les passages longs** | 834 | 0,87 [0,77 ; 0,95] | 0,94 [0,84 ; 1,03] |
| Pneus retirés de 15 tours et moins | 262 | 0,79 [0,56 ; 0,99] | 0,90 [0,68 ; 1,08] |
| 16 à 20 | 240 | 0,99 [0,80 ; 1,20] | 1,12 [0,86 ; 1,40] |
| 21 à 26 | 191 | 0,94 [0,72 ; 1,16] | 1,01 [0,78 ; 1,21] |
| 27 et plus | 146 | 0,82 [0,57 ; 0,98] | 0,85 [0,61 ; 1,00] |

C'est la deuxième ligne qui décide, comme prévu au protocole. L'intervalle de la version 2 contient 1 : le site n'écrira pas que les gains annoncés sont exagérés. Pour la version 1, il aurait fallu l'écrire. En moyenne, la version 2 annonce 10,8 s de gain et 11,8 s sont observées.

### Les dix plus grosses erreurs de la version 2

Toutes en 2024, et toutes dans le même sens : le pilote arrive plus tard que prévu.

| Cas | Erreur | Cause probable |
|---|---|---|
| Lawson, Yas Marina, tour 23 | −63 s | Il repasse aux stands dès le tour 24, puis purge un stop and go de 10 s au tour 29 pour être reparti dans des conditions dangereuses |
| Albon, Imola, tour 9 | −60 s | Reparti du premier arrêt en « condition dangereuse », il boucle un tour en 163 s avant de revenir aux stands |
| Albon, Imola, tour 8 | −59 s | Le même incident, vu depuis le premier arrêt |
| Bottas, Sakhir, tour 30 | −54 s | 75 s dans la voie des stands au lieu de 25 |
| Magnussen, Shanghai, tour 17 | −43 s | Accrochage avec Tsunoda, puis nouvel arrêt au tour 27. Le temps réel reste dans l'intervalle, qui est très large |
| Bottas, Melbourne, tour 8 | −31 s | 47 s dans la voie des stands au lieu de 18 |
| Zhou, Melbourne, tour 35 | −28 s | 37 s dans la voie des stands au lieu de 18 |
| Verstappen, Mexico, tour 26 | −26 s | Deux pénalités de 10 s purgées pendant l'arrêt |
| Bottas, Lusail, tour 24 | −23 s | Trois tours lents, en partie sous drapeau bleu, puis la safety car sort pendant le dixième tour : 97,5 s au lieu de 86,5 |
| Alonso, Spielberg, tour 35 | −20 s | Pénalité de 10 s purgée pendant l'arrêt |

Neuf sur dix viennent d'un arrêt raté, d'un accrochage ou d'une pénalité. Aucune ne semble venir de la file derrière la safety car, qui en causait quatre au premier test.

### Les courses les moins bien couvertes

| Course | Cas | Couverture | Plus tôt / plus tard que l'intervalle | Ce que j'en sais |
|---|---|---|---|---|
| Spa 2023 | 34 | 44 % | 18 / 1 | L'averse, mais pas seulement : 7 des 19 cas manqués sont des arrêts des tours 5 à 7, que l'averse ne touche pas directement. Elle a pu gonfler l'usure estimée de toute la course |
| Lusail 2023 | 38 | 58 % | 11 / 5 | Cause non établie |
| Las Vegas 2024 | 34 | 62 % | 10 / 3 | Usure du medium forte et mal mesurée, signalée au contrôle |
| Shanghai 2024 | 16 | 62 % | 5 / 1 | Après la safety car, le peloton roule environ 1,7 s plus vite. Usure du medium forte, signalée au contrôle |
| Hungaroring 2023 | 33 | 67 % | 9 / 2 | Cause non établie |
| Bakou 2024 | 15 | 67 % | 4 / 1 | Cause non établie |

Bakou et Hungaroring sont à égalité. Lusail 2024 aussi, mais avec 3 cas seulement. Trois de ces courses ont une pente que j'avais notée comme forte ou suspecte avant de lancer.

### Les pénalités et le classement

En 2025 et 2026, dans les courses rejouables, 28 arrêts purgent une pénalité chez des pilotes aux données complètes. Pour 19 d'entre eux, le pilote est modifiable ; les 9 autres ont une gomme sans pente estimée. La durée d'immobilisation, ou le temps passé dans la voie des stands quand OpenF1 ne la donne pas, les confirme tous. Le détail est dans `results/penalites.csv`.

J'ajoute ensuite les pénalités non purgées au temps final, et je compare au classement officiel. Sur les 40 courses rejouables, 19 avaient au moins une place fausse. Il en reste 9 :

| Course | Pilote en cause | Ce qui s'est passé |
|---|---|---|
| Singapour 2025 | Hamilton | 5 s ajoutées après l'arrivée |
| Miami 2026 | Leclerc | 20 s ajoutées après l'arrivée |
| Monaco 2026 | Pérez | 10 s ajoutées après l'arrivée |
| Barcelone 2026 | Colapinto | Enquête après l'arrivée pour un drapeau jaune. OpenF1 ne donne pas l'écart d'un pilote à un tour, je ne peux donc pas chiffrer la sanction |
| Silverstone 2026 | Sainz | Un tour de moins, après enquête sur une infraction derrière la safety car |
| Bakou 2026 | Bortoleto | 10 s ajoutées après l'arrivée |
| Bakou 2026 | Russell et Verstappen | 0,003 s entre eux dans mes heures, 0,196 s à l'officiel : mes heures ne sont pas assez précises |
| Mexico 2026 | Piastri, Colapinto, Gasly | 10, 10 et 30 s ajoutées après l'arrivée |
| Singapour 2026 | Bottas | 18e des pilotes à l'arrivée, 19e officiel : Albon a abandonné, mais il avait assez roulé pour être classé devant lui |
| Abou Dhabi 2026 | Norris | 5 s ajoutées après l'arrivée |

Les sanctions d'après-course n'apparaissent pas dans les messages : je les lis dans l'écart officiel. Je ne les force pas dans le calcul. Le site garde la place officielle et signale l'écart ; un test vérifie qu'aucun n'est oublié. La liste complète, avec les pilotes simplement décalés, est dans `results/classements.csv`.

### Les deux moteurs

| Contrôle | Résultat |
|---|---|
| Moteur Python nourri par le seul fichier exporté, contre la base : 562 pilotes, vrai plan et arrêt déplacé | écart maximal 0,0 s |
| TypeScript contre Python : 95 scénarios, au centre puis avec 5 tirages fixés | écart maximal 0,0 s, mêmes places, mêmes tours |
| Médiane, intervalle et tours changés sur 1 000 tirages, 14 scénarios, chaque moteur avec ses propres tirages | mêmes valeurs, au hasard des tirages près |
| Causes du gain : leur somme, à chaque simulation des 95 scénarios | le gain, à la microseconde |
| Temps pour 1 000 tirages en TypeScript, causes comprises | 18 ms, 29 ms au pire |
| Le même dans Chromium, processeur ralenti 4 fois | 55 à 98 ms, 119 ms au plus pour le premier calcul |

Les heures sont arrondies à la microseconde dans les deux moteurs, ce qui explique un écart nul. Les temps sont mesurés sur mon Mac, pas encore sur un vrai téléphone.

### La version 1, sur 2025 et 2026

C'est le premier test, celui qui a montré les défauts à corriger.

#### Le verdict

À 10 tours, avec des intervalles à 95 % calculés en tirant des courses entières :

| Condition fixée d'avance | Cas | Résultat | Verdict |
|---|---|---|---|
| C1. Erreur en secondes plus faible que le repère 1 | 739 | −6,1 s [−7,0 ; −5,2] | remplie |
| C2. L'intervalle à 80 % contient 75 à 85 % des temps réels | 739 | 71,2 % [66,7 ; 75,4] | **non remplie** |
| C3. Pas plus de 0,1 place d'erreur de plus que le repère 1 | 739 | −1,0 place [−1,2 ; −0,8] | remplie |
| C4. Erreur en secondes plus faible que le repère 2 | 732 | −0,5 s [−0,9 ; −0,2] | apport démontré |

Les trois premières conditions étaient toutes nécessaires : la validation n'est pas réussie. Avec cette version, le site aurait dû afficher la couverture mesurée, 71 %, à la place de « 80 % ». La quatrième dit ce que le site a le droit d'écrire sur l'apport du modèle.

Sept cas sortent de C4 parce que leur course n'a pas trois autres arrêts mesurables : Zandvoort 2025 (3), Bakou (2), Monza (1) et Shanghai (1) en 2026.

| Erreur à 10 tours | Moteur | Repère 2 | Repère 1 |
|---|---|---|---|
| Secondes, médiane | 3,1 | 3,7 | 10,4 |
| Secondes, moyenne | 7,6 | 8,0 | 13,7 |
| Places, moyenne | 0,6 | 0,8 | 1,6 |

L'avantage sur le repère 2 est réel mais mince. Il se voit en 2025 (−0,7 s [−1,1 ; −0,3]), pas en 2026 seule (−0,3 s [−0,9 ; +0,3]). Et C4 juge le moteur entier : une partie du gain peut venir du trafic et des duels, pas seulement des pneus.

#### Pourquoi la couverture manque

Sur 739 cas, 213 tombent hors de l'intervalle. Deux causes ressortent des analyses prévues au protocole :
- **Les neutralisations.** Quand une safety car ou une VSC survient dans les 10 tours, l'intervalle ne contient plus que 50 % des temps réels (123 cas), contre 75 % sinon (616 cas). Derrière la safety car (40 cas, 40 %), le moteur donne une heure presque sans marge. Mais 83 de ces 123 cas sont de simples VSC (55 %) : le pilote y reçoit le tour médian du plateau, alors que chaque voiture subit une durée de VSC différente. Ce second défaut est propre au test : sur le site, le vrai tour du pilote est connu.
- **Les courses fragiles.** 60 % [47 ; 75], contre 73 % [69 ; 77] pour les courses solides.

#### Les dix plus grosses erreurs

Un signe moins veut dire que le pilote est arrivé plus tard que prévu.

| Cas | Erreur | Ce qui s'est passé |
|---|---|---|
| Stroll, Melbourne 2026, tour 26 | −1 091 s | Il s'arrête à nouveau au tour 34 et ce tour dure 1 168 s. Le moteur connaît ce changement de pneus, pas sa durée |
| Albon, Barcelone 2026, tour 29 | −748 s | 778 s dans la voie des stands à l'arrêt suivant |
| Sainz, Monaco 2026, tour 52 | −83 s | Safety car. Prévu 9e au lieu de 11e, juste derrière Lawson, qui est 84 s devant lui |
| Antonelli, Silverstone 2026, tour 35 | −72 s | Deux autres passages aux stands, de 41 et 34 s. Le second, sans changement de pneus, n'est pas dans son plan |
| Bottas, Bakou 2026, tour 26 | +64 s | Safety car. La direction de course l'autorise à reprendre son tour de retard, le moteur ne le sait pas |
| Hülkenberg, Barcelone 2025, tour 45 | −63 s | Safety car. Prévu 7e au lieu de 8e, juste derrière Hamilton, qui est 64 s devant lui |
| Pérez, Kuala Lumpur 2026, tour 18 | +50 s | Ses tours de référence datent en partie des tours 6 à 8, sous drapeau jaune, 10 s plus lents que la suite |
| Pérez, Kuala Lumpur 2026, tour 39 | −39 s | VSC puis safety car, avec un tour de retard repris en cours de route |
| Colapinto, Monaco 2025, tour 13 | +37 s | Bloqué à moins d'une seconde d'Antonelli à 80,9 s par tour, il tourne en 75,4 s une fois libéré |
| Alonso, Austin 2026, tour 42 | −36 s | 40 s dans la voie des stands au lieu de 24, puis un rythme plus lent |

Elles se rangent en trois familles :
- **Quatre incidents que personne ne pouvait prévoir** à l'arrêt : Stroll, Albon, Antonelli, Alonso.
- **Quatre défauts du moteur derrière la safety car** : Sainz, Bottas, Hülkenberg, Pérez. Il colle la voiture derrière celle qui la précède au classement, même quand celle-ci a un tour d'avance. Une place d'erreur vaut alors 60 à 80 s.
- **Deux rythmes de référence trompeurs** : Pérez et Colapinto. Le moteur retire environ 0,3 s par tour pour l'air sale ; rester bloqué à Monaco coûte bien plus.

#### Le dosage

Le moteur annonce en moyenne 9,8 s de gain sur le rythme constant, et 7,5 s sont observées. La pente du gain observé sur le gain annoncé est de 0,66 [−0,15 ; 1,62] : la mesure prévue au protocole ne conclut pas, parce que les deux réparations de Stroll et d'Albon l'écrasent.

| Pneus retirés | Cas | Gain annoncé | Gain observé | Pente |
|---|---|---|---|---|
| 15 tours et moins | 159 | 7,1 s | −2,6 s | −0,96 [−5,83 ; 4,66] |
| 16 à 20 | 181 | 8,3 s | 9,0 s | 0,95 [0,55 ; 1,35] |
| 21 à 26 | 209 | 11,3 s | 12,2 s | 0,47 [−0,12 ; 0,90] |
| 27 et plus | 190 | 11,7 s | 9,3 s | 0,52 [0,09 ; 1,00] |

*Après coup, hors protocole* (`scripts/explorer_validation_rejeu.py`) : sans ces deux cas, la pente est de 0,60 [0,40 ; 0,81]. Le gain moyen est alors juste, à 0,2 s près, mais les écarts entre cas sont exagérés. Un gain annoncé très au-dessus de la moyenne doit donc être lu avec prudence. J'ai choisi de retirer ces cas après avoir vu les résultats : c'est une piste, pas une preuve.

#### Les undercuts

Sur 66 tentatives évaluées parmi les 68 (deux de Spa 2026 n'ont pas assez d'arrêts mesurés), dont 63 sans neutralisation, le moteur fait jeu égal avec le [simulateur d'undercut](../undercut/README.md) : score de Brier de 0,225 contre 0,230, écart de −0,005 [−0,045 ; +0,036]. Face au taux de réussite de l'autre saison (0,252), l'avantage n'est pas démontré non plus. Avec si peu de cas, ce test ne départage personne.

### Ce que le site pourra affirmer

Le site utilise la version 2, et les quatre conditions sont remplies pour elle. Il a donc le droit d'afficher un gain en secondes, une place et un intervalle à 80 %.

- Sur de vrais arrêts, le moteur prévoit l'heure de passage 10 tours plus tard avec une erreur médiane de 2,9 s, contre 12,2 s pour un rythme constant.
- Le modèle apporte plus qu'une moyenne : 0,8 s d'erreur en moins que le gain moyen des autres pilotes. À écrire avec sa taille, qui est petite.
- Une place, avec 0,7 place d'erreur moyenne à 10 tours.
- Un intervalle « 80 % ». Sur 839 vrais arrêts, il contenait la vérité 77 fois sur 100.

### Ce qu'il ne pourra pas affirmer

- **« Norris aurait gagné. »** L'erreur médiane à 10 tours, 2,9 s, dépasse le double de son retard à l'arrivée, 1,3 s. Le site peut dire : « Si les autres n'avaient rien changé, Norris finit premier dans 31 % des simulations » (32 % en version 1).
- **Que ces 31 % sont une probabilité vérifiée.** J'ai testé la place médiane, pas les pourcentages.
- **La place à l'arrivée.** Le test s'arrête 10 tours après l'arrêt.
- **Que le moteur vaut autant pour les voitures de 2026.** 2023 et 2024 le valident pour les voitures d'avant. La confirmation viendra des courses de 2027.
- **Un résultat après une safety car avec la même confiance.** La couverture y est bonne, mais sur 38 cas seulement.
- **Que les rivaux n'auraient pas réagi.** Ils sont figés dans leur vraie course.
- **Qu'un gain vient de la stratégie quand le vrai arrêt était raté.** Le temps perdu suit l'arrêt. Si on choisit de le retirer, il a sa propre ligne dans les causes.

## Ce que j'en retiens

- **La bonne question n'était pas l'arrêt, mais le dépassement.** En passant d'un seuil choisi à la main à une chance mesurée, la réponse sur Suzuka passe de 62 à 32 %.
- **Le repère compte autant que le modèle.** Contre un rythme constant, le moteur paraît excellent. Contre une simple moyenne des autres pilotes, il ne gagne qu'une demi-seconde.
- **Écrire le critère avant m'a obligé à publier un échec.** En version 1, sans neutralisation, la couverture est de 75 %, dans la cible. J'aurais pu trouver après coup une bonne raison de ne garder que ces cas.
- **Les erreurs les plus grosses ne sont pas les plus instructives.** Un arrêt de 13 minutes n'apprend rien sur le modèle. Une place d'erreur derrière la safety car montre un vrai défaut, et c'est ce défaut que la version 2 corrige.
- **Des données que je n'avais pas regardées valent plus qu'un réglage de plus.** Sur 2025 et 2026, je n'aurais jamais su si la version 2 était meilleure ou seulement ajustée à ces courses.

## Limites

- **Il n'y a plus de données neuves.** 2023 et 2024 ont servi. Une version 3 devrait attendre les courses de 2027.
- **Les prévisions restent un peu trop prudentes**, d'environ une seconde à 10 tours. Le protocole m'interdit de corriger le moteur après coup.
- **Les pénalités des autres restent dans les pertes aux stands.** Quand je déplace un arrêt, sa durée est tirée parmi les arrêts mesurés de la course, et 32 sur 851 contiennent une pénalité. La médiane bouge de 0,4 s au plus. Mais les tirages les plus lents sont trop pessimistes sur quelques courses : à Interlagos 2025, la perte dépassée une fois sur dix monte de 7 s. Les retirer changerait le moteur validé.
- **Les pourcentages bougent d'une graine à l'autre**, de 1 à 3 points pour 1 000 tirages. Le site garde une graine fixe : le même scénario redonne le même chiffre.
- **La fin d'un tour repris n'est pas simulée.** Quand un pilote reprend un tour, je connais sa place à la fin de son dernier vrai tour, pas ce qu'il fait dans le tour de plus.
- **Un pilote qui purge sans changer de pneus n'est pas modifiable** : Hülkenberg, à Mexico en 2026.
- **Le test n'est pas la situation du site.** Il cache le rythme futur du pilote, que le site connaît. Il porte sur de vrais arrêts, faits au moment choisi par l'équipe, pas sur des arrêts imaginaires.
- **Les rivaux portent une trace du pilote.** Leur course réelle dépend un peu de ce qu'il a fait.
- **Toutes les courses ne sont pas rejouables.** En 2025 et 2026, 29 sont solides, 11 fragiles, 7 indisponibles. À Kuala Lumpur 2026, classée fragile, aucun pilote n'est modifiable : il a plu au début, et les pneus sont souvent inconnus. Un pilote qui a abandonné, dont les pneus sont inconnus ou dont l'arrêt a été une réparation n'est pas modifiable.

## La mise à jour automatique

Quatre fois par jour, à 5 h 13, 11 h 13, 17 h 13 et 23 h 13 UTC, [GitHub lance un programme](../../../../.github/workflows/paddock-courses.yml) qui cherche un Grand Prix terminé depuis au moins 6 heures et absent du site. Avec le calendrier de 2027 et des passages à l'heure, une course paraît environ 6 à 11 heures après l'arrivée prévue. Ce délai n'est pas garanti : GitHub peut retarder un passage de plusieurs heures, ou le sauter. Les sprints et les courses annulées sont ignorés.

**Ce qu'il charge.** La course seule, dans une base temporaire. S'il manque la perte aux stands ou le tracé, il charge aussi le même circuit une saison plus tôt, en passant les éditions annulées. Il fait environ 28 requêtes par minute, sous la limite gratuite d'OpenF1 (30).

**Les paramètres.** Une course de 2027 prend ceux de `results/parametres_2027.csv`, figés avant la saison. Les courses de 2025 et 2026 gardent les leurs. Chaque course de 2027 ajoute ses cas au [test de confirmation](protocole_2027.md).

**Ce qu'il vérifie avant de publier** :
- le format du fichier ;
- les pilotes, le nombre de tours et les places, comparés au classement officiel : un écart doit avoir une explication ;
- chaque message de safety car, de VSC ou de drapeau rouge, qui doit correspondre à une neutralisation, sans libellé inconnu ;
- le vrai plan, qui doit redonner exactement la vraie course ;
- tous les tests du site, puis les mêmes heures en Python et en TypeScript sur des scénarios de cette course.

Sur les 87 courses de 2023 à 2026, ces règles sur le classement et les messages en auraient bloqué deux : Monza 2023, où il manque un tour à sept pilotes, et Spielberg 2023, dont sept places restent inexpliquées.

**Si tout passe**, il commite le fichier sur `main`, et Vercel met le site à jour. Une course sous la pluie, ou dont l'usure n'est pas mesurable, est publiée en consultation seule. Pendant 7 jours, il relit la course et publie les corrections d'OpenF1 et des commissaires. Sans changement, il ne commite rien. **Sinon**, rien n'est publié et il réessaie au passage suivant, pendant 30 jours. Un contrôle qui échoue ouvre un ticket dès le premier passage, avec la raison. Des données absentes en ouvrent un seulement au bout de 3 jours.

**Quand il manque des pneus.** Si plus de 3 pilotes classés ont des pneus inconnus, la course attend les corrections d'OpenF1 jusqu'à 3 jours, puis elle est publiée telle quelle : sans ces relais, l'usure est mesurée sur moins de tours. Parmi les 47 courses de 2025 et 2026, Spa 2025, Melbourne 2026 et Kuala Lumpur 2026 auraient attendu.

```bash
gh workflow run paddock-courses.yml                              # un vrai passage, tout de suite
gh workflow run paddock-courses.yml -f date=2026-12-07T10:13Z    # une répétition à cette date, rien n'est publié
gh workflow enable paddock-courses.yml                           # le réactiver
python -m paddock actualiser --date 2026-12-07T10:13Z            # le même programme, sur ma machine
```

**Ce qu'il faut surveiller.** GitHub désactive les tâches planifiées d'un dépôt public après 60 jours sans activité : c'est à vérifier avant chaque début de saison. Un circuit que je n'ai pas traduit garde son nom d'origine, et le commit le signale.

## Lancer le projet

Depuis `projets/paddock/`, avec la base chargée (voir le [README de Paddock](../../README.md)) :

```bash
python -m paddock rejeu --saison 2025 --courses Suzuka --pilote NOR --arrets 18   # un scénario
python -m paddock rejeu --saison 2026 --courses Austin --pilote ALO --arrets 28 41 --arret-normal   # sans l'arrêt raté
python -m paddock rejeu calibrer                  # paramètres communs et cas de Suzuka
python -m paddock rejeu valider                   # la validation de la version 1, sur dix cœurs en 8 s
python -m paddock rejeu figure                    # la figure de cette page
python -m paddock rejeu classer                   # les pénalités et les classements
python -m paddock rejeu figer                    # les paramètres figés pour 2023 et 2024, et pour 2027
python -m paddock exporter                        # les fichiers du site, en 3 s (courses choisies dans site/publication.json)
python -m paddock actualiser                      # ajoute les courses terminées, comme le fait GitHub
python scripts/ecrire_parite.py                   # les cas de référence du moteur TypeScript
python scripts/explorer_validation_rejeu.py       # version 1 : les calculs faits après coup
python scripts/explorer_validation_v2.py          # version 2 : sans Spa 2023, et par course
```

Un scénario utilise la version 2 ; `--version 1` redonne l'ancien moteur. La validation de la version 2 lit une base à part, chargée comme l'explique le [contrôle des données](controle_2023_2024.md) :

```bash
DATABASE_URL=sqlite:///data/paddock_2023_2024.db python -m paddock rejeu valider-v2
```

Le site demande Node 24, dans `site/` seulement :

```bash
cd site
npm ci
npm run ouvrir        # construit le site et l'ouvre sur http://localhost:4173
npm run telephone     # le même, visible des appareils du même wifi, à l'adresse « Network » affichée
npm test              # parité avec Python, causes, format des fichiers, plans refusés, textes, page Fiabilité
npm run mesurer       # temps de calcul
```

Tout s'écrit dans `docs/rejeu/results/`. Les tirages ont une graine fixe : relancer la validation doit redonner les mêmes fichiers.

Pour retirer une course du site et de l'historique : [retrait.md](retrait.md).

## Stack

- Python 3.14, numpy et pandas pour le moteur et ses tirages
- statsmodels pour l'usure des pneus, scipy pour la régression des dépassements
- matplotlib pour la figure
- TypeScript pour le moteur du navigateur, dans un Web Worker, et React pour l'écran, sans bibliothèque de graphiques
- Vite et Vitest pour le construire et le tester ; police Sofia Sans, libre
- JSON Schema pour le format des fichiers, vérifié des deux côtés
- pytest

## Statut

En cours. La version 2 du moteur Python a passé la validation. Les courses sont exportées, le moteur TypeScript donne les mêmes résultats, et le site a ses quatre pages. Les courses de 2027 s'ajoutent toutes seules, et servent à [confirmer le moteur](protocole_2027.md) sur les nouvelles voitures.

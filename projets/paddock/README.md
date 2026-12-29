# Paddock

![Python 3.14](https://img.shields.io/badge/python-3.14-3572a5)
![360 tests](https://img.shields.io/badge/tests-360%20r%C3%A9ussis-2da44e)
![Données OpenF1](https://img.shields.io/badge/donn%C3%A9es-OpenF1-e10600)
![47 Grands Prix](https://img.shields.io/badge/Grands%20Prix-47%20%282025--2026%29-6e7781)

**Le site : [paddock-rejeu.vercel.app](https://paddock-rejeu.vercel.app)**. On y déplace l'arrêt d'un pilote dans une vraie course, et on voit où il aurait fini. Il existe aussi [en anglais](https://paddock-rejeu.vercel.app/en).

[![L'écran Rejouer : l'arrêt de Norris à Suzuka en 2025, avancé du tour 21 au tour 17](docs/rejeu/ecran_rejouer.png)](https://paddock-rejeu.vercel.app)

*Norris à Suzuka en 2025, arrêté quatre tours plus tôt ([Rejeu](docs/rejeu/README.md)).*

Mon hub d'analyse de la Formule 1, construit sur les données publiques d'OpenF1. Une seule base, chargée course par course, et cinq études qui s'appuient dessus : la dégradation des pneus et le choix du nombre d'arrêts, le risque d'un undercut, l'usure des pneus dans un duel, la carte de vitesse d'un tour et un tableau de bord qui rejoue les courses. Une sixième, le rejeu, a donné le site.

![Vitesse sur le tour de qualification de Verstappen à Monza 2025](docs/carte/monza_2025_ver_carte_vitesse.png)

*Le tour de qualification de Verstappen à Monza 2025, coloré selon la vitesse ([Carte de vitesse](docs/carte/README.md)).*

## Pourquoi ce projet

Ces cinq études sont nées l'une après l'autre, comme des projets séparés. Le deuxième réutilisait le code du premier, le troisième celui des deux premiers. À la fin, j'avais trois bases SQLite, trois copies du même client OpenF1, des listes de courses écrites en dur et des rustines pour que chaque projet garde ses données chez lui. Ajouter une course voulait dire tout recharger, projet par projet.

Je veux continuer à ajouter des courses, des saisons et des analyses. J'ai donc réuni les cinq projets dans un seul hub, avec une règle : aucun chiffre déjà publié ne devait bouger sans raison. À chaque étape, j'ai relancé les tests, régénéré tous les résultats et vérifié qu'ils étaient identiques, fichier par fichier.

## Ce qu'il y a dedans

<table>
  <tr>
    <td align="center" width="33%"><a href="docs/carte/README.md"><img src="docs/carte/monza_2025_ver_carte_zones.png" alt="Zones de freinage et sections rapides à Monza" height="170"></a><br><b><a href="docs/carte/README.md">Carte de vitesse</a></b><br>À quelle vitesse roule une F1 sur un tour ?</td>
    <td align="center" width="33%"><a href="docs/pneus/README.md"><img src="docs/pneus/hungaroring_2025_nor_pia_decomposition.png" alt="Décomposition de l'écart entre Norris et Piastri" height="170"></a><br><b><a href="docs/pneus/README.md">Usure des pneus</a></b><br>Les deux arrêts ont-ils coûté du temps à Piastri ?</td>
    <td align="center" width="33%"><a href="docs/strategie/README.md"><img src="docs/strategie/degradation.png" alt="Dégradation des pneus par course" height="170"></a><br><b><a href="docs/strategie/README.md">Moteur de stratégie</a></b><br>Usure des pneus, 1 ou 2 arrêts ?</td>
  </tr>
  <tr>
    <td align="center"><a href="docs/undercut/README.md"><img src="docs/undercut/decision_map.png" alt="Carte de décision de l'undercut" height="170"></a><br><b><a href="docs/undercut/README.md">Risque d'undercut</a></b><br>Quelle chance de réussir, quel risque ?</td>
    <td align="center"><a href="docs/tableau/README.md"><img src="docs/tableau/vue_ensemble.png" alt="Vue d'ensemble du tableau de bord" height="170"></a><br><b><a href="docs/tableau/README.md">Tableau de bord</a></b><br>Chaque modèle, tour par tour, sur une vraie course</td>
    <td align="center"><a href="docs/rejeu/README.md"><img src="docs/rejeu/validation.png" alt="Erreur du moteur de rejeu et couverture de son intervalle" height="170"></a><br><b><a href="docs/rejeu/README.md">Rejeu</a></b><br>Et si l'arrêt avait eu lieu plus tôt ?</td>
  </tr>
</table>

On peut les lire dans cet ordre, du plus simple au plus complet :

| Module | La question | Données | Ce que ça donne |
|---|---|---|---|
| [Carte de vitesse](docs/carte/README.md) | À quelle vitesse roule une F1 sur un tour ? | Un tour de qualification, Monza 2025 | 348 km/h au maximum, 78,1 % du temps à fond, 6 zones de freinage |
| [Usure des pneus](docs/pneus/README.md) | La stratégie à deux arrêts a-t-elle coûté du temps à Piastri en Hongrie ? | Une course, deux pilotes | Les données ne permettent pas de le dire, et la page explique pourquoi |
| [Moteur de stratégie](docs/strategie/README.md) | À quelle vitesse les pneus s'usent-ils, et vaut-il mieux 1 ou 2 arrêts ? | 4 Grands Prix 2025 | Le modèle retrouve la stratégie dominante sur 3 courses ; en Hongrie, il ne tranche pas |
| [Risque d'undercut](docs/undercut/README.md) | Quelle chance a un undercut de réussir, et que risque-t-on ? | Les 24 Grands Prix 2025 | À pneus du même âge, plus d'une chance sur deux sous 0,75 à 1 s d'écart à Bahreïn, en Espagne et en Hongrie, sous 0,25 à 0,5 s seulement à Monza |
| [Tableau de bord](docs/tableau/README.md) | Que dit chaque modèle, tour par tour, sur une vraie course ? | Toute course chargée (47 Grands Prix, 2025 et 2026) | Chaque enseignement s'affiche avec son incertitude, ou avec un « données insuffisantes » |
| [Rejeu](docs/rejeu/README.md) | Où aurait fini un pilote avec un autre arrêt ? | 47 Grands Prix 2025 et 2026, testé sur ceux de 2023 et 2024 | Quatre conditions fixées d'avance, remplies : l'intervalle à 80 % contient 77 % des temps réels |

Chaque module garde sa page, avec sa démarche, ses résultats et ses limites.

**Le tableau de bord en images.** Rejeu de la Hongrie 2025 : la vue d'ensemble et la stratégie. Le curseur « tour courant » arrête toutes les vues au tour choisi. Les autres pages sont sur [sa page](docs/tableau/README.md).

<table>
  <tr>
    <td><img src="docs/tableau/vue_ensemble.png" alt="Tableau de bord, vue d'ensemble de la Hongrie 2025"></td>
    <td><img src="docs/tableau/strategie.png" alt="Tableau de bord, page Stratégie de la Hongrie 2025"></td>
  </tr>
</table>

## Ce que j'ai fait

**Le socle commun** (`src/paddock/socle/`). C'est le code que le moteur de stratégie avait écrit pour lui seul, et que les autres modules réutilisaient en le détournant. Il est maintenant partagé :
- un seul client OpenF1, avec un seul cache disque (`data/raw/`) et la limite de débit de l'API ;
- l'ingestion d'une course et le nettoyage des tours (safety cars, trafic, tours aberrants, carburant) ;
- le schéma SQL et l'accès à la base ;
- le style commun des figures (`socle/couleurs.py`, `socle/style.py`) : les mêmes couleurs de gommes partout, inspirées de Pirelli et lisibles par les daltoniens, avec une forme par gomme, le même format de titre et la virgule décimale. Les pilotes prennent la couleur de leur écurie ; un coéquipier, ou une écurie de teinte voisine, passe en plus foncé et en pointillé.

**Une base unique, qui grandit course par course** (`data/paddock.db`). `python -m paddock charger` ajoute une course, ou la remplace si elle y est déjà, sans toucher aux autres. Le schéma ne contient plus aucun `DROP TABLE`. Recharger une course supprime ses lignes et insère les nouvelles dans la même transaction : si quelque chose échoue, l'ancienne version reste. Chaque course chargée reçoit aussi la météo, le classement officiel, les contrôles de cohérence du tableau de bord, la couleur de chaque écurie et le tracé du circuit (positions et vitesse le long du tour le plus rapide, 2 requêtes de plus à OpenF1). Quand OpenF1 n'a pas les positions d'une course (Monaco 2026), le tracé vient du même circuit, une autre saison, et le tableau de bord le dit. Une colonne ajoutée plus tard, comme la couleur des écuries, arrive dans une base existante par `ALTER TABLE`, sans rien supprimer.

```mermaid
flowchart LR
    A["OpenF1<br/>API publique"] --> B[("Cache<br/>data/raw/")]
    B --> C["Socle<br/>ingestion, nettoyage,<br/>météo, classement, contrôles"]
    C --> D[("data/paddock.db<br/>47 Grands Prix")]
    D -- "copie des courses étudiées" --> E["Moteur de stratégie"]
    D -- "copie de la saison" --> F["Risque d'undercut"]
    D -- "copie de la course affichée" --> G["Tableau de bord"]
    B -- "lecture directe" --> H["Carte de vitesse"]
    B -- "lecture directe" --> I["Usure des pneus"]
    classDef stockage fill:#ddf4ff,stroke:#0969da,color:#1f2328
    class B,D stockage
```

**Une sélection par analyse.** Le code des analyses suppose une seule saison et une course par circuit : les requêtes regroupent par circuit. Plutôt que de réécrire des dizaines de requêtes, chaque analyse travaille sur une copie des courses qu'elle étudie, tirée de la base unique. Cette copie a exactement la forme des anciennes bases de chaque projet, avec les mêmes lignes dans le même ordre. Le code des analyses n'a donc pas changé, et j'ai pu vérifier l'équivalence ligne par ligne.

**Une seule commande** (`python -m paddock`), un seul paquet Python, un seul environnement et une seule suite de tests.

**Deux nettoyages des tours, gardés après mesure.** L'usure des pneus a son propre nettoyage, plus fin que celui du socle. Il mesure le trafic par l'écart réel sur la ligne, retardataires compris, au lieu de l'écart au classement. Il retire aussi les tours annulés pour limites de piste et les tours sous la pluie d'après la météo, et il cherche les tours aberrants dans le relais plutôt que sur toute la course. Avant de choisir, j'ai comparé les deux sur les 47 courses chargées (`scripts/comparer_nettoyages.py`, résultats dans `docs/nettoyages/`) :
- ils gardent les mêmes tours à 79 % ; celui de l'usure des pneus en garde moins (42 % des tours contre 51 %), surtout à cause du trafic mesuré sur la ligne ;
- avec le même modèle, les pentes de dégradation diffèrent de 0,0064 s/tour en valeur médiane, moins que leur erreur standard médiane (0,009) ; sur les quatre courses publiées du moteur de stratégie, l'écart va jusqu'à 0,014 s/tour, et les intervalles se recouvrent toujours ;
- quatre écarts seulement dépassent deux erreurs standard ; les deux grands viennent de courses mouillées ou mêlées, Silverstone 2025 et Kuala Lumpur 2026, où les pentes sont absurdes (jusqu'à −0,43 s/tour) ;
- dans l'étude des pneus, changer le nettoyage déplace la pente de 0,001 à 0,01 s/tour, changer l'hypothèse de carburant de 0,03 à 0,04 s/tour.

Le choix du nettoyage pèse donc peu à côté du carburant. Unifier aurait modifié des chiffres publiés sans rien changer aux conclusions. Chaque nettoyage garde son rôle : celui du socle pour les analyses sur une saison, celui de l'usure des pneus pour l'étude fine d'un duel. Le script se relance après chaque nouvelle saison.

## Ce que ça donne

La fusion s'est faite en quatre étapes, avec le même contrôle à chaque fois : tous les tests, puis tous les résultats régénérés et comparés aux versions publiées.

| Étape | Ce qui change | Contrôle |
|---|---|---|
| 1. Déménagement | Les 5 projets deviennent des sous-paquets de `paddock`, seuls les imports changent | Les 51 fichiers de résultats et figures identiques à l'octet près |
| 2. Socle commun | Un seul client OpenF1, un seul cache, les rustines deviennent des options de l'ingestion | Identique, sauf le moteur de stratégie (voir ci-dessous) |
| 3. Base unique | `data/paddock.db` chargée course par course, une sélection par analyse | Les 3 sélections identiques ligne à ligne aux anciennes bases ; résultats identiques |
| 4. Hub | Une seule commande, ces pages, suppression des anciens dossiers | 114 tests verts |

Avant : 3 bases, 5 caches (157 Mo au total, avec des doublons), 5 environnements Python (environ 2 Go). Après : 1 base de 11 Mo pour les 24 courses de 2025, 1 cache de 108 Mo, 1 environnement.

## Ce que j'en retiens

- **Un cache n'est pas une vérité figée.** En fusionnant les caches, j'ai trouvé deux versions des relais pour quatre courses. OpenF1 avait corrigé l'âge au départ de 5 relais (des pneus déjà utilisés, comptés comme neufs) entre le 28 et le 29 octobre 2026. Le moteur de stratégie avait téléchargé ses données juste avant. Un cache unique ne garde qu'une version : j'ai pris la corrigée, régénéré les résultats du moteur et mis à jour les chiffres de sa page. Aucune conclusion ne change. Sans la fusion, je ne l'aurais jamais vu.
- **Comparer les résultats à l'octet près rend le travail de fond sûr.** Les cinq projets se régénéraient déjà à l'identique depuis leur cache, figures comprises. Ça m'a permis de déplacer beaucoup de code en sachant exactement quand un chiffre bougeait, et pourquoi.
- **Les libellés d'OpenF1 changent d'une saison à l'autre.** En 2026, la direction de course écrit « VSC DEPLOYED » au lieu de « VIRTUAL SAFETY CAR DEPLOYED ». Le code prenait donc chaque VSC pour une safety car, qui restait ouverte jusqu'au message de rentrée suivant : 4 725 tours de 2026 passaient pour des tours sous safety car, contre 1 429 en réalité (plus 1 101 sous VSC et 150 sous drapeau rouge). Rien ne plantait. Je l'ai vu en lançant l'undercut sur 2026, qui ne trouvait aucune VSC dans toute la saison. 2025 n'est pas touchée : ses données sont identiques ligne à ligne après le correctif. Le drapeau rouge a changé aussi : en 2026, il n'est plus qu'un message, « RED FLAG - RACE SUSPENDED ». Quatre interruptions (Monaco, Zandvoort, Monza, Mexico) passaient pour des safety cars ou des jaunes. À Mexico, la safety car restait même ouverte longtemps après la reprise, ce qui écartait 58 tours propres.
- **Un relais d'OpenF1 n'est pas toujours un train de pneus.** Quand la safety car fait passer le peloton par la voie des stands, OpenF1 ouvre un nouveau relais à chaque tour. J'ai réuni 151 morceaux sur 17 courses, quand la gomme est la même et que l'âge se suit, ou quand un relais d'un tour n'est séparé de son voisin par aucun passage aux stands. Les vrais changements restent, même ceux qu'OpenF1 n'a pas enregistrés comme arrêts.
- **Une donnée fausse se voit moins qu'une donnée absente.** Quand OpenF1 oublie un relais ou le date mal, l'âge des pneus continue de monter et le tour paraît normal. À Spa 2025, il donnait les slicks dès le tour 2 alors que le plateau roulait encore en intermédiaires. Je ne devine ni la gomme ni l'âge : 784 tours propres sur 27 660 sont maintenant écartés, sur 14 courses. Les pentes de Singapour, d'Abou Dhabi ou de Kuala Lumpur 2026 montent nettement.
- **Le plus gros reste à faire, c'est l'hypothèse « une saison par analyse ».** La copie par analyse la contourne proprement, mais une étude qui compare Monza 2024 et Monza 2025 demandera de revoir les requêtes.

## Limites

- **Une saison à la fois.** Chaque analyse travaille sur une seule saison, et identifie une course par son circuit.
- **Sans `--sortie`, les analyses écrivent dans `docs/<module>/`.** C'est ce qui régénère les pages publiées. Lancer une autre saison sans `--sortie` les remplace : git garde l'ancienne version, mais il faut le savoir.
- **Les graphiques sont mis en page pour les courses publiées.** Sur d'autres courses, ils s'adaptent au nombre de circuits, mais je ne les ai vérifiés à l'œil que sur 2026.
- **Deux nettoyages des tours coexistent, par choix.** Celui du socle (moteur de stratégie, undercut, tableau de bord) et celui de l'usure des pneus. L'écart mesuré est plus petit que l'incertitude des pentes, sauf sur les courses mouillées (voir plus haut). Le socle garde donc les tours annulés pour limites de piste et ne lit pas la pluie dans la météo.
- **La carte et l'usure des pneus ne passent pas par la base.** Elles lisent OpenF1 directement, avec le même cache. La carte travaille sur une séance de qualification, que la base ne charge pas.
- **Les pneus sont parfois inconnus.** Après un arrêt sans relais correspondant, ou sur un relais qui commence sans passage aux stands ni tour de sortie, les tours sont écartés sans gomme ni âge. Cela coûte surtout des tours à Miami 2025 (286 tours propres) et Kuala Lumpur 2026 (111).
- **Les données d'OpenF1 peuvent changer.** Comme on l'a vu avec les relais corrigés, un nouveau téléchargement peut déplacer légèrement des résultats. À l'inverse, le cache garde la version téléchargée : une course chargée le lendemain de sa date ne reçoit pas les corrections faites ensuite par OpenF1. `charger --rafraichir` retélécharge les courses choisies, met le cache à jour et dit combien de réponses ont changé. Une réponse vide ne remplace jamais une réponse pleine, et une erreur laisse le cache et la base comme avant. Sur Lusail 2026, rafraîchi le 3 décembre, OpenF1 n'avait rien corrigé.
- **Le carburant au départ est une hypothèse, différente selon la saison.** 100 kg en 2025, comme dans les projets d'origine, et 70 kg en 2026, brûlés à débit constant à 0,03 s par kg. Pour 2026, le règlement technique (Issue 17, article C5.2.3) ne fixe plus de quantité, seulement un débit d'énergie de 3000 MJ/h, environ 70 % de la limite de 2025 (100 kg/h, soit environ 4300 MJ/h). Les 70 kg sont donc une estimation, pas une valeur réglementaire. Nos données vont dans ce sens : sur les 15 circuits secs et estimables les deux années, les temps baissent en moyenne de 0,57 s de moins au fil de la course en 2026 (intervalle à 90 % de +0,22 à +0,94 s, `scripts/comparer_tendance_saisons.py --sans "Las Vegas"`), là où 30 kg de moins donneraient environ 0,9 s. Sans Las Vegas, l'écart tombe à 0,44 s (de +0,14 à +0,75 s) : en 2026, les pentes d'usure y sont négatives (−0,016 s par tour en tendre, −0,024 en medium), donc le modèle met dans la tendance de course une usure qu'il ne sait pas mesurer, et gonfle l'écart. Je donne les deux, parce que retirer un circuit après avoir vu son résultat serait un choix orienté. Ce n'est pas une preuve : les voitures ont changé aussi. J'avais d'abord écrit 0,45 s, en comptant Interlagos 2026, courue en partie en pneus pluie, où la tendance mesure aussi le séchage de la piste. Cette hypothèse pèse sur les pentes à carburant fixé (moteur de stratégie, tableau de bord), pas sur l'undercut, dont la tendance estimée absorbe la correction. `FUEL_START_KG` dans `.env` impose une même valeur à toutes les saisons.

## Lancer le projet

Il faut Python 3.11 ou plus récent (testé avec 3.14.10 sur macOS arm64). Il n'y a ni compte, ni clé d'API, ni base distante. Toutes les commandes se lancent depuis `projets/paddock/`.

```bash
cd projets/paddock
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .

# 1. Charger les courses (une fois ; ensuite, tout est en cache)
python -m paddock charger --saison 2025 --sans-telemetrie
python -m paddock charger --saison 2025 --courses Sakhir Catalunya Hungaroring Monza Silverstone

# 2. Lancer les analyses
python -m paddock strategie   # moteur de stratégie (4 GP)
python -m paddock undercut    # risque d'undercut (24 GP)
python -m paddock pneus       # usure des pneus (Hongrie, Norris contre Piastri)
python -m paddock carte       # carte de vitesse (Monza, qualifications)
python -m paddock tableau     # tableau de bord sur http://localhost:8501
python -m paddock exporter    # fichiers du site de rejeu (courses de la base depuis 2025)
python -m paddock actualiser  # ajoute au site les Grands Prix terminés (lancé par GitHub quatre fois par jour)

pytest                        # 360 tests ; 22 demandent la base locale et sont sautés sans elle
```

La première commande charge les 24 courses de 2025 sans la télémétrie. La seconde recharge les cinq courses dont les analyses ont besoin, avec la télémétrie de chaque pilote sur son tour le plus rapide. Le premier chargement télécharge environ 300 réponses d'OpenF1. À cause de la limite de débit de l'API (environ 2 s par requête), il faut compter une dizaine de minutes. Les lancements suivants lisent le cache dans `data/raw/` : recharger toute la saison prend alors une dizaine de secondes. Pendant une session de F1 en direct, OpenF1 refuse les requêtes anonymes, même sur les courses passées (erreur 401, « Live F1 session in progress ») : il faut relancer le chargement après la fin de la session.

Chaque commande a son aide : `python -m paddock <commande> -h`. Les options propres à chaque analyse sont décrites sur sa page.

### Lancer une analyse sur d'autres courses

Sans option, chaque analyse refait sa page publiée dans `docs/<module>/`. Pour étudier d'autres courses sans y toucher, on donne un dossier de sortie, par exemple dans `data/`, qui n'est pas versionné :

```bash
python -m paddock strategie --saison 2026 --courses Catalunya Hungaroring Monza Silverstone --sortie data/sorties/strategie-2026
python -m paddock undercut  --saison 2026 --courses Catalunya Hungaroring Silverstone --sortie data/sorties/undercut-2026
python -m paddock carte     --saison 2026 --circuit Monza --sortie data/sorties/carte-2026
python -m paddock pneus     --saison 2026 --circuit Hungaroring --sortie data/sorties/pneus-2026
```

Les graphiques vont dans le dossier, les CSV dans son sous-dossier `results/`. Le moteur de stratégie et l'undercut lisent la base (`--saison`, `--courses`) ; la carte et l'usure des pneus lisent OpenF1 avec le cache commun (`--saison`, `--circuit` : une seule course ; `--annee` reste accepté). Sans `--pilotes`, l'usure des pneus compare le vainqueur et le deuxième. Les quatre commandes ci-dessus tournent sur les données de 2026.

### Ajouter une course ou une saison

```bash
python -m paddock charger --saison 2025 --courses Spa-Francorchamps   # une course de plus
python -m paddock charger --saison 2024                               # toute une saison
python -m paddock charger --saison 2024 --sans-telemetrie             # pareil, en beaucoup plus rapide
python -m paddock charger --saison 2026 --courses Lusail --rafraichir  # retélécharge, pour les corrections d'OpenF1
```

Les noms de courses sont les noms courts d'OpenF1 (`circuit_short_name`). Le chargement affiche sa progression course par course, avec une estimation du temps restant. Une course dont les données sont incomplètes est signalée et passée, sans arrêter les autres. Une course pas encore terminée est passée avant tout téléchargement : le cache garderait sinon ses réponses vides pour toujours.

La saison 2026 est chargée sans la télémétrie : 22 courses en 7 minutes, le 30 novembre 2026, puis Abou Dhabi le 27 décembre. Pour Bahreïn et Djeddah, OpenF1 connaît les pilotes mais n'a ni tours ni classement (erreur 404). Ces erreurs ne sont pas mises en cache : relancer `python -m paddock charger --saison 2026 --courses Sakhir Jeddah` suffira si les données apparaissent.

Les analyses lisent ensuite ce qui est dans la base : l'undercut prend toutes les courses de sa saison, le moteur de stratégie prend les courses qu'on lui donne (variables `F1_SEASON` et `F1_CIRCUITS` dans `.env`), et le tableau de bord propose toutes les courses chargées, saison par saison.

### Organisation

```
projets/paddock/
├── README.md             # cette page
├── pyproject.toml        # un seul paquet : paddock
├── requirements.txt      # versions testées
├── .env.example          # réglages facultatifs (base, courses du moteur, carburant)
├── .streamlit/           # réglages du tableau de bord (localhost, sans statistiques d'usage)
├── sql/
│   ├── schema.sql        # le schéma commun, sans DROP
│   ├── strategie/        # les 8 requêtes du moteur de stratégie
│   └── undercut/         # la requête des pertes aux stands
├── src/paddock/
│   ├── __main__.py       # python -m paddock <commande>
│   ├── charger.py        # chargement des courses dans la base
│   ├── socle/            # client OpenF1, config, base, ingestion, nettoyage
│   ├── strategie/        # moteur de stratégie
│   ├── undercut/         # risque d'undercut
│   ├── pneus/            # usure des pneus
│   ├── carte/            # carte de vitesse
│   ├── tableau/          # tableau de bord Streamlit
│   └── rejeu/            # une course rejouée avec d'autres arrêts
├── tests/                # une suite par module, plus le socle
├── site/                 # le site de rejeu : courses exportées, moteur TypeScript et quatre pages (Node, ici seulement)
├── scripts/              # comparer_nettoyages.py, comparer_tendance_saisons.py, ecrire_parite.py (référence du moteur TypeScript), explorer_validation_rejeu.py, explorer_validation_v2.py, valider_undercut_saison.py (2026 avec les paramètres de 2025)
├── docs/<module>/        # la page de chaque module, ses figures et ses résultats CSV
├── docs/nettoyages/      # résultats de la comparaison des nettoyages
├── docs/tendances/       # baisse des temps au fil de la course, 2025 contre 2026
└── data/                 # cache OpenF1 et bases (non versionnés, régénérables)
```

## Stack

- Python 3.14
- OpenF1 (API publique)
- SQLite via SQLAlchemy
- pandas et numpy pour la préparation des données
- statsmodels et scipy pour les régressions et les intervalles
- matplotlib pour les figures, Plotly et Streamlit pour le tableau de bord
- TypeScript, React et Vite pour le site de rejeu
- pytest

## Statut

En cours (v1 du hub). L'undercut est validé sur 2026 avec des paramètres de 2025 (voir sa page) : le résultat confirme celui de 2025 sans le renforcer. Piste pour la suite : des analyses qui comparent plusieurs saisons sur le même circuit, qui demanderont de revoir l'hypothèse « une saison par analyse ».

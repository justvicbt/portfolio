<!-- Page générée par `python -m seuil schemas`. Pour changer le texte, modifier src/seuil/schemas.md. -->
# À quoi ressemblent huit schémas de blanchiment

> **Les données sont simulées.** Elles viennent d'AMLworld, un jeu de transactions bancaires fabriqué par IBM pour la recherche. Rien ici ne décrit une vraie banque ni de vrais clients.

Avant de régler des alertes, je veux savoir ce qu'elles doivent attraper. Le jeu HI-Small contient 370 tentatives de blanchiment, rangées par ses auteurs en huit schémas. Je les ai toutes mesurées, et j'en ai dessiné une par schéma.

Réponses courtes :

1. **112 tentatives sur 370 n'ont qu'une ou deux transactions.** C'est trop peu pour reconnaître un schéma.
2. **324 tentatives sur 370 tiennent dans une fenêtre de 4 jours.** Sur les 46 autres, 39 sont des GATHER-SCATTER.
3. **Avoir 8 contreparties en 4 jours est rare chez les comptes ordinaires :** environ 7 sur 1 000 sont payés par 8 comptes, environ 10 sur 1 000 en paient 8. Mais ces comptes ordinaires sont si nombreux qu'ils forment plus de 9 cas sur 10.

Et une mise en garde : **ces 370 tentatives ne sont pas 370 cas indépendants.** Des comptes reviennent de l'une à l'autre. Une fois reliées, elles forment 210 réseaux.

## Pourquoi cette étape

Une règle de surveillance cherche une forme : un compte qui en paie beaucoup d'autres, un compte que beaucoup d'autres paient. Si la forme n'a que deux paiements, ou si elle s'étale sur plus de jours que la fenêtre observée, la règle ne la reconnaîtra pas, quel que soit le seuil. Je préfère connaître ces limites avant de régler quoi que ce soit.

## Ce que j'ai fait

- **Tentatives entières.** L'activité ordinaire s'arrête presque entièrement après le 10 septembre 2022, mais les tentatives se poursuivent jusqu'au 18. Pour décrire les schémas, je garde ces derniers jours. 109 tentatives sur 370 (29 %) y ont au moins une transaction, dont 7 qui s'y déroulent entièrement. Ces tentatives sont dites tronquées : une surveillance arrêtée le 10 septembre n'en verrait qu'une partie, ou rien.
- **Un compte** est un couple (banque, numéro).
- **La durée** va de la première à la dernière transaction.
- **Le montant** est la somme de toutes les transactions de la tentative, en dollars. Quand le même argent passe par trois comptes, il est compté à chaque passage.
- **Les taux de change** ne sont pas fournis. Je les déduis des virements entre une devise et le dollar du 1er au 4 septembre, puis je les fige ([tableau](#taux-de-change)). Transactions sans taux : 0.
- **Les 4 jours** sont une fenêtre glissante de 96 heures, à la minute près.
- **Un compte ordinaire** n'a aucune transaction de blanchiment dans tout le fichier. Il y en a 508 731 parmi les comptes actifs du 1er au 10 septembre, contre 6 347 comptes touchés par le blanchiment.

## Les huit schémas en chiffres

Médiane en gras, puis premier et troisième quartiles. Pour les transactions et les comptes, ce sont des valeurs observées, donc toujours des nombres entiers.

| Schéma | Tentatives | dont tronquées | Transactions | Comptes | Durée (jours) | Montant |
|---|---:|---:|---|---|---|---|
| FAN-OUT | 48 | 12 | **7** (2 à 12) | **8** (3 à 13) | **3,2** (2,4 à 3,7) | **73 000 $** (26 000 $ à 120 000 $) |
| FAN-IN | 40 | 13 | **8** (3 à 13) | **9** (4 à 14) | **3,5** (2,5 à 3,8) | **69 000 $** (29 000 $ à 160 000 $) |
| SCATTER-GATHER | 44 | 16 | **14** (2 à 26) | **9** (2 à 15) | **3,7** (2,8 à 3,9) | **150 000 $** (35 000 $ à 320 000 $) |
| GATHER-SCATTER | 51 | 27 | **14** (5 à 22) | **15** (4 à 23) | **6,3** (4,3 à 7,2) | **220 000 $** (65 000 $ à 1,3 M$) |
| CYCLE | 54 | 11 | **4** (2 à 8) | **4** (2 à 8) | **3,0** (2,2 à 3,6) | **36 000 $** (15 000 $ à 61 000 $) |
| BIPARTITE | 49 | 9 | **4** (1 à 9) | **8** (2 à 18) | **1,0** (0,0 à 1,5) | **45 000 $** (6 100 $ à 120 000 $) |
| STACK | 43 | 12 | **10** (2 à 16) | **15** (2 à 24) | **3,1** (1,5 à 3,8) | **95 000 $** (25 000 $ à 220 000 $) |
| RANDOM | 41 | 9 | **3** (1 à 8) | **4** (2 à 9) | **1,9** (0,0 à 3,4) | **21 000 $** (9 700 $ à 47 000 $) |
| Ensemble | 370 | 109 | **6** (2 à 13) | **8** (3 à 14) | **3,1** (1,4 à 3,8) | **59 000 $** (20 000 $ à 170 000 $) |

Ce sont toutes les tentatives du jeu, pas un échantillon : les quartiles montrent leur dispersion. Avec des écarts aussi larges et des tentatives [reliées entre elles](#4-les-tentatives-sont-elles-indépendantes-), je ne classe pas les schémas entre eux.

## Les huit schémas en images

Chaque figure montre une tentative du jeu, celle dont le nombre de transactions est le plus proche de la médiane de son schéma. À égalité, je prends la plus proche en nombre de comptes, puis en durée. Les comptes sont renommés A, B, C dans l'ordre où ils apparaissent, et les montants arrondis. La bande grise couvre les 4 jours qui suivent la première transaction.

### FAN-OUT

Un compte en paie plusieurs autres. C'est la forme que cherche une règle de dispersion.

![FAN-OUT, un compte en paie plusieurs : 7 transactions entre 8 comptes](fan-out.png)

### FAN-IN

L'inverse : plusieurs comptes en paient un seul. C'est la forme que cherche une règle de collecte.

![FAN-IN, plusieurs comptes en paient un seul : 8 transactions entre 9 comptes](fan-in.png)

### SCATTER-GATHER

Un compte disperse l'argent vers des intermédiaires, qui l'envoient tous au même destinataire. Dans quelques petites tentatives, ce destinataire est le compte de départ.

![SCATTER-GATHER, l'argent se disperse, puis se rassemble : 14 transactions entre 9 comptes](scatter-gather.png)

### GATHER-SCATTER

Un compte rassemble l'argent de plusieurs autres et le redistribue. Chacun des deux temps tient en 4 jours, mais pas les deux ensemble. Ils se chevauchent souvent : le compte redistribue avant d'avoir tout reçu.

![GATHER-SCATTER, l'argent se rassemble, puis se disperse : 14 transactions entre 15 comptes](gather-scatter.png)

### CYCLE

L'argent passe de compte en compte et revient à son point de départ. Chaque compte ne reçoit et ne paie qu'une fois : compter les contreparties ne montre rien.

![CYCLE, l'argent revient à son point de départ : 4 transactions entre 4 comptes](cycle.png)

### BIPARTITE

Des comptes d'un premier groupe paient des comptes d'un second. Dans cette tentative, chaque paiement est isolé des autres. Sans l'étiquette, rien ne les relie.

![BIPARTITE, un groupe de comptes en paie un autre : 4 transactions entre 8 comptes](bipartite.png)

### STACK

Comme BIPARTITE, avec une couche de plus : les comptes payés paient à leur tour.

![STACK, des paiements en couches successives : 10 transactions entre 15 comptes](stack.png)

### RANDOM

L'argent passe d'un compte à l'autre sans revenir au départ.

![RANDOM, l'argent passe de compte en compte : 3 transactions entre 4 comptes](random.png)

## 1. Combien de tentatives n'ont aucun schéma visible ?

43 tentatives n'ont qu'une transaction et 69 en ont deux, soit 30 % du total.

| Schéma | Tentatives | Une transaction | Deux transactions | Part |
|---|---:|---:|---:|---:|
| FAN-OUT | 48 | 8 | 8 | 33 % |
| FAN-IN | 40 | 4 | 5 | 22 % |
| SCATTER-GATHER | 44 | 0 | 11 | 25 % |
| GATHER-SCATTER | 51 | 0 | 8 | 16 % |
| CYCLE | 54 | 0 | 14 | 26 % |
| BIPARTITE | 49 | 18 | 2 | 41 % |
| STACK | 43 | 0 | 16 | 37 % |
| RANDOM | 41 | 13 | 5 | 44 % |
| Ensemble | 370 | 43 | 69 | 30 % |

Une nuance : 41 des 69 tentatives de deux transactions sont des allers-retours, A paie B et B paie A. Il y a donc une forme, mais elle ne désigne aucun schéma : on la trouve sous quatre étiquettes différentes, CYCLE, SCATTER-GATHER, GATHER-SCATTER et STACK. Et ils viennent de 12 paires de comptes seulement.

## 2. Quelle part de chaque schéma tient dans 4 jours ?

| Schéma | Tentatives | En 96 heures | Part | En 4 jours de calendrier | Part | Transactions dans la meilleure fenêtre de 96 h (médiane) |
|---|---:|---:|---:|---:|---:|---:|
| FAN-OUT | 48 | 47 | 98 % | 31 | 65 % | 100 % |
| FAN-IN | 40 | 40 | 100 % | 23 | 58 % | 100 % |
| SCATTER-GATHER | 44 | 44 | 100 % | 21 | 48 % | 100 % |
| GATHER-SCATTER | 51 | 12 | 24 % | 11 | 22 % | 86 % |
| CYCLE | 54 | 54 | 100 % | 39 | 72 % | 100 % |
| BIPARTITE | 49 | 49 | 100 % | 49 | 100 % | 100 % |
| STACK | 43 | 37 | 86 % | 28 | 65 % | 100 % |
| RANDOM | 41 | 41 | 100 % | 35 | 85 % | 100 % |
| Ensemble | 370 | 324 | 88 % | 237 | 64 % | 100 % |

Six schémas sur huit tiennent en 96 heures, à une tentative près : un FAN-OUT qui dépasse d'une minute. STACK dépasse parfois, de moins d'un jour. Ce plafond si net ressemble à un réglage du simulateur, pas à un comportement de blanchisseur. Pour GATHER-SCATTER, 12 tentatives sur 51 tiennent, dont 8 qui n'ont que deux transactions. Pour les 39 autres, la meilleure fenêtre contient quand même 75 % des transactions (médiane).

La façon de compter les 4 jours change la réponse. Avec quatre jours de calendrier entiers au lieu de 96 heures glissantes, on passe de 324 à 237 tentatives : une tentative de presque 4 jours commence rarement à minuit, donc elle déborde sur un cinquième jour.

## 3. Avoir 8 contreparties en 4 jours, est-ce rare ?

Je compte les comptes qui atteignent 8 contreparties différentes dans au moins une fenêtre de 96 heures, entre le 1er et le 10 septembre. Les virements d'un compte vers lui-même ne comptent pas.

| | Comptes ordinaires | Part des ordinaires | Comptes de blanchiment | Part de ces comptes | Part d'ordinaires parmi les comptes repérés |
|---|---:|---:|---:|---:|---:|
| Payé par 8 comptes ou plus | 3 346 | 0,66 % | 341 | 5,4 % | 91 % |
| Paie 8 comptes ou plus | 5 189 | 1,02 % | 215 | 3,4 % | 96 % |

Oui, c'est rare chez les comptes ordinaires, et nettement plus fréquent chez les comptes de blanchiment. Mais rare ne veut pas dire suspect. Il y a environ 80 comptes ordinaires pour un compte de blanchiment, donc même un comportement rare chez eux donne bien plus de comptes ordinaires que de blanchisseurs à examiner.

Le 1er septembre a plus de deux fois le volume d'un jour normal. Sans lui, il reste 2 944 comptes ordinaires payés par 8 autres (0,58 %) et 3 988 qui en paient 8 (0,78 %). La conclusion ne change pas.

## 4. Les tentatives sont-elles indépendantes ?

Non. J'appelle **réseau** un groupe de tentatives reliées, de proche en proche, par au moins un compte commun. Les 370 tentatives forment 210 réseaux :

- 190 réseaux n'ont qu'une tentative ;
- les 20 autres en réunissent 180, et le plus gros en a 32 à lui seul ;
- 11 comptes sont présents dans 15 tentatives ou plus.

Les petites tentatives sont les plus concernées. Les 112 tentatives d'une ou deux transactions se répartissent dans 25 réseaux, et le plus gros réseau n'est fait que de ça (32 sur 32). Les 41 allers-retours viennent de 12 paires de comptes, dont une en fait 15.

Une règle qui repère un de ces comptes semble donc trouver des dizaines de tentatives, alors qu'elle n'a trouvé qu'un cas. Pour juger une règle, je compterai des réseaux, et je donnerai les tentatives à côté.

## Ce que j'en retiens

- **Compter les contreparties ne peut pas tout voir.** Dans 218 tentatives sur 370, soit 59 %, aucun compte n'a plus d'un payeur ni plus d'un payé. Tous les CYCLE, BIPARTITE, STACK et RANDOM sont dans ce cas. Une règle de dispersion ou de collecte ne peut pas les reconnaître à leur forme, quel que soit son seuil. Si elle en signale une, ce sera grâce aux autres paiements du compte.
- Près d'une tentative sur trois est trop petite pour qu'on y reconnaisse un schéma. Mais ces petites tentatives viennent de 25 réseaux seulement.
- L'unité à compter est le réseau. Compter les tentatives donnerait trop de poids à quelques comptes.
- La fenêtre doit glisser d'heure en heure. Avec des journées entières, elle couperait des tentatives que 96 heures suffisent à contenir.
- Le seuil de 8 n'est qu'un repère pour cette page. Je ne l'ai pas choisi pour ses résultats, et ce n'est pas un réglage.

## Limites

- Les données sont simulées : ces formes sont celles que le simulateur sait produire. Un vrai réseau peut ne ressembler à aucune.
- Plus d'un tiers des transactions de blanchiment du jeu (1 968 sur 5 177) n'appartiennent à aucune tentative listée. Cette page n'en dit rien.
- Les tentatives ne sont pas indépendantes, donc un pourcentage de tentatives peut tenir à quelques comptes. La page décrit tout le jeu, sans intervalle : elle ne dit pas ce que donnerait une autre simulation.
- Les tentatives sont repérées avec les étiquettes du jeu. Une banque ne les a jamais, et mes règles de surveillance n'auront pas le droit de les lire.
- Dix jours d'historique ne disent rien des schémas qui prennent des semaines.

## Refaire la page

Les commandes partent de `projets/sous-le-seuil/`, avec `HI-Small_Trans.csv` et `HI-Small_Patterns.txt` dans `data/brut/`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
python -m seuil charger
python -m seuil schemas
```

Le [contrôle des données](../donnees/controle.md) compare le fichier chargé aux valeurs attendues.

## Taux de change

Valeur d'une unité en dollars, déduite des virements du 1er au 4 septembre.

| Devise | Dollars | Virements utilisés |
|---|---:|---:|
| Australian Dollar | 0,707814 | 601 |
| Bitcoin | 11882,1 | 584 |
| Brazil Real | 0,177101 | 332 |
| Canadian Dollar | 0,757978 | 814 |
| Euro | 1,17178 | 10 253 |
| Mexican Peso | 0,0472968 | 449 |
| Ruble | 0,0128528 | 807 |
| Rupee | 0,0136158 | 1 200 |
| Saudi Riyal | 0,266588 | 362 |
| Shekel | 0,296121 | 875 |
| Swiss Franc | 1,0929 | 1 054 |
| UK Pound | 1,29166 | 1 645 |
| Yen | 0,00948767 | 1 172 |
| Yuan | 0,149307 | 3 516 |

## Source et licence

Données : AMLworld, jeu HI-Small, IBM ([Kaggle](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml)). Article : Altman et al., *Realistic Synthetic Financial Transactions for Anti-Money Laundering Models*, NeurIPS 2023 ([arXiv](https://arxiv.org/abs/2306.16424)).

Les huit tentatives dessinées sont un extrait de ces données, avec des comptes renommés et des montants arrondis. Je les publie sous la même licence, CDLA-Sharing-1.0 ([texte](LICENCE-CDLA-Sharing-1.0.txt)).

<!-- Page générée par `python -m seuil schemas`. Pour changer le texte, modifier src/seuil/schemas.md. -->
# À quoi ressemblent huit schémas de blanchiment

> **Les données sont simulées.** Elles viennent d'AMLworld, un jeu de transactions bancaires fabriqué par IBM pour la recherche. Rien ici ne décrit une vraie banque ni de vrais clients.

Avant de régler des alertes, je veux savoir ce qu'elles doivent attraper. Le jeu HI-Small contient {tentatives} tentatives de blanchiment, rangées par ses auteurs en huit schémas. Je les ai toutes mesurées, et j'en ai dessiné une par schéma.

Réponses courtes :

1. **{une_ou_deux} tentatives sur {tentatives} n'ont qu'une ou deux transactions.** C'est trop peu pour reconnaître un schéma.
2. **{h96} tentatives sur {tentatives} tiennent dans une fenêtre de 4 jours.** Sur les {hors} autres, {gs_hors} sont des GATHER-SCATTER.
3. **Avoir 8 contreparties en 4 jours est rare chez les comptes ordinaires :** environ {payes_mille} sur 1 000 sont payés par 8 comptes, environ {payeurs_mille} sur 1 000 en paient 8. Mais ces comptes ordinaires sont si nombreux qu'ils forment plus de 9 cas sur 10.

Et une mise en garde : **ces {tentatives} tentatives ne sont pas {tentatives} cas indépendants.** Des comptes reviennent de l'une à l'autre. Une fois reliées, elles forment {reseaux} réseaux.

## Pourquoi cette étape

Une règle de surveillance cherche une forme : un compte qui en paie beaucoup d'autres, un compte que beaucoup d'autres paient. Si la forme n'a que deux paiements, ou si elle s'étale sur plus de jours que la fenêtre observée, la règle ne la reconnaîtra pas, quel que soit le seuil. Je préfère connaître ces limites avant de régler quoi que ce soit.

## Ce que j'ai fait

- **Tentatives entières.** L'activité ordinaire s'arrête presque entièrement après le 10 septembre 2022, mais les tentatives se poursuivent jusqu'au 18. Pour décrire les schémas, je garde ces derniers jours. {tronquees} tentatives sur {tentatives} ({part_tronquees} %) y ont au moins une transaction, dont {entierement_apres} qui s'y déroulent entièrement. Ces tentatives sont dites tronquées : une surveillance arrêtée le 10 septembre n'en verrait qu'une partie, ou rien.
- **Un compte** est un couple (banque, numéro).
- **La durée** va de la première à la dernière transaction.
- **Le montant** est la somme de toutes les transactions de la tentative, en dollars. Quand le même argent passe par trois comptes, il est compté à chaque passage.
- **Les taux de change** ne sont pas fournis. Je les déduis des virements entre une devise et le dollar du 1er au 4 septembre, puis je les fige ([tableau](#taux-de-change)). Transactions sans taux : {sans_taux}.
- **Les 4 jours** sont une fenêtre glissante de 96 heures, à la minute près.
- **Un compte ordinaire** n'a aucune transaction de blanchiment dans tout le fichier. Il y en a {ordinaires} parmi les comptes actifs du 1er au 10 septembre, contre {blanchisseurs} comptes touchés par le blanchiment.

## Les huit schémas en chiffres

Médiane en gras, puis premier et troisième quartiles. Pour les transactions et les comptes, ce sont des valeurs observées, donc toujours des nombres entiers.

| Schéma | Tentatives | dont tronquées | Transactions | Comptes | Durée (jours) | Montant |
|---|---:|---:|---|---|---|---|
{tableau}

Ce sont toutes les tentatives du jeu, pas un échantillon : les quartiles montrent leur dispersion. Avec des écarts aussi larges et des tentatives [reliées entre elles](#4-les-tentatives-sont-elles-indépendantes-), je ne classe pas les schémas entre eux.

## Les huit schémas en images

Chaque figure montre une tentative du jeu, celle dont le nombre de transactions est le plus proche de la médiane de son schéma. À égalité, je prends la plus proche en nombre de comptes, puis en durée. Les comptes sont renommés A, B, C dans l'ordre où ils apparaissent, et les montants arrondis. La bande grise couvre les 4 jours qui suivent la première transaction.

### FAN-OUT

Un compte en paie plusieurs autres. C'est la forme que cherche une règle de dispersion.

{fan_out}

### FAN-IN

L'inverse : plusieurs comptes en paient un seul. C'est la forme que cherche une règle de collecte.

{fan_in}

### SCATTER-GATHER

Un compte disperse l'argent vers des intermédiaires, qui l'envoient tous au même destinataire. Dans quelques petites tentatives, ce destinataire est le compte de départ.

{scatter_gather}

### GATHER-SCATTER

Un compte rassemble l'argent de plusieurs autres et le redistribue. Chacun des deux temps tient en 4 jours, mais pas les deux ensemble. Ils se chevauchent souvent : le compte redistribue avant d'avoir tout reçu.

{gather_scatter}

### CYCLE

L'argent passe de compte en compte et revient à son point de départ. Chaque compte ne reçoit et ne paie qu'une fois : compter les contreparties ne montre rien.

{cycle}

### BIPARTITE

Des comptes d'un premier groupe paient des comptes d'un second. Dans cette tentative, chaque paiement est isolé des autres. Sans l'étiquette, rien ne les relie.

{bipartite}

### STACK

Comme BIPARTITE, avec une couche de plus : les comptes payés paient à leur tour.

{stack}

### RANDOM

L'argent passe d'un compte à l'autre sans revenir au départ.

{random}

## 1. Combien de tentatives n'ont aucun schéma visible ?

{une} tentatives n'ont qu'une transaction et {deux} en ont deux, soit {part_petites} du total.

| Schéma | Tentatives | Une transaction | Deux transactions | Part |
|---|---:|---:|---:|---:|
{petites}

Une nuance : {allers_retours} des {deux} tentatives de deux transactions sont des allers-retours, A paie B et B paie A. Il y a donc une forme, mais elle ne désigne aucun schéma : on la trouve sous quatre étiquettes différentes, CYCLE, SCATTER-GATHER, GATHER-SCATTER et STACK. Et ils viennent de {paires} paires de comptes seulement.

## 2. Quelle part de chaque schéma tient dans 4 jours ?

| Schéma | Tentatives | En 96 heures | Part | En 4 jours de calendrier | Part | Transactions dans la meilleure fenêtre de 96 h (médiane) |
|---|---:|---:|---:|---:|---:|---:|
{fenetres}

Six schémas sur huit tiennent en 96 heures, à une tentative près : un FAN-OUT qui dépasse d'une minute. STACK dépasse parfois, de moins d'un jour. Ce plafond si net ressemble à un réglage du simulateur, pas à un comportement de blanchisseur. Pour GATHER-SCATTER, {gs_h96} tentatives sur {gs} tiennent, dont {gs_petites} qui n'ont que deux transactions. Pour les {gs_hors} autres, la meilleure fenêtre contient quand même {gs_fenetre} % des transactions (médiane).

La façon de compter les 4 jours change la réponse. Avec quatre jours de calendrier entiers au lieu de 96 heures glissantes, on passe de {h96} à {calendrier} tentatives : une tentative de presque 4 jours commence rarement à minuit, donc elle déborde sur un cinquième jour.

## 3. Avoir 8 contreparties en 4 jours, est-ce rare ?

Je compte les comptes qui atteignent 8 contreparties différentes dans au moins une fenêtre de 96 heures, entre le 1er et le 10 septembre. Les virements d'un compte vers lui-même ne comptent pas.

| | Comptes ordinaires | Part des ordinaires | Comptes de blanchiment | Part de ces comptes | Part d'ordinaires parmi les comptes repérés |
|---|---:|---:|---:|---:|---:|
| Payé par 8 comptes ou plus | {payes_k} | {payes_part} | {payes_kb} | {payes_partb} | {payes_faux} |
| Paie 8 comptes ou plus | {payeurs_k} | {payeurs_part} | {payeurs_kb} | {payeurs_partb} | {payeurs_faux} |

Oui, c'est rare chez les comptes ordinaires, et nettement plus fréquent chez les comptes de blanchiment. Mais rare ne veut pas dire suspect. Il y a environ 80 comptes ordinaires pour un compte de blanchiment, donc même un comportement rare chez eux donne bien plus de comptes ordinaires que de blanchisseurs à examiner.

Le 1er septembre a plus de deux fois le volume d'un jour normal. Sans lui, il reste {payes_sans} comptes ordinaires payés par 8 autres ({payes_part_sans} %) et {payeurs_sans} qui en paient 8 ({payeurs_part_sans} %). La conclusion ne change pas.

## 4. Les tentatives sont-elles indépendantes ?

Non. J'appelle **réseau** un groupe de tentatives reliées, de proche en proche, par au moins un compte commun. Les {tentatives} tentatives forment {reseaux} réseaux :

- {reseaux_seuls} réseaux n'ont qu'une tentative ;
- les {reseaux_lies} autres en réunissent {tentatives_liees}, et le plus gros en a {gros_reseau} à lui seul ;
- {comptes_frequents} comptes sont présents dans 15 tentatives ou plus.

Les petites tentatives sont les plus concernées. Les {une_ou_deux} tentatives d'une ou deux transactions se répartissent dans {petites_reseaux} réseaux, et le plus gros réseau n'est fait que de ça ({gros_petites} sur {gros_reseau}). Les {allers_retours} allers-retours viennent de {paires} paires de comptes, dont une en fait {paire_max}.

Une règle qui repère un de ces comptes semble donc trouver des dizaines de tentatives, alors qu'elle n'a trouvé qu'un cas. Pour juger une règle, je compterai des réseaux, et je donnerai les tentatives à côté.

## Ce que j'en retiens

- **Compter les contreparties ne peut pas tout voir.** Dans {sans_concentration} tentatives sur {tentatives}, soit {part_sans}, aucun compte n'a plus d'un payeur ni plus d'un payé. Tous les CYCLE, BIPARTITE, STACK et RANDOM sont dans ce cas. Une règle de dispersion ou de collecte ne peut pas les reconnaître à leur forme, quel que soit son seuil. Si elle en signale une, ce sera grâce aux autres paiements du compte.
- Près d'une tentative sur trois est trop petite pour qu'on y reconnaisse un schéma. Mais ces petites tentatives viennent de {petites_reseaux} réseaux seulement.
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
{taux}

## Source et licence

Données : AMLworld, jeu HI-Small, IBM ([Kaggle](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml)). Article : Altman et al., *Realistic Synthetic Financial Transactions for Anti-Money Laundering Models*, NeurIPS 2023 ([arXiv](https://arxiv.org/abs/2306.16424)).

Les huit tentatives dessinées sont un extrait de ces données, avec des comptes renommés et des montants arrondis. Je les publie sous la même licence, CDLA-Sharing-1.0 ([texte](LICENCE-CDLA-Sharing-1.0.txt)).

# Sous le seuil

*Où placer un seuil d'alerte anti-blanchiment, et qui passe en dessous ? J'ai réglé quatre scénarios sur une banque simulée, puis je les ai testés une seule fois sur une autre, quatre fois plus grande.*

**Le site : [sous-le-seuil.vercel.app](https://sous-le-seuil.vercel.app)**. On y déplace les quatre seuils, et on voit aussitôt les dossiers à ouvrir et les réseaux qui passent. Il existe aussi [en anglais](https://sous-le-seuil.vercel.app/en).

[![L'écran Régler, sur une banque simulée : 924 dossiers ouverts par jour, et 87 réseaux de blanchiment sur 195 qui passent quand même](docs/ecran-regler.png)](https://sous-le-seuil.vercel.app)

> **Toutes les données sont simulées** (AMLworld, IBM). Rien ici ne décrit une vraie banque, et mes seuils ne sont pas des seuils réglementaires.

## Pourquoi ce projet

Mon métier est la conformité, et un seuil se justifie. Trop bas, il noie les analystes. Trop haut, il laisse passer des réseaux entiers. Dans une vraie banque, on ne sait jamais ce qui est passé en dessous. Dans une banque simulée, si : chaque transaction dit si elle relève du blanchiment.

## Ce que j'ai fait

1. **Contrôler les données** : cinq millions de transactions, comparées à des totaux déjà publiés ([contrôle](docs/donnees/controle.md)).
2. **Regarder ce que je cherche** : huit schémas de blanchiment, mesurés et dessinés ([les schémas](docs/schemas/README.md)).
3. **Écrire quatre scénarios** qui ne lisent jamais les étiquettes, et mesurer ce qu'ils voient et ce qu'ils coûtent ([les scénarios](docs/scenarios/README.md)) :
   - Montant élevé : un compte envoie une grosse somme en une fois ;
   - Dispersion : un compte en paie beaucoup d'autres en 96 heures ;
   - Collecte : un compte est payé par beaucoup d'autres en 96 heures ;
   - Compte de passage : une somme reçue repart presque à l'identique dans les 96 heures.
4. **Écrire le protocole avant le test**, conditions de réussite comprises ([le protocole](docs/protocole.md)).
5. **Tester une seule fois** sur 32 millions de transactions jamais ouvertes ([les résultats bruts](docs/test/README.md), [ma lecture](docs/test/lecture.md)).
6. **Relire sous le seuil** : combien de dossiers suffisent pour voir qu'il est mal placé ? ([l'étude](docs/sous-le-seuil/README.md))
7. **En faire un site** qui recalcule tout dans le navigateur. Son moteur TypeScript donne les mêmes résultats que Python sur les 28 561 réglages possibles.

Un **réseau** réunit les tentatives de blanchiment reliées par des comptes communs. Un **dossier** est un compte signalé au moins une fois en six jours.

## Ce que ça donne

Les quatre conditions du protocole sont remplies.

| | D'après la première banque | Au test final |
|---|---:|---:|
| Réseaux détectés | 53,6 % | **52,1 %** [49,7 ; 54,3] |
| Dossiers pour 10 000 comptes actifs | 147 | **149 et 154** (deux périodes) |
| Dossiers utiles (calcul fait après le test) | 9,2 % | **9,5 % et 9,6 %**, environ un sur dix |
| Dossiers à relire sous le seuil pour vérifier Compte de passage | 200 | **200**, avec au moins 88 % de chances de conclure juste |

![Part des réseaux détectés selon le nombre de dossiers ouverts par jour, pour chaque scénario seul, la meilleure combinaison et les comptes les plus actifs](docs/scenarios/courbe.png)

Un des schémas à trouver, FAN-IN : huit comptes en paient un seul en moins de quatre jours.

![FAN-IN, plusieurs comptes en paient un seul : 8 transactions entre 9 comptes](docs/schemas/fan-in.png)

## Mon choix

**1 000 dossiers par jour**, avec Dispersion à 16 destinataires, Collecte à 8 émetteurs, Compte de passage à 5 000 $ et Montant élevé désactivé.

À 500, Compte de passage tout seul voyait déjà 47 % des réseaux, mais seulement 4 tentatives FAN-IN sur 35. J'ai accepté presque deux fois plus de dossiers pour en voir 19.

Le prix : neuf dossiers sur dix ne mènent à aucun blanchiment. Et au test, à nombre de dossiers égal, ce choix perd des tentatives sur deux autres schémas, CYCLE et RANDOM.

## Ce que j'en retiens

- **Le seuil sur le montant échoue.** C'est le plus intuitif, et je l'ai désactivé : au-dessus de 20 000 $ il voit peu de réseaux, et à ce niveau il ouvre déjà près de 6 000 dossiers par jour.
- **Je comptais mal.** Je prenais les tentatives pour des cas indépendants, alors que les mêmes comptes reviennent : 370 tentatives ne font que 210 réseaux. J'ai changé d'unité avant le test.
- **« Trouver au moins un blanchisseur » sous le seuil ne prouve rien.** C'était mon idée de départ. Mais en relisant 200 dossiers, on en trouve presque toujours un, même sous un bon seuil.
- **La règle qui la remplace ne marche pas partout.** Pour Collecte, même 400 dossiers ne tranchent pas. Pour Dispersion, elle ne reconnaît pas un bon seuil.

## Limites

- **La banque du test est la même en plus grand.** Elle a chaque jour quatre fois les transactions de la première, à 0,2 % près. Rien ne dit que le réglage tiendrait là où les clients se comportent autrement.
- **Près de la moitié des réseaux passent**, ainsi que 88 % du blanchiment qui n'appartient à aucune tentative listée.
- **Quinze comptes très actifs sont exclus** de trois scénarios. Un tiers de ce blanchiment isolé part de chez eux.
- Seize jours d'historique au plus, et aucune connaissance du client : ni revenus, ni métier, ni patrimoine.

## Comment c'est rangé

```
sous-le-seuil/
├── sql/        # chargement, taux de change et scénarios, en DuckDB
├── src/seuil/  # les calculs, une commande par étape
├── tests/      # les tests Python
├── docs/       # les pages citées plus haut, avec leurs figures
├── data/       # les données d'IBM et la base, jamais versionnées
└── site/
    ├── src/moteur/      # le calcul, sans affichage
    ├── src/langues/     # tous les textes, en français et en anglais
    ├── public/donnees/  # les chiffres du site, écrits par Python
    ├── tests/
    └── vercel.json      # la mise en ligne
```

## Lancer le projet

### Les calculs

Il faut Python 3.14. Les tests tournent sans les données :

```bash
git clone https://github.com/justvicbt/portfolio.git
cd portfolio/projets/sous-le-seuil
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pytest
```

Pour refaire les pages, télécharger sur [Kaggle](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml) les fichiers `_Trans.csv` et `_Patterns.txt` de HI-Small et de HI-Medium (3,5 Go), et les poser dans `data/brut/`.

```bash
python -m seuil charger            # HI-Small, et contrôle des données
python -m seuil schemas
python -m seuil regler
python -m seuil tester HI-Small    # répétition du test
python -m seuil charger HI-Medium  # 9 Go de mémoire pour la suite
python -m seuil sous-le-seuil
python -m seuil lire
python -m seuil exporter           # les chiffres du site
```

`python -m seuil tester HI-Medium` refuse de tourner : le résultat est déjà publié, et le test ne se lance qu'une fois.

### Le site

Il faut Node 24, mais ni Python ni les données : les chiffres du site sont déjà dans le dépôt.

```bash
cd site
npm ci
npm test
npm run types
npm run ouvrir     # http://localhost:4174, et http://localhost:4174/en
```

## Stack

- Python 3.14
- DuckDB pour les fenêtres glissantes sur des millions de lignes, en SQL
- numpy pour essayer les 28 561 combinaisons de seuils et pour les intervalles
- matplotlib pour les figures
- pytest, avec un second calcul écrit à part pour vérifier les scénarios
- TypeScript et React pour le site, construit avec Vite, testé avec Vitest et hébergé par Vercel, sans serveur ni base

## Statut

Terminé (v1), en ligne. Pistes pour la suite : un rapport Power BI sur les effectifs publiés, puis un modèle statistique comparé aux règles, au même nombre de dossiers.

## Sources et licence

- **Données :** AMLworld, IBM ([Kaggle](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml)), sous licence CDLA-Sharing-1.0. Article : Altman et al., *Realistic Synthetic Financial Transactions for Anti-Money Laundering Models*, NeurIPS 2023 ([arXiv](https://arxiv.org/abs/2306.16424)). Les huit tentatives dessinées et les réseaux du site sont des extraits transformés de ces données, publiés sous la même licence ([texte](docs/schemas/LICENCE-CDLA-Sharing-1.0.txt)).
- **Police du site :** Archivo, sous licence SIL OFL 1.1 ([texte](site/public/LICENCE-Archivo-OFL.txt)).
- **Projet voisin :** [financial-crime-monitoring](https://github.com/angelariasus/financial-crime-monitoring) utilise les mêmes données et m'a fourni les totaux de contrôle. Il va bien plus loin sur les modèles (apprentissage automatique, réseau de neurones sur graphe, flux en temps réel). Ici, les règles et leurs seuils sont au centre.

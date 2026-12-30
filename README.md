# Salut, moi c'est Victor

Je travaille en conformité et en gestion des risques depuis 2021 (banque d'investissement, immobilier, gestion de patrimoine). Au fil des missions, j'ai eu de plus en plus envie de comprendre ce qui se passe sous le capot : les données, les modèles, le code. Aujourd'hui je me forme à la data et à l'IA appliquées à la finance (MSc Data Management, IA & Stratégie Financière à l'INSEEC).

Ce repo, c'est mon carnet de projets. J'y mets ce que je construis pour apprendre, tester une idée ou répondre à un vrai besoin. Chaque projet est une première version, publiée avec ses limites, que je reprends quand j'ai de quoi l'améliorer. Chacun a son propre dossier avec un README qui explique le pourquoi, le comment et ce que j'en ai retenu.

Je l'enrichis au fur et à mesure, donc repassez de temps en temps.

## Le dernier en date

**[sous-le-seuil.vercel.app](https://sous-le-seuil.vercel.app)** : on déplace les seuils d'alerte anti-blanchiment d'une banque simulée, et on voit aussitôt combien de dossiers il faut ouvrir et quels réseaux passent quand même. Testé une seule fois sur une autre banque simulée, quatre fois plus grande, mon réglage voit 52 % des réseaux, pour 54 % attendus.

[![L'écran Régler, sur une banque simulée : 924 dossiers ouverts par jour, et 87 réseaux de blanchiment sur 195 qui passent quand même](./projets/sous-le-seuil/docs/ecran-regler.png)](https://sous-le-seuil.vercel.app)

## Les projets

| Projet | En deux mots | Domaine | Stack | Statut |
|---|---|---|---|---|
| [Sous le seuil](./projets/sous-le-seuil) | Où placer un seuil d'alerte anti-blanchiment, et qui passe en dessous ? Quatre scénarios réglés sur une banque simulée, puis testés une seule fois sur une autre, quatre fois plus grande, avec un protocole écrit avant. Résultat : 52 % des réseaux détectés pour 54 % attendus, et environ un dossier utile sur dix. Et [un site](https://sous-le-seuil.vercel.app) pour déplacer les seuils | Conformité (LCB-FT) | Python, SQL (DuckDB), numpy, matplotlib, pytest, TypeScript, React | En ligne |
| [Paddock, le hub F1](./projets/paddock) | Mes analyses de Formule 1 réunies sur une seule base, chargée course par course : dégradation des pneus et 1 contre 2 arrêts, risque d'undercut en Monte Carlo, usure des pneus dans un duel, carte de vitesse d'un tour, tableau de bord qui rejoue les courses, et [un site](https://paddock-rejeu.vercel.app) pour déplacer un arrêt | Data | Python, SQL (SQLite), pandas, statsmodels, Streamlit, Plotly, TypeScript, React | En cours (v1 du hub) |
| [Bot Figgie](./projets/bot-figgie) | Un bot pour Figgie, le jeu de marché de Jane Street : simulateur testé, adversaires variés et mesure par donnes dupliquées, avant un bot qui apprend de chaque partie | IA | Python | Version finale (phase 5v) |
| [Régimes de marché](./projets/regimes) | Des bots de trading qui s'adaptent à la phase du marché, menés comme une recherche réfutable : protocoles préenregistrés, journal de tous les essais. Résultats : sur 5 marchés, un détecteur de régime ne fait pas mieux qu'un ciblage de volatilité, et le biais d'anticipation des backtests de régimes se réplique partout. Un outil vérifie que les signaux ne lisent pas le futur | Finance quantitative | Python, pandas, hmmlearn, jumpmodels, pytest | En cours (Plan F + outil anti-anticipation) |

## Comment c'est rangé

```
.
├── README.md                    # cette page
├── .gitignore
├── projets/                     # un dossier par projet
│   ├── sous-le-seuil/           # Sous le seuil (seuils d'alerte anti-blanchiment, données simulées)
│   ├── paddock/                 # Paddock, le hub F1 (six analyses, une base commune)
│   ├── bot-figgie/              # Bot Figgie (autonome)
│   └── regimes/                 # Régimes de marché (veille, expériences, outil anti-anticipation)
└── modele-projet/
    └── README.md                # le modèle de README que je recopie pour chaque nouveau projet
```

Chaque projet contient :
- un `README.md` (contexte, démarche, résultats, limites) ;
- le code ou les notebooks ;
- des captures d'écran quand c'est visuel.

## Ma façon de travailler

- Je pars d'une question concrète, et je choisis les outils ensuite.
- Je documente ce qui n'a pas marché autant que ce qui a marché.
- Je note les limites de chaque projet. Un modèle sans ses hypothèses, ça ne veut pas dire grand-chose, surtout en finance.

## Me contacter

- LinkedIn : [linkedin.com/in/victor-bessaguet](https://www.linkedin.com/in/victor-bessaguet/)
- Mail : [victor.bessaguet@outlook.com](mailto:victor.bessaguet@outlook.com)

Un retour, une idée, une erreur repérée dans un projet : ça m'intéresse vraiment.

# Régimes de marché

*Des bots de trading qui s'adaptent à la phase du marché. Le projet commence par une veille outillée (papiers et code existants), puis cherche ce qui manque, en mesurant chaque idée avant d'y croire.*

## Pourquoi ce projet

L'idée de départ est simple : une stratégie par phase de marché (tendance, range, crise), activée selon la phase en cours. Le piège l'est aussi : **les régimes sont évidents après coup et flous en temps réel**. Le plan de projet (v2) pose donc le travail comme des hypothèses à réfuter, et fixe une référence simple à battre.

Cette première étape répond à trois questions :
1. Que dit la recherche, et quels papiers sont réellement repris par les autres ?
2. Que fait le code existant sur GitHub : ce qui marche, et surtout ce qui est faux ?
3. Peut-on déjà mesurer une erreur courante, pour savoir ce qu'il ne faut pas reproduire ?

L'objectif n'est pas d'agréger l'existant mais de trouver du nouveau. Cela passe par des essais ratés, notés dans un journal.

## Ce que j'ai fait

**1. Veille papiers** (`veille/papiers.py`). 24 requêtes réparties en quatre thèmes (détecteur, stratégies, allocation, validation) sont envoyées à **arXiv** (catégories q-fin, stat.ML, econ.EM) et à **OpenAlex** (revues, citations, références). Les deux versions d'un même article (prépublication et revue) sont fusionnées par titre. Un filtre finance élimine le hors-sujet, car « regime » ramène aussi de la science politique. « Repris dans d'autres recherches » est mesuré de deux façons :
- **citations globales** (OpenAlex) ;
- **citations locales** : combien de papiers *du corpus* citent ce papier. C'est la mesure la plus parlante, car elle dit ce que les chercheurs du sujet réutilisent.

La même logique fait remonter les **classiques hors requêtes** : très cités par le corpus, mais absents des résultats de recherche (Hamilton 1989, par exemple).

**2. Veille GitHub** (`veille/repos.py`). 25 requêtes sur l'API de recherche GitHub, plus une liste de dépôts de référence (jumpmodels, hmmlearn, vectorbt, nautilus_trader…). Pour chaque dépôt : étoiles, dernier push, licence, statut archivé, et un score de santé qui pénalise l'inactivité.

**3. Audit du code** (`veille/audit.py`). Chaque dépôt sélectionné est cloné, puis ses fichiers `.py` et `.ipynb` sont lus et passés à 8 règles qui cherchent les failles classiques des backtests (décodage de régimes sur toute la série, découpage aléatoire, normalisation globale, `bfill`, biais du survivant…). On vérifie aussi la présence de coûts et de tests. Ensuite, **relecture manuelle** d'une quinzaine de dépôts de régimes.

**4. Expérience E00** (`experiences/e00_anticipation.py`). Sur le Nasdaq-100 (test 2008–2024), avec le même modèle et la même règle de trading, on mesure ce que rapporte l'anticipation. On compare quatre niveaux d'honnêteté : tout décoder d'un coup, ajuster proprement mais décoder le test d'un bloc, inférence en ligne, inférence en ligne avec délai. Les écarts de Sharpe sont estimés par bootstrap par blocs appariés.

**5. Tests anti-anticipation** (`tests/`). Chaque calcul est refait avec les données coupées à la date T. Un dernier test vérifie que la méthode *détecte* bien une fuite quand il y en a une.

## Ce que ça donne

**Veille** : 2 232 papiers, 2 985 liens de citation internes et 413 dépôts. Classements dans [`resultats/veille/papiers.md`](resultats/veille/papiers.md).

| Les plus repris par le corpus | Cité par N papiers du corpus |
|---|---|
| Hamilton (1989), modèle à changement de régime markovien | 247 |
| Markowitz (1952), *Portfolio Selection* | 208 |
| Jegadeesh & Titman (1993), momentum | 162 |
| Moskowitz, Ooi & Pedersen (2012), *Time Series Momentum* | 132 |
| Ang & Bekaert (2002), *International Asset Allocation With Regime Shifts* | 92 |
| Moreira & Muir (2017), *Volatility-Managed Portfolios* | 73 |
| Bailey & López de Prado (2014), *The Deflated Sharpe Ratio* | 70 |

Parmi les papiers récents qui montent sur la détection : le *statistical jump model* (Shu, Yu & Mulvey 2024), ses extensions (Nystrup, Kolm & Lindström 2021 sur la sélection de variables ; Aydınhan et al. 2024 sur la version continue) et les prévisions de régime par actif (Shu, Yu & Mulvey 2024).

**Audit** ([`audit.md`](resultats/veille/audit.md), [`audit_verifie.md`](resultats/veille/audit_verifie.md)) sur 84 dépôts :
- 56 % ne modélisent aucun coût de transaction, 68 % n'ont aucun test et 83 % n'ont pas d'intégration continue.
- **Les expressions régulières ne trouvent pas les failles qui comptent.** Tous les soupçons forts relus étaient des faux positifs. Les deux failles graves confirmées n'ont déclenché aucune règle : des étiquettes HMM décodées sur tout l'historique servant de cible à un LSTM, et des numéros d'états qui changent au réentraînement alors que la position en dépend.
- Un bon exemple à imiter : QuhiQuhihi/regime_model (probabilités filtrées, fenêtre glissante, coûts, tests).

**E00 — le prix de l'anticipation** ([détail](resultats/experiences/e00_anticipation.md)), Nasdaq-100, test 2008–2024, net de 10 pb par bascule :

| Variante | Jump model : Sharpe | HMM : Sharpe | Drawdown max (JM) |
|---|---|---|---|
| Ajusté et décodé sur tout l'historique | 1,34 | 1,08 | −14 % |
| Ajusté sur l'entraînement, test décodé d'un bloc | 1,17 | 0,91 | −16 % |
| **Honnête (inférence en ligne)** | **0,78** | **0,76** | **−28 %** |
| Buy & hold | 0,70 | 0,70 | −50 % |

Le biais vaut +0,39 de Sharpe pour le jump model (IC 95 % : +0,18 à +0,58), **même avec un découpage entraînement/test propre**. La version honnête n'est pas meilleure que le buy & hold en Sharpe de façon mesurable, mais elle **divise presque par deux le drawdown**. Ajouter 1 à 5 jours de délai ne change rien de mesurable.

## Ce que j'en retiens

- Le piège le plus coûteux est aussi le plus discret. `predict()` sur la période de test, après un entraînement propre, donne l'apparence de la rigueur et ajoute environ 50 % au Sharpe.
- Le gain réaliste d'un détecteur de régime est une **réduction des pertes maximales**, pas une hausse du rendement. C'est ce qu'annonçait le plan.
- Un résultat surprenant (le HMM avec 5 jours de retard fait mieux) n'était que du bruit une fois l'intervalle de confiance calculé. Sans bootstrap, je l'aurais pris pour une découverte.
- L'audit statique sert à trier, pas à conclure. Il faut exécuter le code (test de troncature) pour voir une anticipation.
- Six pistes de découverte en sortent, chacune avec son test d'échec fixé à l'avance : [`docs/pistes.md`](docs/pistes.md).

## Limites

- **Veille** : le corpus dépend des requêtes. La recherche OpenAlex classe par pertinence, et le filtre finance laisse passer du bruit (ICO, pump-and-dump dans le thème crypto). Les citations OpenAlex sont incomplètes pour les prépublications. Semantic Scholar n'a pas été utilisé (débit limité sans clé).
- **GitHub** : la recherche publique exige tous les mots de la requête. Des dépôts pertinents mais mal décrits manquent forcément.
- **Audit** : les règles sont des expressions régulières. La relecture manuelle couvre une quinzaine de dépôts, pas les 84.
- **E00** : un seul marché, un seul découpage, des paramètres repris de l'exemple de la bibliothèque. Le test contient deux grands marchés baissiers dont dépend le résultat. Les intervalles de confiance supposent une dépendance de 20 jours au plus.
- **E03 (placebo)** : le timing du détecteur bat 98,5 % (HMM) et 95,8 % (JM) de placebos de mêmes durées sur le drawdown ([détail](resultats/experiences/e03_placebo.md)). Ce résultat repose presque entièrement sur l'automne 2008, il est à la limite pour le JM (94,2 % à coûts ×3) et il porte sur une période déjà vue par E00. Il reste à répliquer sur d'autres marchés.
- **E04 (références)** : le jump model ne fait pas mieux qu'un ciblage de volatilité de 3 lignes (écart de drawdown +0,2 point, IC [−8,2 ; +12,7]), et une règle 200 jours seule a le meilleur drawdown ([détail](resultats/experiences/e04_reference.md)). Un seul marché, une période déjà vue, et des IC de drawdown indicatifs et larges.
- **E09 (4 autres marchés)** : le détecteur ne fait mieux que le ciblage de volatilité sur aucun des 4 marchés (S&P 500, DAX, Nikkei, FTSE), et le placebo d'E03 ne se réplique pas. Le biais d'anticipation, lui, se réplique partout ([détail](resultats/experiences/e09_replication.md)). Les IC de drawdown sont larges : c'est une absence de preuve d'avantage, pas une preuve d'absence.
- **E08 (outil anti-anticipation)** : `outils/anticipation.py` retrouve les 200 fuites d'un corpus de test sans fausse alerte, là où une troncature sur 30 dates au hasard en rate 64 ([détail](resultats/experiences/e08_harnais.md)). Le corpus a été construit par moi, l'outil ne perturbe que les rendements et les prix, il s'applique à une fonction de signal (pas à une boucle de backtest), et un rapport « aucune fuite vue » ne prouve rien.
- Rien ici n'est un conseil en investissement.

## Documentation

| Fichier | Contenu |
|---|---|
| [`docs/JOURNAL_SESSION.md`](docs/JOURNAL_SESSION.md) | Tout ce qui a été fait, session par session, avec les erreurs et les impasses |
| [`docs/pistes.md`](docs/pistes.md) | 36 pistes de découverte (nouveauté, coût, priorité) + 28 idées en réserve |
| [`docs/hypotheses.md`](docs/hypotheses.md) | Registre de 45 hypothèses, chacune avec son test et son seuil d'échec |
| [`docs/plans.md`](docs/plans.md) | 8 plans possibles, matrice de décision, recommandation, 10 prochaines sessions |
| [`docs/protocoles/`](docs/protocoles/) | Protocoles préenregistrés E01–E08 et modèle |
| [`docs/lectures.md`](docs/lectures.md) | Liste de lecture classée et modèle de fiche |
| [`docs/donnees.md`](docs/donnees.md) | Sources de données à évaluer, checklist qualité |
| [`docs/journal_essais.md`](docs/journal_essais.md) | Journal des essais (compteur pour le Deflated Sharpe Ratio) |
| [`docs/questions_ouvertes.md`](docs/questions_ouvertes.md) | Décisions à prendre |
| [`docs/MASTER_PROMPT.md`](docs/MASTER_PROMPT.md) | Prompt à coller au début d’une session Claude Code (et variantes courtes) |
| [`docs/reprendre_sur_mac.md`](docs/reprendre_sur_mac.md) | Reprendre le projet en local avec Claude Code |
| [`docs/skills_cli.md`](docs/skills_cli.md) | Skills et plugins utiles pour le CLI |
| [`resultats/veille/anteriorite.md`](resultats/veille/anteriorite.md) | Travaux existants proches de chaque piste |

## Lancer le projet

```bash
cd projets/regimes
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m veille.papiers               # arXiv + OpenAlex, quelques minutes la première fois
python -m veille.repos                 # API de recherche GitHub, ~4 min (10 requêtes/min sans jeton)
python -m veille.audit 90              # clone et audite ~85 dépôts (plusieurs Go dans data/repos)
python -m veille.anteriorite           # antériorité par piste (OpenAlex)
python -m experiences.e00_anticipation # ~2 min
python -m pytest                       # tests anti-anticipation
```

Toutes les réponses d'API sont mises en cache dans `data/cache/` (non versionné) : une relance ne refait aucune requête.

## Stack

- Python 3.13
- requests pour arXiv, OpenAlex et l'API GitHub (avec cache disque et pauses polies)
- pandas pour le corpus, les classements et les backtests
- hmmlearn (HMM gaussien) et jumpmodels (statistical jump model de Shu, Yu & Mulvey)
- scipy pour le filtre avant du HMM (log-sum-exp), écrit à la main car hmmlearn ne fournit que le lissage
- pytest

## Statut

En cours. Étape 1 faite (veille, audit, E00). Recherche et planification faites : pistes, hypothèses, plans et protocoles. Prochaine étape recommandée : le Plan B (« tuer vite »), avec E03 (placebo), E04 (référence et volatilité seule) et E05 (coûts de crise), avant tout MVP. Voir [`docs/plans.md`](docs/plans.md).

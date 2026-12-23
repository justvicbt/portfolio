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

**6. Plan « tuer vite »** : les tests qui pouvaient invalider le projet, chacun préenregistré dans `docs/protocoles/` avant d'être lancé :
- **E03** : le timing du détecteur bat-il des régimes aléatoires de mêmes durées (placebo) ?
- **E04** : bat-il des références simples, à savoir une règle 200 jours et surtout un ciblage de volatilité de 3 lignes ?
- **E09** : les conclusions tiennent-elles sur 4 autres marchés (S&P 500, DAX, Nikkei 225, FTSE 100), avec le même code et sans toucher aux paramètres ?

**7. Un outil anti-anticipation** (`outils/anticipation.py`, E08). Il exécute un calcul de signaux et vérifie, date par date, que le futur ne l'influence pas : troncature, plus 4 perturbations des données postérieures à T. Il a été validé sur un corpus de fuites connues, puis appliqué à la chaîne complète du projet (`experiences/audit_signaux.py`).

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

Le biais vaut +0,39 de Sharpe pour le jump model (IC 95 % : +0,18 à +0,58), **même avec un découpage entraînement/test propre**. La version honnête n'est pas meilleure que le buy & hold en Sharpe de façon mesurable, mais elle **divise presque par deux le drawdown**. Ajouter 1 à 5 jours de délai ne change rien de mesurable. La référence honnête retenue ensuite est **D+1** (décision à la clôture de t, exécution le surlendemain, comme Shu et al. 2024) : Sharpe 0,79 (JM) et 0,81 (HMM).

**Le détecteur contre un ciblage de volatilité, et le biais, sur 5 marchés** (E04 et E09, test de 2008 à 2024 pour le Nasdaq-100 et à 2026 pour les autres, 10 pb) :

| Marché | Drawdown : JM D+1 − ciblage de vol [IC 95 %] | Biais de Sharpe : `predict()` d'un bloc − en ligne [IC 95 %] |
|---|---|---|
| Nasdaq-100 | +0,2 pt [−8,2 ; +12,7] | +0,39 [+0,18 ; +0,58] |
| S&P 500 | +3,2 pt [−13,9 ; +15,3] | +0,62 [+0,39 ; +0,87] |
| DAX | +8,8 pt [−13,2 ; +27,9] | +0,86 [+0,56 ; +1,11] |
| Nikkei 225 | +1,1 pt [−19,5 ; +19,5] | +0,55 [+0,35 ; +0,75] |
| FTSE 100 | +1,4 pt [−15,8 ; +26,3] | +0,67 [+0,47 ; +0,91] |

- **Le détecteur ne fait mieux que le ciblage de volatilité sur aucun marché** ([E04](resultats/experiences/e04_reference.md), [E09](resultats/experiences/e09_replication.md)). Les estimations ponctuelles lui sont légèrement favorables, mais les IC sont larges : c'est une absence de preuve d'avantage, pas une preuve d'absence.
- **Le biais d'anticipation se réplique sur les 5 marchés**, avec des IC loin de zéro. Sur le DAX, il fait passer le Sharpe du JM de 0,07 à 0,93.
- **Le placebo d'E03 ne se réplique pas** : le timing ne bat nettement le hasard que sur le Nasdaq-100 et le S&P 500 ([E03](resultats/experiences/e03_placebo.md)).
- Hors des États-Unis, aucune stratégie ne bat le buy & hold en Sharpe. Le HMM a même un Sharpe négatif sur le DAX et le FTSE.

**Coûts de crise** ([E05](resultats/experiences/e05_couts_crise.md)) : avec des coûts doublés ou quadruplés quand la volatilité est élevée, le ciblage de volatilité garde **91 à 98 %** de sa réduction de drawdown sur les 5 marchés (H10 non réfutée). Un coût triplé en permanence pèse plus : sur le FTSE, il garde 54 % de sa réduction de drawdown, et son écart de Sharpe contre le buy & hold devient significativement négatif.

**Le JM par-dessus le ciblage de volatilité** ([E10](resultats/experiences/e10_jm_vol.md), 3 marchés jamais vus : Hang Seng, TSX, SMI) : multiplier la position du ciblage de vol par le signal du JM ne réduit pas le drawdown de façon mesurable (+20,6, +10,0 et +2,1 points, IC contenant zéro ; H47 réfutée, faible puissance). Le JM seul non plus : **H9 est réfutée sur 8 marchés**. Sur le Hang Seng, le ciblage de vol lui-même ne protège pas de la baisse lente de 2018–2024 (−59 % contre −60 % pour le buy & hold).

**La référence passe-t-elle le placebo ?** ([E12](resultats/experiences/e12_placebo_vol.md), 8 marchés, à la suite d'une revue critique) : mêmes positions que le ciblage de volatilité, remises au hasard par blocs de 60 jours. Sur le **drawdown maximal**, le vrai ciblage bat au moins 95 % de ses placebos sur 6 marchés sur 8 ; sur la **CDaR à 95 %** (pires jours de plusieurs épisodes), sur 3 seulement, et le Hang Seng fait pire que 95 % d'entre eux. H48 non concluant : le timing du ciblage ne se distingue nettement du hasard que sur le pire épisode. Qu'il protège des krachs rapides et non des baisses lentes est une conjecture, pas encore testée.

**Avec dividendes et cash rémunéré** ([E13](resultats/experiences/e13_rendement_total.md), États-Unis) : aucune conclusion ne change (0 sur 18 contrôles). Sur le S&P 500 en rendement total, le ciblage de volatilité a un Sharpe de 0,76 contre 0,61 pour le buy & hold, et un drawdown maximal de −23,5 % contre −51,8 % ; l'écart de Sharpe reste non significatif.

**Test conjoint sur les 8 marchés** ([E14](resultats/experiences/e14_conjoint.md)) : en rééchantillonnant les marchés sur les mêmes dates, l'écart moyen de CDaR du JM × ciblage sur le ciblage seul vaut +6,7 points, IC [−3,3 ; +21,0]. Le « 8 sur 8 » ponctuel ne survit pas à la dépendance entre marchés (environ 1,4 à 1,9 marché indépendant sur 8).

**Outil anti-anticipation** ([E08](resultats/experiences/e08_harnais.md), [audit](resultats/audit/audit_signaux.md)) :
- **Sur un corpus de 15 cas × 20 graines**, il trouve les 200 fuites, sans fausse alerte sur les 100 cas propres. Une troncature sur 30 dates tirées au hasard en rate 64, dont le Viterbi d'E00 16 fois sur 20.
- **Sur 4 dépôts GitHub**, il juge les 4 comme prévu.
- **Sur la chaîne du projet** (604 dates simulées, des prix au rendement net), il ne signale que les 2 variantes qui fuient par construction.

## Ce que j'en retiens

- Le piège le plus coûteux est aussi le plus discret. `predict()` sur la période de test, après un entraînement propre, donne l'apparence de la rigueur et ajoute environ 50 % au Sharpe.
- Le gain réaliste d'un détecteur de régime est une **réduction des pertes maximales**, pas une hausse du rendement. C'est ce qu'annonçait le plan.
- Un résultat surprenant (le HMM avec 5 jours de retard fait mieux) n'était que du bruit une fois l'intervalle de confiance calculé. Sans bootstrap, je l'aurais pris pour une découverte.
- L'audit statique sert à trier, pas à conclure. Il faut exécuter le code (test de troncature) pour voir une anticipation.
- Six pistes de découverte en sortent, chacune avec son test d'échec fixé à l'avance : [`docs/pistes.md`](docs/pistes.md).
- Sur 5 marchés, un détecteur de régime ne fait pas mieux qu'un ciblage de volatilité de 3 lignes. La référence simple à battre doit être écrite avant le détecteur, pas après.
- Un résultat qui tient sur un marché ne tient pas forcément ailleurs : le placebo d'E03, la supériorité du HMM et la règle 200 jours se sont tous effondrés à la réplication. Le biais d'anticipation, lui, a tenu partout.
- La référence simple doit passer les mêmes épreuves que le modèle qu'elle a battu. Le ciblage de volatilité, jugé par un placebo, ne bat nettement le hasard que sur le pire épisode (E12). Une explication écrite après coup (krachs rapides contre baisses lentes) reste une conjecture tant qu'elle n'est pas testée.
- Un résultat qui va dans le même sens sur 8 marchés sans être significatif nulle part reste une absence de preuve. Il mérite un test plus puissant fixé à l'avance, pas une conclusion (R34).
- Un test de troncature sur quelques dates peut rater le décodage d'un bloc, car l'état ne change qu'autour des bascules de régime. Pour un détecteur de régime, il faut tester **toutes** les dates.

## Limites

- **Veille** : le corpus dépend des requêtes. La recherche OpenAlex classe par pertinence, et le filtre finance laisse passer du bruit (ICO, pump-and-dump dans le thème crypto). Les citations OpenAlex sont incomplètes pour les prépublications. Semantic Scholar n'a pas été utilisé (débit limité sans clé).
- **GitHub** : la recherche publique exige tous les mots de la requête. Des dépôts pertinents mais mal décrits manquent forcément.
- **Audit** : les règles sont des expressions régulières. La relecture manuelle couvre une quinzaine de dépôts, pas les 84.
- **E00** : un seul marché, un seul découpage, des paramètres repris de l'exemple de la bibliothèque. Le test contient deux grands marchés baissiers dont dépend le résultat. Les intervalles de confiance supposent une dépendance de 20 jours au plus.
- **E03 (placebo)** : le timing du détecteur bat 98,5 % (HMM) et 95,8 % (JM) de placebos de mêmes durées sur le drawdown ([détail](resultats/experiences/e03_placebo.md)). Ce résultat repose presque entièrement sur l'automne 2008, il est à la limite pour le JM (94,2 % à coûts ×3) et il porte sur une période déjà vue par E00. **Il ne se réplique pas** sur les 4 autres marchés d'E09.
- **E04 (références)** : le jump model ne fait pas mieux qu'un ciblage de volatilité de 3 lignes (écart de drawdown +0,2 point, IC [−8,2 ; +12,7]), et une règle 200 jours seule a le meilleur drawdown ([détail](resultats/experiences/e04_reference.md)). Un seul marché, une période déjà vue, et des IC de drawdown indicatifs et larges.
- **E09 (4 autres marchés)** : le détecteur ne fait mieux que le ciblage de volatilité sur aucun des 4 marchés (S&P 500, DAX, Nikkei, FTSE), et le placebo d'E03 ne se réplique pas. Le biais d'anticipation, lui, se réplique partout ([détail](resultats/experiences/e09_replication.md)). Les IC de drawdown sont larges : c'est une absence de preuve d'avantage, pas une preuve d'absence.
- **E08 (outil anti-anticipation)** : `outils/anticipation.py` retrouve les 200 fuites d'un corpus de test sans fausse alerte, là où une troncature sur 30 dates au hasard en rate 64 ([détail](resultats/experiences/e08_harnais.md)). Le corpus a été construit par moi, l'outil ne perturbe que les rendements et les prix, il s'applique à une fonction de signal (pas à une boucle de backtest), et un rapport « aucune fuite vue » ne prouve rien. L'audit de la chaîne du projet porte sur une seule série simulée.
- **E05 (coûts de crise)** : le barème ×1/2/4 est une hypothèse, pas une calibration sur des spreads réels, et il n'y a pas d'impact de marché. Le drawdown maximal repose sur la crise de 2008 presque partout, et la réduction de drawdown n'est significative que sur le Nasdaq-100 et le S&P 500 ([détail](resultats/experiences/e05_couts_crise.md)).
- **E10 (JM × vol)** : IC de drawdown de 33 à 64 points de large, donc un gain de quelques points resterait invisible. Les drawdowns maximaux comparés ne sont pas les mêmes épisodes selon la variante, et le JM évite 2008 parce qu'il est déjà hors du marché au début du test ([détail](resultats/experiences/e10_jm_vol.md)).
- **E12 (placebo du ciblage)** : 8 marchés déjà vus et corrélés (0,46), une seule taille de bloc, exposition constante calculée sur la période de test. Le verdict dépend de la métrique (drawdown maximal ou CDaR), et c'est dit ([détail](resultats/experiences/e12_placebo_vol.md)).
- **Rendements** : seuls les États-Unis ont été vérifiés en rendement total avec cash rémunéré (E13, Nasdaq-100 sans dividendes). Les autres marchés restent en indices de prix (sauf le DAX), avec un cash à 0 %.
- Rien ici n'est un conseil en investissement.

## Documentation

| Fichier | Contenu |
|---|---|
| [`docs/JOURNAL_SESSION.md`](docs/JOURNAL_SESSION.md) | Tout ce qui a été fait, session par session, avec les erreurs et les impasses |
| [`docs/pistes.md`](docs/pistes.md) | 36 pistes de découverte (nouveauté, coût, priorité) + 33 idées en réserve |
| [`docs/hypotheses.md`](docs/hypotheses.md) | Registre de 46 hypothèses, chacune avec son test et son seuil d'échec |
| [`docs/plans.md`](docs/plans.md) | 8 plans possibles, matrice de décision, recommandation, 10 prochaines sessions |
| [`papier/`](papier/README.md) | Le papier du projet, en français et en anglais (format arXiv, PDF compilés), mis à jour après chaque expérience |
| [`outils/README.md`](outils/README.md) | L'outil anti-anticipation : principe, utilisation, limites, validation |
| [`docs/protocoles/`](docs/protocoles/) | Protocoles préenregistrés E01–E14 et modèle (E03, E04, E05, E08, E09, E10, E12, E13 et E14 lancés ; E11 en cours) |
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
python -m experiences.e00_anticipation # ~10 s
python -m experiences.marches          # données des 4 autres marchés (Yahoo ; le CAC 40 est réservé au test final)
python -m experiences.e03_placebo      # placebo, quelques minutes
python -m experiences.e04_reference    # références simples
python -m experiences.e09_replication  # réplication sur 4 marchés
python -m experiences.e08_harnais      # validation de l'outil anti-anticipation, ~1 h
python -m experiences.audit_signaux    # audit de la chaîne du projet, ~1 h 45
python -m pytest                       # tests anti-anticipation (~20 s)
```

Toutes les réponses d'API sont mises en cache dans `data/cache/` (non versionné) : une relance ne refait aucune requête.

Sur macOS avec Python 3.14, `hmmlearn` n'a pas de wheel et doit être compilé : `SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk ARCHFLAGS="-arch arm64" pip install -r requirements.txt` (la compilation échoue avec le SDK 27).

## Stack

- Python 3.14
- requests pour arXiv, OpenAlex et l'API GitHub (avec cache disque et pauses polies)
- pandas pour le corpus, les classements et les backtests
- hmmlearn (HMM gaussien) et jumpmodels (statistical jump model de Shu, Yu & Mulvey)
- scipy pour le filtre avant du HMM (log-sum-exp), écrit à la main car hmmlearn ne fournit que le lissage
- pytest

## Statut

En cours (21/12/2026 ; forward test E11 en marche, fin vers mi-février 2027).
- **Fait** : veille, audit, E00, puis le Plan B (« tuer vite ») : E03, E04, la réplication E09 et E05 (coûts de crise), puis E10 (JM × vol). Conclusion : sur 8 marchés, le détecteur ne montre aucun avantage mesurable sur un ciblage de volatilité, alors que le biais d'anticipation se réplique partout.
- **Décision D1, prise le 18/12/2026** : Plan F, avec le ciblage de volatilité comme référence de toute expérience future, et Plan D, avec l'outil anti-anticipation, validé par E08 et appliqué à la chaîne du projet.
- **E05 fait le 19/12/2026** : le ciblage de volatilité résiste aux coûts de crise sur les 5 marchés (H10 non réfutée).
- **E10 fait le 19/12/2026** : le JM n'ajoute rien de mesurable au ciblage de volatilité sur 3 marchés jamais vus (H47 réfutée).
- **Forward test en cours depuis le 19/12/2026** ([E11](docs/protocoles/E11_forward_vol_spx.md)) : ciblage de volatilité sur le S&P 500, 40 séances, simulation maison. Il mesure la fidélité du signal en direct (H45), pas la performance. État : [`resultats/forward/etat.md`](resultats/forward/etat.md).
- **Revue critique du 19/12/2026** : outils de puissance, réserve US 1926–1984 figée, E12 fait (le timing du ciblage ne bat nettement le hasard que sur le pire épisode), E13 fait (dividendes et cash ne changent aucune conclusion aux États-Unis).
- **E14 fait le 20/12/2026** : le JM n'apporte rien de mesurable en moyenne sur 8 marchés (H50 réfutée, absence de preuve).
- **Décisions du 21/12/2026** : l'idée d'origine (une stratégie par régime, H2 et H3) est **reportée**, pas abandonnée (NP-25 tranchera) ; le test final sur les réserves sera une **estimation** (D12), préenregistrée publiquement sur OSF ; passage à l'argent réel seulement après le forward E11 et le critère F4 v2.
- **Revue n°4 (dossier v2, 20/12/2026)** : défaut corrigé dans le bootstrap à blocs fixes (bords sous-pondérés) ; recalcul des 336 intervalles publiés ([E35](resultats/experiences/e35_recalcul.md) : 10 statuts secondaires changent près de zéro, aucun verdict) ; **placebo conjoint d'E12 (E36) : le timing du ciblage n'est pas démontré en moyenne sur 7 marchés** (+6,4 pt de CDaR, p = 0,074, effet inférieur à 10,6 pt ; j'avais prédit le contraire) ; les résultats sans puissance s'écrivent désormais « non démontrée, effet inférieur à X ».
- **Feuille de route (dossier complet v2, [`docs/plans.md`](docs/plans.md))** : quatre papiers (P1 existant, P2 « quand le ciblage protège-t-il ? », P3 optionnel, note N1) et 17 tâches en 4 phases. Faites : dépendance entre marchés et E14, 12 fiches d'antériorité. Ensuite : pré-test d'autocorrélation, fuite de fuseau horaire, papier P1 v2, datation des épisodes ; fin du forward vers mi-février 2027 ; préenregistrement final unique, puis tests sur le CAC 40 et les États-Unis 1926–1984. Budget : 200 essais (124 consommés).
- **Session du 21/12/2026** (phase 1 à 3 du dossier v2) :
  - **le timing du ciblage n'est démontré nulle part** : ni en moyenne contre des placebos (E36), ni par épisode au-delà d'un nul GARCH (E21) ; une loi simple de la protection surestime celle-ci (E28), surtout parce que le ciblage réduit sa position pendant les rebonds (E40) ;
  - **les variantes publiées** (Wang-Yan, Bongaerts : E22) et la **défense à deux vitesses** (E20) ne battent pas le ciblage standard de façon démontrée ;
  - **outil anti-anticipation enrichi** : version horodatée contre les fuites de fuseau horaire (E24, E33 : jusqu'à +2,9 de Sharpe illusoire pour une stratégie meneur-suiveur) et gravité d'une fuite par métrique (E38) ;
  - **risque** : scénarios de crise rejoués (E39, E39b : l'arrêt de −9 % se déclenche toujours ; la protection est modeste dans les baisses lentes), fiche de risque de modèle, surveillance par e-processus (NP-20) ;
  - **réserves** : US 1885–1925 (Schwert) gelée sans lecture ; puissance du test final calculée (NP-35) : le test final sera une estimation (D12).
- **Revue critique n°5 (22/12/2026)** : errata sur la crise de 2008 (classée par son pic, en 2007, elle manquait dans les épisodes dits « 2008–2026 »), modèle de protocole v3, et deux expériences :
  - **le timing du ciblage semble coûter surtout dans les baisses lentes** ([E46](docs/protocoles/E46_timing_vitesse.md), exploratoire : corrélation 0,53 sur 7 indices, au-delà de nuls GARCH et GJR). **Ce lien ne se retrouve pas sur 49 secteurs américains** avant 2008 ([E30](docs/protocoles/E30_vitesse_secteurs.md), 23/12/2026 : 0,08, sous les deux seuils). Il reste à trancher au test final ;
  - **en moyenne, le timing a coûté pendant les baisses d'au moins 10 %** ([E48](docs/protocoles/E48_timing_moyen.md), 23/12/2026, exploratoire) : le ciblage y est moins investi, mais ses mouvements annulent ce gain. L'hypothèse est née de ces données. Elle est **répliquée, pas démontrée**, sur huit indices jamais utilisés ([E49](docs/protocoles/E49_replication_indices.md)), mais presque toujours pendant les mêmes crises : seul le test final peut la confirmer ;
  - **à exposition égale, le filtre de tendance n'apporte rien de mesurable** ([E44](docs/protocoles/E44_exposition_egale.md) : +0,1 pt de CDaR, IC [−8,2 ; +4,1]). La prudence explique 97 % du gain vu dans E20 ;
  - **les intervalles du test final sont choisis d'avance sur données simulées** ([E45](docs/protocoles/E45_intervalle_final.md)) : l'intervalle habituel est trop étroit pour comparer le ciblage au buy & hold ;
  - **le timing ne coûte pas plus en état de rebond qu'ailleurs** ([E47](docs/protocoles/E47_etat_rebond.md), 23/12/2026, exploratoire) : l'hypothèse est abandonnée, et la règle qui devait en découler ne sera pas testée.
- **Garde-fous** : CAC 40, US 1926–1984 et US 1885–1925 réservés au test final unique. Le journal compte **151 essais**, sur un budget de 200, et 31 tests d'hypothèses.

Voir [`docs/plans.md`](docs/plans.md) et [`docs/JOURNAL_SESSION.md`](docs/JOURNAL_SESSION.md).

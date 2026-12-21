# Projet « Régimes de marché » — instructions pour Claude Code

Lis ce fichier en entier avant d'agir dans ce dossier.

## Contexte
Projet de recherche personnel de Victor (conformité et risques depuis 2021, MSc Data, IA & finance). Le but : des bots de trading qui s'adaptent au régime de marché. Le projet est mené comme une **recherche réfutable** : hypothèses écrites à l'avance, protocoles préenregistrés, journal de tous les essais. Le plan d'origine (v2) est résumé dans `README.md`. Les pistes, hypothèses et plans sont dans `docs/`.

## Où en est le projet
Lire dans cet ordre : `docs/JOURNAL_SESSION.md` (ce qui a été fait et pourquoi), `docs/plans.md` (plan recommandé et 10 prochaines sessions), `docs/hypotheses.md` (registre et statuts), `docs/journal_essais.md` (compteur d'essais).

## Règles non négociables
1. **Pas d'anticipation.** Toute variable, tout signal et toute normalisation n'utilisent que des données ≤ T. Les régimes se lisent en ligne (`predict_online`, filtre avant), jamais avec `predict()` d'un jump model, le Viterbi sur toute la série ou `smoothed_marginal_probabilities`, sauf pour décrire le passé. Chaque nouveau calcul de signal reçoit un test de troncature dans `tests/`.
2. **Préenregistrer avant de tester.** Une expérience sur données de test commence par un protocole dans `docs/protocoles/` (modèle : `_modele.md`), avec le critère de décision écrit. Pas de lancement sur le test tant que le protocole n'est pas rempli.
3. **Journal des essais.** Chaque variante évaluée sur des données de test ajoute une ligne à `docs/journal_essais.md` et met à jour le compteur (nécessaire au Deflated Sharpe Ratio). Les échecs se notent aussi.
4. **Statistiques honnêtes.** Les comparaisons de stratégies se font par écarts appariés avec IC à 95 % (bootstrap par blocs circulaires : `outils/puissance.indices_bootstrap` ; `e00_anticipation.py::ic_ecart_sharpe` garde l'ancien schéma, aux bords sous-pondérés, pour reproduire E00 à E14 seulement). Ne jamais présenter un Sharpe seul comme une découverte.
5. **Coûts toujours inclus** (10 pb par changement de position par défaut, stress à ×2 et ×3).
6. **Mettre à jour le registre** `docs/hypotheses.md` après chaque expérience (statut + lien vers le résultat).

## Git et publication
- **Ne jamais pousser** (`git push`) ni créer de pull request sans une demande explicite de Victor dans la conversation en cours.
- **Pas de mention de Claude comme co-auteur** dans les commits ni les PR (réglé par `attribution` dans `.claude/settings.json` ; ne pas ajouter de ligne `Co-Authored-By` à la main).
- Ne jamais commiter `data/` (caches, clones, données), `.env`, des clés d'API ou des données sous licence restrictive.

## Feuille de route
- Source : le « dossier complet pour Claude Code (v2) » du 20/12/2026 (PDF chez Victor), résumé dans `docs/dossier_2026-12-20_v2.yaml` (remplace `dossier_2026-12-19.yaml`) (phases, papiers P1/P2/P3/N1, remplacements, interdits). Une réserve (CAC 40, US 1926–1984, US 1885–1925 de Schwert) ne se consomme qu'une fois, dans un préenregistrement final unique ; aucune donnée d'avant 1985 en exploration ; préférer les paramètres publiés aux seuils maison. **Budget : 200 essais au total avant les tests finaux**, deux compteurs (variantes, tests). Un test confirmatoire n'est lancé que si son MDE vaut au plus 1,5 fois l'effet plausible ; un IC qui contient zéro s'écrit « non démontrée, effet inférieur à X ». Tout recalcul sur données de test passe aussi par un protocole validé. Nouvelles expériences : `outils/puissance.indices_bootstrap` (blocs circulaires) ; `indices_bootstrap_ancien` seulement pour reproduire E12/E14.

## Papier
- Le papier `papier/` (français et anglais, format arXiv) est **mis à jour après chaque expérience** consignée au journal (étape 7 de la skill `journal-essai`) : mêmes changements dans les deux langues, chiffres repris des fichiers de résultats, puis `python -m papier.construire`. Auteur : Victor Bessaguet, chercheur indépendant (D9, tranchée le 21/12/2026) ; sections « Disponibilité des données et du code » et « Usage d'outils d'IA », annexe des commits de protocoles (à compléter à chaque nouvelle expérience) ; empreintes des données dans `resultats/donnees/empreintes.md`.

## Style
- Tout en **français** : code, commentaires, docstrings, README, résultats (comme le reste du portfolio).
- Les README suivent `../../modele-projet/README.md` : pourquoi, ce que j'ai fait, ce que ça donne, ce que j'en retiens, limites, lancer le projet, stack, statut.
- Documenter ce qui n'a pas marché autant que ce qui a marché. Les limites comptent plus que le reste.

## Commandes
```bash
source .venv/bin/activate
python -m pytest                          # tests anti-anticipation
python -m experiences.e00_anticipation    # expérience de référence (~10 s)
python -m experiences.marches             # données multi-marchés + contrôle qualité (CAC 40 réservé)
python -m experiences.e08_harnais         # validation de l'outil anti-anticipation (~1 h ; « depots » : dépôts seuls)
python -m experiences.audit_signaux       # audit de la chaîne E04/E09 sur toutes les dates (~1 h 45, reprend)
python -m experiences.e05_couts_crise     # E05 coûts de crise (refuse de tourner tant que le protocole n'est pas validé)
python -m experiences.e10_jm_vol          # E10 JM × vol contre vol seul (refuse de tourner tant que le protocole n'est pas validé)
python -m experiences.e11_forward jour    # E11 forward test quotidien (« enveloppe », « demarrer » ; refuse avant validation)
python -m experiences.e12_placebo_vol      # E12 placebo du ciblage de vol (« puissance » : MDE sur l'entraînement ; refuse avant validation)
python -m experiences.e13_rendement_total  # E13 rendement total + cash (« controle » : structure ; refuse avant validation)
python -m papier.construire               # papier FR + EN (figures depuis les CSV, PDF via Tectonic) : à relancer après chaque expérience
python -m experiences.dependance_marches  # dépendance entre marchés (1 j, corrigée, 2 j, hebdo) et n_eff, exploratoire
python -m experiences.e14_conjoint        # E14 test conjoint 8 marchés (« puissance » : MDE sur l'entraînement ; refuse avant validation)
python -m experiences.e35_recalcul        # E35 recalcul des IC publiés, bootstrap circulaire (0 essai ; refuse avant validation)
python -m experiences.e36_placebo_conjoint # E36 placebo conjoint, 7 marchés (« puissance » ; refuse avant validation)
python -m experiences.puissance_finale     # NP-35 puissance du test final (dates publiées + entraînement ; aucune donnée de la réserve)
python -m experiences.np28_autocorrelation # NP-28 ratios de variance et autocorrélations, entraînement seulement (0 essai)
python -m experiences.e24_fuseaux_outil   # E24 outil horodaté contre fuite de fuseau, simulé (refuse avant validation)
python -m experiences.e33_fuseaux_sharpe  # E33 Sharpe illusoire de l'alignement par date, entraînement (refuse avant validation)
python -m experiences.e21_choc_protection # E21 choc × protection contre nuls GARCH/GJR (« puissance » : entraînement ; refuse avant validation)
python -m experiences.dec01_simulation   # DEC-01 : loi de protection vérifiée sur simulé seulement (formule figée : outils/protection.py)
python -m experiences.e28_loi_protection  # E28 loi de protection contre constante (« puissance » : simulé ; refuse avant validation)
python -m experiences.e39_scenarios      # E39 scénarios transplantés pour la stratégie d'E11 (refuse avant validation)
python -m experiences.np20_simulation     # NP-20 e-processus de calibration : fausses alertes et délai (simulé, entraînement)
python -m experiences.np20_ombre          # NP-20 e-processus en ombre sur E11 (lecture seule)
python -m experiences.e40_decomposition  # E40 décomposition exposition / timing (génératif ; refuse avant validation)
python -m experiences.e22_variantes      # E22 variantes publiées du ciblage (« puissance » : entraînement ; refuse avant validation)
python -m experiences.e20_deux_vitesses  # E20 défense à deux vitesses (« puissance » : entraînement ; refuse avant validation)
python -m experiences.e38_m4            # E38 cas M4 (fuite d'échelle de Moreira-Muir) et gravité par métrique (refuse avant validation)
python -m experiences.mde_a_posteriori     # MDE a posteriori d'E04, E09, E10 (lit les IC publiés)
python -m experiences.reserve_us          # gèle la réserve US 1926–1984 (structure seulement, aucun rendement)
python -m experiences.reserve_schwert     # gèle la réserve US 1885–1925 de Schwert (R42 ; structure seulement ; fichier non redistribué)
# E11 tourne seul via launchd (~/Library/LaunchAgents/regimes.forward-e11.plist, tous les jours à 7 h 30, journal data/forward/launchd.log).
# Arrêter : launchctl bootout gui/$(id -u)/regimes.forward-e11 ; lancer à la main : launchctl kickstart gui/$(id -u)/regimes.forward-e11
python -m veille.papiers                  # veille arXiv/OpenAlex (cache dans data/cache)
python -m veille.repos                    # veille GitHub
python -m veille.audit 90                 # audit statique des dépôts (plusieurs Go)
python -m veille.anteriorite              # antériorité par piste
```

## Organisation
- `veille/` : collecte et audit (papiers, dépôts, antériorité). `veille/http.py` met tout en cache.
- `experiences/` : un fichier par expérience (`eXX_nom.py`), qui lit ses données, écrit dans `resultats/experiences/`.
- `tests/` : tests anti-anticipation et tests unitaires.
- `resultats/` : sorties versionnées (CSV, Markdown). Pas de résumés de papiers (droits des éditeurs).
- `docs/` : pistes, hypothèses, plans, protocoles, lectures, données, journaux.
- `.claude/skills/` : skills du projet (fiche de lecture, préenregistrement, audit d'anticipation, journal, revue de backtest).

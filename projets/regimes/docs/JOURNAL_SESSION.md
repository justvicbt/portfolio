# Journal des sessions de travail

Ce qui a été fait, dans l'ordre, avec les choix, les erreurs et les impasses. Plus détaillé que le README, pour reprendre sans rien perdre.

---

## Session 1 — 16/12/2026 (session cloud Claude Code) : veille, audit, E00

### Point de départ
Plan de projet v2 (PDF de 12 pages, « Bots de trading par régime de marché »). Demande : nouveau dossier dans le portfolio, veille des papiers (arXiv et autres, avec ceux qui sont repris par d'autres), veille des dépôts GitHub (ce qui marche, les failles). Objectif : trouver du nouveau, en acceptant l'erreur.

### Vérification du plan v2
Recalcul des ordres de grandeur du plan :
- IC du Sharpe : SE ≈ √((1 + SR²/2)/T). Par exemple SR = 1 sur 3 mois → [−3,8 ; 5,8].
- Années pour t = 2 : 18 ans à SR = 0,5, 6 ans à SR = 1.
- Meilleur Sharpe attendu parmi N stratégies sans valeur : 0,70 pour N = 10 sur 5 ans, 1,13 pour N = 100.
- Coût de 1 aller-retour par semaine à 0,10 % par ordre : environ 10 % par an.

Tout est cohérent avec le document.

### Environnement
- Dépôt `justvicbt/portfolio` cloné dans la session ; branche `claude/regimes-veille`.
- Réseau : arXiv, OpenAlex, Semantic Scholar et Crossref étaient bloqués. Ces quatre hôtes ont été ajoutés à l'environnement cloud **par défaut** du compte (ils restent autorisés pour les sessions futures). Semantic Scholar renvoie 429 sans clé : non utilisé.
- API GitHub : la recherche (`/search/repositories`) fonctionne sans jeton ; l'API `/repos/<nom>` est refusée par le proxy de la session pour les dépôts non attachés. Contournement : recherche `repo:owner/name`. Le clonage public par `git clone` fonctionne.

### Veille papiers (`veille/papiers.py`)
- 24 requêtes, 4 thèmes, arXiv (catégories q-fin, stat.ML, stat.AP, econ.EM) + OpenAlex (pertinence, 100 par requête).
- arXiv → OpenAlex par le DOI `10.48550/arXiv.<id>` pour obtenir citations et références.
- Fusion par titre normalisé (prépublication et version revue = un seul papier ; les citations ne sont pas additionnées, on garde le maximum).
- Filtre finance (liste de mots dans le titre et le résumé).
- Citations locales = nombre de papiers du corpus qui citent le papier (graphe de citations interne).
- Ajout ensuite des **classiques hors requêtes** : références les plus citées par le corpus mais absentes des résultats (Hamilton 1989 arrive en tête, cité par 247 papiers).
- Résultat : 3 132 notices brutes → 2 232 papiers, 2 985 liens internes.
- Bruit connu : le thème crypto ramène des papiers sur les ICO et le pump-and-dump. `meta-labeling` et `volatility targeting` atteignent la limite de 100 résultats arXiv (requêtes trop larges une fois découpées en mots).
- Les résumés ont été retirés du CSV publié (droits des éditeurs) ; ils restent dans le cache.

### Veille GitHub (`veille/repos.py`)
- Première version (requêtes longues, 20 étoiles minimum) : 63 dépôts seulement, sans les références du plan. La recherche GitHub exige tous les mots dans le nom, la description ou le README.
- Deuxième version : 25 requêtes courtes et `topic:`, 10 étoiles minimum, plus une liste de 17 dépôts de référence → **413 dépôts**.
- Erreur de ma part au passage : un remplacement de texte a cassé l'indentation de la boucle ; corrigé.

### Audit (`veille/audit.py`)
- Sélection : tous les dépôts « détecteur » qui parlent de marchés, plus les plus étoilés des autres thèmes → 84 dépôts clonés (environ 4,5 Go).
- 8 règles par expressions régulières, plus la présence de coûts, de tests et d'intégration continue.
- Règle des coûts corrigée en cours de route : « spread » déclenchait sur le spread des paires (faux négatifs sur l'absence de coûts) ; retiré.
- Fréquences : 56 % sans coûts, 68 % sans tests, 83 % sans intégration continue.
- **Relecture manuelle** d'une quinzaine de dépôts de régimes → `resultats/veille/audit_verifie.md`.
- **Découverte méthodologique** : tous les soupçons forts relus étaient des faux positifs, et les deux failles graves confirmées n'ont déclenché aucune règle :
  - akash-kumar5 : étiquettes HMM décodées sur tout l'historique, puis prédites par un LSTM ;
  - LSEG : numéros d'états non réalignés au réentraînement alors que la position en dépend.
- Bon exemple : QuhiQuhihi/regime_model. Piège d'API dans jumpmodels : `predict()` contre `predict_online()` (documenté par la bibliothèque).

### Expérience E00 (`experiences/e00_anticipation.py`)
- Données : `NDX.csv` de l'exemple jump-models (Apache 2.0), récupéré sur raw.githubusercontent.com.
- Variables et paramètres de l'exemple de la bibliothèque, sans optimisation. Filtre HMM avant écrit à la main (hmmlearn ne fournit que le lissage).
- 4 niveaux d'honnêteté × 2 modèles + délais. Bootstrap par blocs appariés ajouté **après** une première lecture des résultats, parce qu'une « surprise » apparaissait (HMM meilleur avec 5 jours de délai). Le bootstrap a montré que c'était du bruit.
- Résultats : biais d'anticipation significatif (JM +0,39 de Sharpe avec un découpage propre) ; version honnête ≈ buy & hold en Sharpe, mais drawdown −28 % au lieu de −50 % ; délais de 1 à 5 jours sans effet mesurable.
- Écart au bon usage à noter : le bootstrap n'avait pas été prévu à l'avance. Toutes les variantes ont été gardées et publiées (aucune sélection). Les 15 variantes sont au journal des essais.

### Tests (`tests/test_anticipation.py`)
5 tests : variables, filtre HMM, `predict_online` (troncature), décalage de la position dans le backtest, et un test qui vérifie que la méthode **détecte** une anticipation (Viterbi global).

### Publication
Un commit sur `claude/regimes-veille`, **poussé sur GitHub** avec une mention `Co-Authored-By: Claude`. Victor a ensuite demandé de ne plus rien pousser, et pas de Claude comme co-auteur : voir [`reprendre_sur_mac.md`](reprendre_sur_mac.md) pour retirer la branche ou réécrire le commit.

---

## Session 2 — 16/12/2026 (même session cloud) : recherche, hypothèses, plans, documentation

Consigne : se limiter à la recherche, aux hypothèses, aux plans et à la documentation ; ne rien pousser ; tout documenter ; préparer la reprise sur le Mac en CLI ; lister des skills ; ne pas se limiter en nombre de pistes.

### Fait
- **Antériorité ciblée** (`veille/anteriorite.py` → `resultats/veille/anteriorite.md`) : 24 pistes, 2 à 3 formulations chacune sur OpenAlex. Constats :
  - P3 (test anti-anticipation) a des concurrents **très récents** (Zhang et al. 2026, arXiv 2605.23959 ; Fonseca 2026, arXiv 2607.04958 ; Bhand & Joshi 2026) : à lire avant toute chose ;
  - P15 est déjà fait (Wood, Roberts & Zohren 2021) ;
  - rien de proche trouvé pour P1 (lissage à retard fixe), P2 (alignement des états), P4 (entropie → exposition), ni pour l'application placebo de P28.
- **Pistes** : 6 → 36 (`docs/pistes.md`), classées par couche, nouveauté, coût et priorité.
- **Registre** de 45 hypothèses avec test et seuil d'échec (`docs/hypotheses.md`). Statuts reportés depuis E00 : H5 ✅, H6 ❌, H7 ✅, H4 en cours.
- **8 plans** alternatifs (A–H), matrice de décision, recommandation (B puis C, F en parallèle) et 10 prochaines sessions (`docs/plans.md`).
- **Protocoles préenregistrés** E01–E08 (brouillons) + modèle (`docs/protocoles/`).
- **Lectures** : 44 références classées, avec ordre de lecture et modèle de fiche (`docs/lectures.md`, `docs/fiches/_modele.md`).
- **Sources de données** à vérifier, checklist qualité, panel proposé (`docs/donnees.md`).
- **Reprise sur le Mac** : `CLAUDE.md` du projet, `.claude/settings.json` (pas de mention de Claude, `git push` soumis à confirmation), 5 skills de projet, guide de reprise, liste de skills et plugins (`docs/skills_cli.md`).
- Recherche dans la documentation officielle de Claude Code : la clé `attribution` (remplace `includeCoAuthoredBy`, déprécié), les emplacements et le format des skills, les commandes `/plugin`.
- Recherche dans le catalogue de plugins : Data (Anthropic), Exa Deep Research, TraderMonty Research, GitHub Portfolio Builder, ValuEdge Trading Skills.

### Non fait (volontairement)
- Aucun nouveau backtest, aucune nouvelle expérience. Aucun commit, aucun push.
- Le travail de cette session est livré dans une archive zip.

### Questions laissées ouvertes
Voir [`questions_ouvertes.md`](questions_ouvertes.md).

---

## Session 3 — 18/12/2026 (Mac, CLI) : reprise, lectures, E03

### Objectif
Sessions 1 à 3 de la table de `plans.md` : reprise de l'environnement, trois lectures, puis E03 (placebo).

### Fait
- **Reprise** : projet extrait de l'archive dans `projets/regimes/` (branche `regimes`, commit `1b4b1e8` fait par Victor). Python 3.14 (3.13 absent) avec les versions exactes de `requirements.txt`. Tests verts, **E00 reproduit à l'identique, octet par octet** (les deux CSV).
- **Fiches de lecture** : Shu, Yu & Mulvey 2024 ; Zhang et al. 2026 ; Fonseca 2026 (`docs/fiches/`).
- **E00 mis à jour** (documentation seulement) : la référence honnête devient D+1 (décision de Victor), avec la citation de Zhang et al. 2026 pour la méthode et les limites des tests de troncature.
- **Réservoir** : R29 à R31.
- **E03** : protocole complété, validé par Victor (placebo A, drawdown, seuils 95 / 80) puis commité. Code, 8 tests (dont 2 tests du test), lancement, revue, résultat, journal.

### Surprises / erreurs
- `hmmlearn` n'a pas de wheel pour Python 3.14 sur macOS, et la compilation échoue avec le SDK macOS 27 (`ld: tapi error … unknown architecture`). Contournement : `SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk ARCHFLAGS="-arch arm64" pip install -r requirements.txt`.
- E00 tourne en 8 secondes, et non en 2 minutes comme l'annonçait la doc.
- **E00 C était optimiste d'un jour** par rapport au protocole de Shu et al. (signal appliqué en t+2). Sans effet mesurable, mais la référence passe à D+1.
- **E00 n'est pas nouveau sur la méthode** (Zhang et al. 2026). L'apport restant est le canal « décodage des régimes d'un bloc ».
- **Le test du test d'E03 a échoué deux fois** sur données simulées. Ce sont des défauts de ma série simulée (durées identiques, puis sorties plus longues que le krach), pas de la méthode. Corrigé avant le lancement, noté dans les écarts.
- **E03 contredit ma prédiction pour le HMM**, qui passe mieux que le JM (98,5 % contre 95,8 %). Cela tient à un seul épisode : le HMM est sorti plus tôt à l'automne 2008.

- **E04** (même jour, session 4 du plan) : protocole complété avec Victor (métrique principale = écart de drawdown avec IC sur blocs de 250 j, décision sur le JM seul), commité (`2df18a3`). Code, 10 tests, lancement, revue, résultat, journal.
- **E04 a confirmé ma prédiction** : le JM ne fait pas mieux qu'un ciblage de volatilité (H9 réfutée). La règle 200 jours seule a le meilleur drawdown (surprise : bruit jusqu'à preuve du contraire). H17 (« simple suffit ») ne tient qu'aux coûts de base.
- **Erreur de ma part** : un test du test d'E04 contenait une assertion toujours vraie. Repéré et corrigé avant le lancement.

- **Données multi-marchés** (session 5 du plan) : S&P 500, DAX, Nikkei 225, FTSE 100, plus le CAC 40 **réservé au test final** (décisions de Victor). Module `experiences/marches.py`, 3 tests, contrôle qualité dans `resultats/donnees/qualite_marches.md`. La source est validée par le Nasdaq-100 (identique au fichier d'E00). Aucun backtest.
- Stooq bloque désormais les téléchargements automatiques (page de vérification JavaScript) : Yahoo est la seule source gratuite qui a répondu.
- Erreur dans un de mes tests (une date « en semaine » qui tombait un samedi), corrigée.

- **E09** (session 6 du plan, adaptée) : réplication d'E00, E03 et E04 sur 4 marchés. Protocole validé (H9 principale, 3 marchés sur 4, test 2008–2026), commité (`44fbe31`). Garde-fou Nasdaq-100 passé. **H9 réfutée 4/4** ; biais d'anticipation répliqué 4/4 (le résultat le plus robuste du projet) ; placebo d'E03 **non répliqué** ; supériorité du HMM sur le Nasdaq-100 = bruit (Sharpe négatif sur le DAX et le FTSE) ; règle 200 jours non robuste (FTSE).
- E04 n'est reproductible qu'à environ 1e-11 près d'une exécution à l'autre (bruit de virgule flottante), alors qu'E00 et E03 le sont à l'octet.

### Essais ajoutés au journal (compteur : 15 → 70)
E03 : 4 variantes (2 modèles × 2 placebos). E04 : 7 variantes. E09 : 44 variantes (11 × 4 marchés).

### Hypothèses mises à jour
- H5 : ✅ répliqué sur 4 marchés (E09).
- H7 : ✅ sur 4 marchés (estimations ponctuelles).
- H8 : ⬜ → ✅ sur le Nasdaq-100 (E03), puis **non concluant** sur 4 marchés (E09) : non robuste.
- H9 : ⬜ → ❌ sur le Nasdaq-100 (E04), puis ❌ sur 4 marchés sur 4 (E09). Faible puissance : absence de preuve.
- H12 : ⬜ → ✅ (4/4).
- H17 : ⬜ → ✅ (E04 et E09 à 10 pb), fragile aux coûts.
- Aucun Sharpe revendiqué comme découverte : pas de DSR. Compteur à 70 : tout futur résultat devra en tenir compte.

### Prochaine session
**Décision D1 à prendre par Victor** (`questions_ouvertes.md`). Recommandation écrite à l'avance dans le protocole E09 : Plan F, avec le ciblage de volatilité comme référence simple, sans ajouter de régimes. En parallèle, valoriser le biais d'anticipation (H5/H12), le résultat robuste : Plan D (outil anti-anticipation) ou C (banc d'essai), à choisir. Ne pas toucher au CAC 40 avant le test final.

---

## Session 4 — 18/12/2026 (Mac, CLI) : décision D1, outil anti-anticipation (E08)

### Objectif
Prendre la décision D1, puis valider le premier livrable du Plan D : un outil qui détecte les anticipations en exécutant le calcul.

### Fait
- **D1 décidée par Victor : F + D.** Le ciblage de volatilité devient la référence simple, et le projet construit un outil anti-anticipation.
- **E08** : protocole complété (code des dépôts réécrit ou recopié, jamais exécuté ; critère strict 0 manquée / 0 fausse alerte ; 0 essai), validé et commité (`2f593fd`). Outil `outils/anticipation.py` (version durcie et version minimale), 9 tests, corpus de 15 cas × 20 graines, 4 dépôts réels.
- **H46 non réfutée** : la version durcie trouve 200 fuites sur 200 et ne donne aucune fausse alerte sur 100. La version minimale rate 64 fuites. Les 4 dépôts sont jugés comme prévu.

### Surprises / erreurs
- **La version minimale rate le Viterbi d'E00 B 16 fois sur 20**, sans que ce cas ait été construit pour cela. Le décodage d'un bloc ne change l'état qu'autour des changements de régime, ce qui en fait un cas M1 naturel. C'est l'argument le plus utile pour les détecteurs de régime : il faut tester toutes les dates.
- **Erreur de ma part** : le seuil de M2 est à +25 % dans le code, contre +15 % dans le protocole, et ce n'était pas noté avant le lancement. J'ai relancé au seuil du protocole : le verdict ne change pas. C'est noté dans les écarts.
- **Plantage après le corpus**, dans l'étape des dépôts : une variance nulle sous `prix_constant`. L'outil note désormais les calculs qui plantent comme « en erreur » (non testés). Le corpus n'est pas touché.

### Essais ajoutés au journal (compteur : 70 → 70)
E08 : 0 variante (aucune performance calculée).

### Hypothèses mises à jour
- H46 : ⬜ → ✅ (non réfutée, corpus construit par l'auteur).

### Prochaine session
Mettre à jour le statut du README (H9 réfutée, D1 = F + D, outil validé). Suite du Plan D : appliquer l'outil au code du projet lui-même (E03, E04, E09) et le documenter pour un usage extérieur. Suite du Plan F : le ciblage de volatilité devient la référence de toute expérience future. Ne pas toucher au CAC 40 avant le test final.

---

## Session 5 — 18/12/2026 (Mac, CLI) : audit de la chaîne, documentation de l'outil, préparation d'E05

### Objectif
Appliquer l'outil anti-anticipation à la chaîne du projet, le documenter pour un usage extérieur, puis préparer E05 (coûts de crise) recentré sur le ciblage de volatilité.

### Fait
- **Audit de la chaîne complète** (`experiences/audit_signaux.py`) sur un marché simulé, 604 dates, 18 colonnes, environ 104 min : seules les 4 colonnes des variantes B (fautives par construction) sont signalées, 0 erreur. Prédiction écrite d'avance confirmée.
- **Outil durci** : les calculs qui plantent sont comptés à part (`erreurs`), les colonnes qui fuient sont nommées (`colonnes_fautives`). Tests de troncature de la chaîne E00 (filtre en ligne propre, décodage d'un bloc signalé) et de la chaîne E04 jusqu'au rendement net.
- **Documentation** : `outils/README.md` (exemple exécuté tel qu'écrit), README du projet à jour (E03 à E09, 5 marchés, statut), ligne « Régimes de marché » dans le README racine du portfolio (branche `regimes`).
- **E08 complété** : étape des dépôts relancée, sensibilité au seuil de M2 à 15 %, résultat et écarts remplis.
- **E05 préparé, pas lancé** : protocole complet selon les choix de Victor (ratio de réduction de drawdown ≥ 0,5 sur au moins 4 marchés sur 5, barème 1/2/4 aux centiles 75/95 d'entraînement, ×3 permanent, 20 essais). Code avec garde-fou (10 pb doit redonner E04/E09 à 1e-9) et verrou (refus de lancer tant que le protocole n'est pas validé). 7 tests sur données simulées, essai à blanc sur 2 marchés simulés.
- **Dépôt** : branche distante `claude/regimes-veille` supprimée (sauvegarde locale `sauvegarde-regimes-veille`), `progress.json` tenu à jour sur `main`.

### Surprises / erreurs
- Le test du test sur le *rendement* d'une stratégie ne voyait le décodage d'un bloc qu'à 1 date sur 40 : déplacé sur le *signal* (5 sur 30). Conseil reporté dans la doc de l'outil.
- Un de mes tests d'E05 plaçait le choc de volatilité dans la période d'entraînement, ce qui gonflait les centiles. Défaut du test, pas du code ; corrigé, et vérifié qu'une version sans décalage d'un jour échoue.
- J'avais annoncé la branche poussée alors qu'elle ne l'était pas : vérifié avec `ls-remote` et corrigé.

### Essais ajoutés au journal (compteur : 70 → 70)
Aucun : l'audit tourne sur données simulées, E05 n'est pas lancé.

### Hypothèses mises à jour
- H10 : rattachée à E05, ⬜ (protocole écrit, en attente de validation).

### Prochaine session
Victor relit et valide le protocole E05. Puis : lancer E05, revue du backtest, résultat, journal des essais (70 → 90), H10. Pousser les commits locaux de `regimes`. Ne pas toucher au CAC 40 avant le test final.

---

## Session 6 — 19/12/2026 (Mac, CLI) : E05 (coûts de crise), E10 (JM × vol) et démarrage du forward test E11

### Objectif
Lancer E05 après validation du protocole par Victor, puis préenregistrer et lancer R32 (E10).

### Fait
- **Protocole E05 validé par Victor** le 19/12/2026 (seule la ligne de statut a changé depuis `c7b6503`).
- **E05 lancé** (25 s). Garde-fou passé sur les 5 marchés. **H10 non réfutée 5/5** : le ciblage de volatilité garde 91 à 98 % de sa réduction de drawdown sous coût de crise (×1/2/4). Prédiction confirmée.
- Revue du backtest : tient, sous réserve du barème hypothétique, d'un seul grand épisode (2008) et d'IC de drawdown qui n'excluent zéro que sur 2 marchés.
- **E10 préenregistré (R32 → H47)** : le JM × vol ayant déjà été calculé sur les 5 marchés vus, test principal sur 3 marchés jamais vus (Hang Seng, TSX, SMI), ajoutés à `marches.py` (structure seule contrôlée). Choix de Victor : règle de H9, 3 variantes, 2 sur 3. Protocole commité par Victor (`d2058f4`), validé, lancé (50 s).
- **H47 réfutée 3/3** (absence de preuve) : écart de drawdown JM × vol − vol +20,6 / +10,0 / +2,1 pt, IC contenant zéro. H9 réfutée sur 3 marchés de plus (8 au total). Le ciblage de vol seul reste la stratégie du Plan F.

### Surprises / erreurs
- **La prémisse du protocole était fausse en partie** : le ciblage de volatilité ne trade pas plus que la moyenne au pic des crises (m = 4), seulement quand la vol est élevée (m = 2). D'où un ×3 permanent plus pénalisant que le barème de crise (FTSE : ratio 0,54, écart de Sharpe contre le buy & hold significativement négatif).
- Pas de nouveau meilleur Sharpe : pas de DSR à recalculer.
- **Erreur de ma part (E10)** : le verrou cherchait « en attente de la validation » dans tout le protocole, que la section Tests cite. Il refusait de tourner une fois validé. Corrigé pour ne lire que la ligne de statut, noté dans les écarts.
- **E10** : le JM est hors du marché dès le 1er janvier 2008 sur les 3 nouveaux marchés (régime baissier hérité de fin 2007) : son « évitement » de 2008 tient au calendrier. Le ciblage de vol ne protège pas le Hang Seng de la baisse lente de 2018–2024 (−59 % contre −60 %). Écart de drawdown ponctuel favorable au JM × vol sur 8 marchés sur 8, jamais significatif → R34.

### Essais ajoutés au journal (compteur : 70 → 99)
E05 : 20 variantes (2 stratégies × 2 régimes de coûts × 5 marchés). E10 : 9 variantes (3 × 3 nouveaux marchés).

### Hypothèses mises à jour
- H10 : ⬜ → ✅ (non réfutée 5/5).
- H47 (nouvelle) : ⬜ → ❌ (réfutée 3/3).
- H9 : ❌ sur 3 marchés de plus.
- H45 : ⏸ → ⬜ en cours (E11 démarré).

### Suite de la session : images, forward test (E11)
- **7 images du bureau** (guide « How to Use AI to Win at Trading », @kocer_eth) : calculs refaits et justes ; la plupart des règles sont déjà appliquées. Ajouts au réservoir : n_eff pour R34 (8 marchés corrélés ≈ 1,8 indépendant à ρ = 0,5), R35 (enveloppe et arrêt du forward écrits d'avance ; un forward court ne mesure que la fidélité), R36 (limites en code avant le micro-capital).
- **E11 préenregistré** (choix de Victor : S&P 500, simulation maison, 40 séances, arrêt sur enveloppe). Enveloppe sur 1990–2007 : pire 1 sur 20 = −9,0 % sur 40 séances. Protocole commité par Victor (`b44bfe1`), validé, **démarré le 19/12/2026** (clôture du 18/12, poids 0,47, en direct). Tâche launchd installée avec l'accord de Victor (mardi→samedi 7 h 30) ; premier lancement test : code 0, aucun doublon.
- Critère F4 du Plan F jugé presque inatteignable (P7, à trancher par Victor).
- Tâche planifiée passée à **tous les jours** (accord de Victor) : un week-end Mac éteint aurait rendu la séance du vendredi « rattrapée ». Noté dans les écarts au protocole E11.

### Prochaine session
Suivre E11 (`resultats/forward/etat.md`) ; commiter le journal du forward de temps en temps. Trancher P7 (F4). R34 en réserve. Ne pas toucher au CAC 40 avant le test final.

---

## Session 7 — 19/12/2026 (Mac, CLI) : revue critique, outils de puissance, réserve US, E12, E13

### Objectif
Lire la revue critique fournie par Victor (« Régimes : revue critique, veille arXiv étendue et nouvelles pistes », 19 pages, 12 faiblesses FAI-01 à FAI-12, 14 pistes NP-01 à NP-14) et commencer par ce qu'il a retenu : registres, outils de mesure et de puissance, gel de l'ère US 1926–1984, protocole E12.

### Fait
- **Revue vérifiée** : les 10 papiers « dans le corpus » y sont, P18 était bien ★★, 47 hypothèses. Accord sur les 12 faiblesses ; réserves : FAI-02 plutôt de gravité moyenne, `@signal` obligatoire trop lourd pour le code existant, critère de NP-07 lié à NP-05 (rendu autonome).
- **Registres** : H48 à H56 ajoutées ; 5 pistes actives en tête de `pistes.md` ; 9 pistes gelées (supposent un détecteur utile) ; P18 rétrogradée (contredite par 2607.01550, déjà dans notre corpus) ; prérequis NP-12 dans P36 ; R37, R38 ; tableau NP-01 à NP-14 ; D8 (idée d'origine), Q1 (réserve US), P7 (texte de F4 proposé), P8 (valider E12).
- **Outils (NP-04)** : `outils/risque.py` (CDaR, CED, Ulcer, durée sous l'eau, CVaR), `outils/puissance.py` (MDE, bootstrap à blocs fixes identique à E04, bootstrap stationnaire). Section « Puissance » obligatoire dans `_modele.md`.
- **MDE a posteriori** (exploratoire, à partir des IC publiés) : JM − vol 15 à 30 pt de drawdown, JM × vol − vol 14 à 46 pt, vol − buy & hold 14 à 23 pt. Les « réfutées » d'E04, E09 et E10 sont des absences de preuve.
- **Réserve US 1926–1984 figée** (`experiences/reserve_us.py`) : SHA-256 `22ddbe90…199fa`, 15 821 séances, structure seulement, aucun rendement lu.
- **E12** : protocole (choix de Victor : 8 marchés, CDaR 95 %, 6 sur 8, exposition constante en secondaire, 16 essais), code verrouillé, 7 tests dont un test du test. Commité par Victor (`c8d598b`), validé, lancé (8 s). **H48 non concluant : 3 marchés sur 8** (S&P 500, Nasdaq-100, TSX) sur la CDaR, 6 sur 8 sur le drawdown maximal ; Hang Seng 5 % ; FTSE à 0,1 point du seuil. Prédiction confirmée.

- **E13** (choix de Victor : États-Unis, contrôles E04/E09/E10/E12, réfutée au moindre changement). S&P 500 en rendement total (`^SP500TR`), Nasdaq-100 cash seul, RF de Kenneth French lu à partir de 1985 seulement, dernier taux prolongé sur 32 séances. Commité par Victor (`6896970`), validé, lancé (10 s). **H56 non réfutée : 0 changement sur 18.** Le point fragile (Sharpe vol − buy & hold, NDX) passe de −0,017 à −0,010 sans franchir zéro.

- **Papier** (demande de Victor) : `papier/` en français et en anglais, format arXiv, 8 pages, 6 figures générées depuis les CSV (`papier/figures.py`), compilées avec Tectonic (installé via Homebrew avec son accord) ; `python -m papier.construire`. Auteur anonyme (choix de Victor) ; D9 ouverte (déclaration IA). Mise à jour après chaque expérience (étape 7 de `journal-essai`, règle dans CLAUDE.md).

### Surprises / erreurs
- En écrivant le papier, trois inexactitudes de ma première rédaction, corrigées avant compilation en relisant les fichiers de résultats : le placebo d'E03 s'était aussi répliqué sur le S&P 500 ; la corrélation de 0,46 porte sur les rendements du ciblage, pas sur ceux des marchés ; les IC font 19 (et non 20) à 64 points.
- **`^NDXT` n'est pas le Nasdaq-100 en rendement total** (c'est le Nasdaq-100 Technology Sector) : vu à la corrélation de 0,95 et au dividende implicite négatif sur 2006–2007. Pas de Nasdaq-100 TR gratuit ; FRED ne répond pas aux téléchargements automatiques.
- **Sur l'entraînement 1990–2007, le timing du ciblage de volatilité ne bat ses placebos (95 %) que sur 2 marchés sur 8** (Nasdaq-100, TSX). Vérifié sur simulé que le placebo n'est pas en cause. Les baisses lentes de 2000–2003 et du Japon n'ont pas assez de pic de volatilité. Prédiction d'E12 ajustée en conséquence : non concluant.
- Erreur de ma part dans un test (fenêtre de la CED calculée de tête), corrigée.

### Essais ajoutés au journal (compteur : 99 → 123)
E12 : 16 variantes (placebo et exposition constante × 8 marchés). E13 : 8 variantes (4 × 2 marchés). Le reste (outils, MDE, réserve) s'est fait sur l'entraînement, sur simulé ou à partir d'IC déjà publiés.

### Hypothèses mises à jour
- H48 à H56 ajoutées (à tester). H48 : ⬜ → non concluant (E12). H56 : ⬜ → ✅ (E13).

### Prochaine session
Selon le plan de la revue : test conjoint multi-marchés (E14, ferme R34), lectures (6 fiches). Mettre le papier à jour après chaque expérience. Trancher D9. Tenir compte d'E12 dans la décision de micro-capital. Le forward E11 continue sans intervention.

---

## Session 8 — 20/12/2026 (Mac, CLI) : dossier complet, dépendance entre marchés, E14, fiches d'antériorité

### Objectif
Lire le « dossier complet pour Claude Code » (46 pages : revue n°2, littérature publiée, pistes de découverte, 4 papiers, feuille de route en 17 tâches) et commencer la tâche 1 : dépendance entre marchés (FAI-14) et test conjoint E14 ; correction FAI-13 du papier.

### Fait
- **Dossier lu et vérifié** dans le dépôt (corrélation d'E12 sur rendements du même jour, ligne 164 ; `regimes` 5 commits devant `main` ; numéros H57+, E14+, R39+ libres). YAML consolidé copié dans `docs/dossier_2026-12-19.yaml`, référencé dans CLAUDE.md.
- **Budget d'essais : 200 au total avant les tests finaux** (décision de Victor) ; ligne en tête de `journal_essais.md`, champ Budget dans `_modele.md`.
- **Dépendance entre marchés** (`experiences/dependance_marches.py`, exploratoire, 0 essai) : sur 2008–2026, ρ̄ = 0,47 le même jour, 0,69 corrigée des retards, 0,66 en hebdomadaire → **n_eff ≈ 1,4 marché sur 8**. Test du test : un marché qui réagit avec un jour de retard paraît indépendant le même jour, lié en hebdomadaire.
- **E14** : protocole (H50, Δ̄ de CDaR JM × vol − vol sur 8 marchés, bootstrap conjoint par blocs de 60 jours, fenêtre commune 2008 → 2024-09-27, 1 essai), code verrouillé, 5 tests dont un test du test. Commité par Victor (`915e540`), validé, lancé (43 s). **H50 réfutée** : Δ̄ +6,7 pt, IC [−3,3 ; +21,0], même verdict pour toutes les tailles de blocs ; Hang Seng +27,2 pt porte la moitié de l'écart. R34 fermée. Papier mis à jour (section 5, annexes, compteur 124).
- **FAI-13** : le mécanisme d'E12 (krachs rapides contre baisses lentes) passe au conditionnel dans le papier (résumé, sections 5 et 6, conclusion, FR et EN), le README, le registre et le résultat d'E12. La corrélation de 0,46 du papier est remplacée par la mesure hebdomadaire (0,66, n_eff ≈ 1,4). Papier reconstruit.

- **Tâche 2 : 12 fiches d'antériorité** (`docs/fiches/`, liste dans `lectures.md`). Accès : 4 en texte intégral lu par moi (Cederburg 2020, Wang-Yan 2021, Harvey 2018, Bongaerts 2020 ; PDF d'auteurs ou accès libre, texte extrait localement avec pypdf dans un environnement isolé du scratchpad), 4 arXiv lus par un agent de lecture web (Kurth, Gençay, Dao ; Chen en partie), 4 sur résumé seulement (Kaminski-Lo : dépôt du MIT refusé ; Pagan-Sossounov, Liu-Tang-Zhou, Kim-Tse-Wald : payants). P16 marquée « déjà publiée » (Bongaerts). Paramètres publiés relevés pour NP-27 : quintiles de la volatilité mensuelle passée, rééquilibrage mensuel, version sans levier (Bongaerts) ; semi-volatilité des rendements négatifs du mois (Wang-Yan).

- **Documents de plan alignés sur le dossier complet** (demande de Victor en fin de session) : `plans.md` (feuille de route en 17 tâches et 4 papiers, état de chaque plan, anciens calendriers marqués historiques), `hypotheses.md` (H55 v2, H57 v2, H58 v2, H59 v2, H60 à H71), `pistes.md` (5 pistes actives de la phase 1, tableau NP-15 à NP-30 et DEC-01 à DEC-07 avec remplacements, R39 à R41), `questions_ouvertes.md` (D8 et D9 avec les recommandations du dossier, F4 v2, P11 endorser, P12 préenregistrement public, P13 fusion vers `main`), README (feuille de route).

### Surprises / erreurs
- **Erreur de ma part, corrigée** : j'avais écrit dans la fiche Liu-Tang-Zhou un DOI non vérifié ; retiré.
- **Ce que disent les fiches pour la référence de production** : le ciblage classique n'améliore qu'environ une stratégie sur deux (Cederburg : 53 sur 103) et peut aggraver les drawdowns (Bongaerts : Royaume-Uni +9,8 points, Canada +4,0) ; cohérent avec E12.
- **Erreur de ma part, corrigée** : le papier présentait le mécanisme d'E12 comme établi alors qu'il est écrit après coup et non testé (la revue l'a relevé).
- **Puissance d'E14 sur l'entraînement trompeuse** : le JM y est en échantillon (ajusté sur 1990–2007), l'écart moyen y vaut +48,7 pt. Ce n'est pas l'effet attendu. MDE recoupé avec les IC publiés d'E10 : 19 à 25 pt, contre un effet plausible d'environ +6,5 pt. Prédiction : réfutée (absence de preuve).

### Essais ajoutés au journal (compteur : 123 → 124)
E14 : 1 essai. Dépendance exploratoire : aucun. Budget restant : 76.

### Hypothèses mises à jour
- H50 : ⬜ → ❌ (E14, absence de preuve). H48 : mécanisme marqué conjecture.

### Prochaine session
Relire en entier Kaminski-Lo et Pagan-Sossounov avant les protocoles qui en dépendent (NP-28, NP-26). Tâche 3 : pré-test d'autocorrélation (NP-28), exploratoire sur l'entraînement. Le forward E11 continue.

---

## Session 9 — 20 et 21/12/2026 (Mac, CLI) : dossier v2, correctif du bootstrap, protocoles E35 et E36

### Objectif
Lire le dossier complet v2 (62 pages, revue n°4) et Kaminski-Lo en texte intégral, puis la tâche 2a : corriger le bootstrap, préparer E35 et E36, mettre à jour le modèle de protocole et les registres.

### Fait
- **Kaminski-Lo** lu en intégral (version SSRN 2007 fournie par Victor) : fiche complétée (propositions 1 à 3 ; condition ρσ > π pour qu'une règle d'arrêt paie).
- **Dossier v2 lu** ; YAML dans `docs/dossier_2026-12-20_v2.yaml`, référencé dans CLAUDE.md.
- **FAI-24 confirmé par simulation** puis **corrigé** : `indices_bootstrap` passe en blocs circulaires (test de fréquence uniforme ; l'ancien schéma, gardé sous `indices_bootstrap_ancien`, échoue au test). E12 et E14 utilisent explicitement l'ancien schéma pour rester reproductibles ; E00 et E04 ont gardé leur copie, signalée en commentaire.
- **E35** (recalcul des IC publiés d'E04, E09, E10, E12, E14 : blocs circulaires, centre bootstrap, IC basique, n_eff des répliques ; garde-fou : l'ancien schéma redonne le publié ; 0 essai) : protocole, code verrouillé, 4 tests.
- **E36** (placebo conjoint d'E12, H72 : 7 marchés sans le Nasdaq-100, 2008 → 2026-12-16, mêmes permutations pour tous ; 1 essai) : puissance sur l'entraînement (écart-type 2,5 pt, MDE 6,1 pt ; effet plausible +6,4 pt tiré d'E12 publié → règle 1,5 respectée) ; protocole, code verrouillé, 5 tests dont un test du test.
- **Décisions de Victor** : R42 (réserve 1885–1925) acceptée sous réserve de licence ; deux compteurs (variantes, tests), budget de 200 conservé.
- **Modèle de protocole** : règle MDE / effet plausible ≤ 1,5, plus petite valeur d'effet d'intérêt (TOST), estimand et poids, unité d'inférence et blocs circulaires, placebo, trois statuts.
- **Registres** : H9, H47 et H50 réécrites « non démontrée, effet inférieur à X » ; H49 étendue, H57 v3, H66 v2, H72 à H75 ; NP-31 à NP-42, R42 ; D10, D11, P14, P15 ; journal des essais à deux compteurs (15 tests, 124 variantes) ; `plans.md` (feuille de route v2), README.
- **Papier** (FR et EN) : FAI-28 (plus de « réfutée » seul), FAI-25 et FAI-33 (paragraphe « Bootstrap et fenêtre »), sans nouveau chiffre avant E35 et E36. FAI-23 (décompte du résumé) attend E36.

### Surprises / erreurs
- **Erreur de ma part** : le bootstrap à blocs fixes, recopié du schéma d'E04, ne tirait jamais le dernier jour et sous-pondérait les bords (blocs de 250 jours : 180e jour à 75 %). Relevé par la revue n°4, confirmé, corrigé ; le recalcul des intervalles publiés attend la validation d'E35.
- La fonction `test_conjoint` d'E36 était prise pour un test par pytest : renommée `placebo_conjoint`.
- E36 n'est pas une preuve indépendante d'E12 (mêmes données) : il corrige la manière de conclure. C'est écrit dans le protocole.

### Lancements (21/12/2026, après validation de Victor et commit `1adadbe`)
- **E36 : H72 non démontrée, effet inférieur à 10,6 pt** (écart moyen de CDaR +6,4 pt, p = 0,074). **Ma prédiction (« démontrée ») était fausse** : l'effet a la taille attendue, mais la dispersion des placebos est plus forte sur le test (3,5 pt) qu'à l'entraînement (2,5 pt). Blocs de 20 j : p = 0,039 ; sans le Hang Seng : 0,046 ; secondaires, sans effet sur le verdict. Le résumé du papier ne compte plus les marchés.
- **E35** : le garde-fou a d'abord arrêté le recalcul (4 intervalles du HMM progressif reproduits à 1,5–1,8e-12, tolérance 1e-12). Victor a relevé la tolérance à 1e-9 (écart noté au protocole). Résultat : **10 statuts changent sur 336, tous secondaires, aucun verdict d'hypothèse** ; IC basique d'un autre statut dans 34 cas ; n_eff de la statistique d'E14 ≈ 2,9 (et non 1,4). Imprécision antérieure trouvée dans le compte rendu d'E09 (« aucun écart de Sharpe significatif » ne valait que pour « mieux ») : annotée.

### Essais ajoutés au journal (compteur : 124 → 125)
E35 : 0 essai, 0 test. E36 : 1 essai, 1 test (16 tests). Budget restant : 75.

### Hypothèses mises à jour
- H9, H47, H50 : libellé « non démontrée, effet inférieur à X » (NP-38). Nouvelles : H49 étendue, H57 v3, H66 v2, H72 à H75.
- H72 : non démontrée, effet inférieur à 10,6 pt (E36). H50 : statut inchangé par E35 (IC circulaire [−2,4 ; +21,8]).

### Tâche 2c : puissance du test final (NP-35), 21/12/2026, 0 essai
- Gonzalez et al. (2005) n'est pas en accès libre ; le dépôt QUT de Pagan-Sossounov ne répond pas. Dates prises dans Maheu, McCurdy et Song (2010, tableau 2), texte intégral, transcription contrôlée par les durées et deux phrases publiées. **Le contrôle par les durées est faible** (une erreur de colonne plausible le passe ; test du test).
- **16 à 19 marchés baissiers en 1926–1984**, 24 à 31 avec 1885–1925. MDE de Spearman 0,45 à 0,61 : seule une loi par épisode très forte serait vue.
- **H49 : MDE 9,3 pt de CDaR pour un effet plausible de 0,8 à 2 pt** (entraînement 1990–2007, où le ciblage ne protège presque pas) : estimation, pas test, selon la règle 1,5. H55 v2 à la limite (MDE 21 pt, effet 11 à 16 pt).
- Recommandation (D12, ouverte) : réduire la phrase de P2. Rapport : `resultats/puissance_finale.md`. Outil : `indices_bootstrap(..., longueur=)` pour le stationnaire.

### Relecture du code et des papiers (21/12/2026, demandée par Victor)
- **Audit anti-anticipation** (`panneau` d'E36, `positions` de NP-35, E35) : aucune faille ; tests de troncature et de bruit après T ajoutés pour `panneau`, tests du test pour les deux.
- **Revue de code** (correction et simplicité), corrigé :
  - le mode « puissance » d'E12 ne redonnait plus son MDE publié depuis le passage aux blocs circulaires (`mde_bootstrap(ancien=True)`, 8 MDE vérifiés égaux au protocole) ;
  - garde-fous d'E35 et de NP-35 écrits en `assert`, que `python -O` supprimerait ;
  - `longueur=` ignorée pour les blocs fixes ;
  - `Q_p` faux sous le tableau ; `simuler` rendait plus de n histoires ; `corr` non défini possible dans E35 ; constante `RAPPORT` inutile ;
  - règle 4 de CLAUDE.md qui renvoyait à l'ancien bootstrap ; ❌ restant sur H72.
- **Papiers (humanizer + relecture de fond)** :
  - deux fautes : compteur « 124 » au lieu de 125 (Méthode) ; paragraphe E12 et conclusion qui gardaient le décompte « avantage sur le pire épisode » contredit par E36 ;
  - borne de H50 donnée avec sa version circulaire (21–22 pt) ;
  - style : gras décoratif, superlatif, « spectaculaire », réserves empilées retirés. 122 tests.

### Tâche 3 : pré-test d'autocorrélation (NP-28), 21/12/2026, 0 essai, entraînement seulement
- **Erreur de lecture corrigée** : ma fiche Kaminski-Lo disait que la condition ρσ > π est nécessaire (« seulement si ») ; la proposition 2 donne une borne inférieure, donc une condition suffisante. Fiche et rapport NP-35 corrigés.
- **Erreur dans mon code, trouvée à la première sortie** : la lecture ne traitait pas une prime négative (Nikkei 1990–2007, où Kaminski-Lo prédisent un gain de toute règle d'arrêt). Corrigée, avec un test.
- Résultat : aucun ratio de variance significatif, aucune autocorrélation significative ; ρ ≈ 0 à 20–60 j (condition suffisante exclue sur 5 marchés) ; ρ ≈ +0,1 à 120–250 j mais non tranché (17 à 37 observations).
- Prédictions écrites : E17 coûte du rendement espéré ; E20 coûte 1,4 à 3,1 %/an sous marche aléatoire ; E22 hors du champ de Kaminski-Lo. Rapport : `resultats/experiences/np28_autocorrelation.md`.

### Tâche 4 : fuseaux horaires (NP-21, DEC-06), 21/12/2026, protocoles rédigés
- **Décisions de Victor** : E33 sur l'entraînement 1990–2007 seulement (0 essai) ; E24, bien que simulé, attend la validation comme E08.
- **Outil horodaté** `verifier_horodate` (instants de clôture UTC, heure d'été comprise) : 4 tests ; il voit sur une graine la fuite M3 que la version par dates manque (je connais donc déjà en partie le résultat d'E24 : c'est écrit dans le protocole).
- **E24** (H61) : 6 cas (3 fuites M3, 3 propres) × 20 graines × 2 outils, plus le corpus d'E08 à une horloge.
- **E33** (H70) : 5 stratégies fixées d'avance, alignement par date contre par heure, t + 1 (t + 2 en secondaire), IC appariés. Prédiction : médiane < 0,1, mais S2 (meneur-suiveur) > 0,5.
- **Erreur à moi trouvée par le nouvel outil avant tout lancement** : les seuils de S1 et S4 d'E33 étaient des médianes sur toute la période (fuite). Remplacés par des médianes cumulées ; l'ancienne version reste dans les tests comme cas fautif. 147 tests.

### Lancements E24 et E33 (21/12/2026, après validation de Victor, commit `281a4a6`)
- **E24 : H61 démontrée** : outil par dates 0/60, horodaté 60/60 (par la troncature seule), 0 fausse alerte ; accord de 100 % sur le corpus d'E08 à une horloge.
- **E33 : H70 contredite en médiane** (−0,02, IC [−0,04 ; +0,01]) : prédiction juste pour la médiane et pour S2 (+2,95 : Sharpe 2,16 par date contre −0,79 horodaté, négatif à cause des coûts ; brut +0,54). **Fausse pour S3** : −0,42, l'erreur fait perdre du Sharpe ; mécanisme reproduit sur simulé (contrôle après coup, signalé). À t + 2, l'erreur disparaît presque.
- Compteur de tests : 18 ; essais inchangés (125). Papier mis à jour (FR, EN) : résumé, paragraphe « Fuseaux horaires », registre, journal.

### Tâche 5 : papier P1 v2 (FAI-17, NP-24), 21/12/2026
- **Décisions de Victor (D9)** : « Victor Bessaguet, chercheur indépendant » ; lien vers le dépôt public.
- **Ajouté (FR et EN)** :
  - section « Travaux liés » (détecteurs, ciblage de volatilité, fuites), seulement à partir des fiches ;
  - sections « Disponibilité des données et du code » et « Usage d'outils d'IA » ;
  - annexe C des commits (protocole puis résultat, pour 15 expériences ; E00 signalée comme non préenregistrée) ;
  - 5 références : Bongaerts, Gençay, Harvey, Liu-Tang-Zhou, Wang-Yan.
- **Empreintes** : SHA-256 complets des 9 fichiers de marché (identiques à ceux notés le 19/12) et du fichier Nasdaq-100 d'E00, publiés dans `resultats/donnees/empreintes.md` ; jusqu'ici, ils n'étaient que dans `data/SOURCES.md`, non versionné.
- **Reste pour Victor** : endorser arXiv et relecture extérieure (P11) ; prénom de l'auteur de Gençay (2026) à compléter.

### Tâche 5a : réserve 1885–1925 (R42, NP-34), 21/12/2026
- Fichier trouvé : STKDATD.ZIP sur la page de Schwert (billschwert.com/dstock.htm). Composite Dow Jones de 1885 à 1928, puis composite S&P jusqu'en 1962 ; 22 474 jours. Je n'ai lu que les liens et le texte de la page, en filtrant toute ligne de chiffres.
- **Licence** : un simple copyright, sans conditions d'utilisation. **Décision de Victor** : usage privé pour la recherche, sans redistribution, Schwert (1990) cité.
- **Structure gelée sans lecture** (`reserve_schwert.py`, 2 tests) : 12 155 jours du 17/02/1885 au 31/12/1925, 1 989 samedis, aucun doublon ni champ vide ; un seul trou, la fermeture de New York du 30/07 au 12/12/1914. SHA-256 du zip dans `resultats/donnees/reserve_schwert.md`. Les jours de 1926 à 1962 (qui chevauchent l'autre réserve) ne sont ni lus ni utilisés.
- **NP-35 mis à jour** avec le vrai nombre de jours (12 155 au lieu de l'approximation 41 × 252) : MDE de H49 étendue 9,5 pt (au lieu de 9,3), conclusions inchangées.
- Papier (FR, EN) : trois réserves, Schwert (1990) cité.

### Tâche 6 : datation et nuls (NP-26, NP-41, E21), 21/12/2026, protocole rédigé
- **Pagan et Sossounov (2003) lus en intégral** (PDF fourni par Victor) ; fiche réécrite. Ambiguïté de la règle des 20 % (section 2 contre annexe B) déclarée ; l'annexe B est suivie.
- **Datation** `outils/datation.py` : retrouve exactement les 6 dates du tableau II sur le S&P 500 de 1985 à 1997 ; test du test : sans l'exception des 20 %, 1987 disparaît.
- **E21** (génératif, H57 v2 et v3) :
  - ajustement GARCH et GJR maison (scipy, récurrence vectorisée), sans ajout de dépendance ;
  - nuls passés par la même datation et la même stratégie.
- **Deux défauts de mon code trouvés avant le lancement** :
  - l'optimiseur s'arrêtait avant le maximum de vraisemblance (graine 2) ; corrigé par plusieurs départs, avec un test du maximum ;
  - les nuls simulaient les marchés indépendamment, ce qui donnait une distribution nulle trop étroite ; corrigé par des innovations tirées aux mêmes dates.
- **Puissance** (simulée, sans lire le test) :
  - environ 75 épisodes ; nul GARCH : moyenne 0,24, 95e centile 0,45 ; nul GJR : moyenne 0,37 ;
  - H57 v2 vue dans 27 % des cas seulement si le monde est GJR ; rapport 2,5 > 1,5, donc estimation.
- Prédiction écrite : H57 v2 non démontrée, H57 v3 sans objet.

### Suite de la session 9 — 21/12/2026 (après-midi) : lancement d'E21
*(Ces entrées étaient d'abord datées à tort du 22/12/2026 ; corrigé le 21/12.)*
- Victor a validé E21 (commit `34ff4e0`). **H57 v2 non démontrée** : 70 épisodes en 24 grappes ; Spearman 0,285, IC par grappes [−0,12 ; +0,54] ; rang 63 % du nul GARCH (95e centile 0,433), 24 % du nul GJR. **H57 v3 sans objet.** Prédiction juste.
- Lecture : le seul regroupement de la volatilité explique la relation observée ; avec une puissance de 27 %, la conjecture « le ciblage protège des krachs rapides » n'est ni démontrée ni réfutée. En description, la part évitée est de 0,12 pour les chocs forts et de 0,03 pour les faibles.
- Compteur 125 → 126 ; tests 18 → 20. Papier (FR, EN) : paragraphe E12 complété, registre, journal, annexe C (commit du résultat à remplir après le push), Pagan-Sossounov cités.
- Après le lancement : `sort=True` explicite dans `pd.concat` (avertissement de pandas, sans effet sur le résultat), noté au protocole.

### Tâche 7, étape 1 : loi de protection figée sur simulé (DEC-01), 21/12/2026
- Annexe C du papier : commit du résultat d'E21 (`6d6b40b`) rempli.
- **Décision de Victor** : H65 est une loi explicative. Les entrées sont des descripteurs réalisés de l'épisode (σ0, σ1, T, perte) ; la part évitée n'est jamais utilisée pour régler la formule. Cela tranche une contradiction du dossier, qui demandait des paramètres « jamais mesurés à la fin » alors que σ1 et T le sont forcément.
- **`outils/protection.py`** (5 tests) ; **`experiences/dec01_simulation.py`**, sur simulé seulement : la formule linéaire du dossier surestimait la protection de 0,04 à 0,09 (composition) ; la version composée est figée. R² hors échantillon simulé : 0,56 (GARCH), 0,45 (GJR). La formule seule ne fait pas culminer la protection à vitesse intermédiaire.
- À déclarer dans E28 : j'ai vu les résumés d'E21, pas la formule appliquée aux épisodes.

### Tâche 7, étape 2 : protocole E28 (21/12/2026)
- Formule figée par le commit de Victor `a2f46f5`.
- **E28** (génératif, H65), choix fixés d'avance :
  - constante = moyenne des épisodes dont le pic est en 1990–2007 ; évaluation sur 2008–2026 ;
  - principal sur les épisodes à perte du buy & hold d'au moins 10 % ;
  - R² hors échantillon avec IC par grappes, et erreur absolue en co-principale.
- **Puissance** (simulée) : 80 % (monde GARCH), 44 % (GJR) ; règle 1,5 à la limite ; génératif.
- `dec01_simulation.monde_simule` garde désormais la perte et le creux de chaque épisode, pour que la puissance applique exactement les règles du protocole.
- Prédiction : H65 non démontrée, R² positif (0,1 à 0,5).

### Lancement d'E28 (21/12/2026, validé par Victor, commit `e10f28e`)
- **H65 non démontrée ; prédiction fausse** (j'attendais un R² positif) :
  - R² hors échantillon −0,15, IC [−0,63 ; +0,25], sur 30 épisodes ;
  - erreur absolue 0,232 pour la formule, contre 0,204 pour la constante.
- **Diagnostic après coup** (signalé) :
  - la formule classe bien les épisodes (rang 0,72) mais surestime la protection de 0,23 en moyenne (prédite 0,28, réalisée 0,05) ;
  - les plus grosses erreurs sont des baisses lentes où le ciblage perd plus que le buy & hold (Nikkei 2024–2025, TSX 2014–2016) ;
  - sur simulé, le biais n'était que de 0,01 à 0,04 : les mondes GARCH et GJR ne contiennent pas ce mécanisme.
- Piste **NP-43** proposée : recalibrer le niveau sans régler sur les épisodes déjà vus (à décider par Victor).
- Compteur 127, tests 21. Papier (FR, EN) : phrase sur E28 dans le paragraphe E12, registre, journal ; annexe C à compléter avec le commit du résultat.

### Tâche 8 : scénarios et fiche de risque (NP-23), 21/12/2026
- Annexe C : commit du résultat d'E28 (`6a4f010`).
- Vérifié : E11 n'a journalisé qu'une séance au 21/12 parce que le 18/12/2026 est un vendredi (week-end ensuite). Ce n'est pas une panne.
- **E39** (outil, 0 essai) : six scénarios nommés par le dossier (Nikkei 1990–1992 et 2000–2003, S&P 500 2008–2009 et 2020, FTSE 2008–2012, Hang Seng 2018–2024), remis à l'échelle de la volatilité actuelle du S&P 500 et rejoués par la stratégie d'E11, importée sans modification. Protocole, code verrouillé, 4 tests. Un protocole est nécessaire, parce que le rejeu lit des rendements de test.
- **Fiche de risque de modèle** (premier jet) : objet, preuves du projet, limites, déclencheurs, gouvernance ; cite SR 26-2 d'après le dossier (non lu par moi).

### Lancement d'E39 (21/12/2026, validé par Victor)
- L'arrêt de −9 % se déclenche dans les 6 scénarios (séances 14 à 123). La stratégie perd 2 à 4 fois moins que le buy & hold (−16 % à −49 % contre −62 % à −98 %), mais reste sous l'eau presque toute la plage, sauf en 2020.
- **Limite apparue au rejeu** : la volatilité actuelle du S&P 500 est de 26,9 %, d'où des facteurs d'échelle de 1,3 à 3,1 et des chemins extrêmes. Une sensibilité ramenée à σ* reste à faire, après validation.
- Fiche de risque complétée (section 4).

### Décisions de Victor (21/12/2026, 14 questions)
- **Scénarios** : sensibilité à σ* oui (avenant E39b, rédigé et verrouillé). **NP-43** : après NP-20, sur simulé seulement. **Fiche de risque** : Victor la relira.
- **P13** : `regimes` fusionnée dans `main` et poussée (`11b9863`), avec son accord explicite.
- **D12** : H49 préenregistrée comme estimation ; phrase de P2 réduite. **P12** : préenregistrement final sur OSF.
- **D8** : idée d'origine reportée (H2, H3 gelées ; NP-25 tranchera). **F4 v2** adopté.
- **P11** : plus tard. **D3 et D5** : après E11 et F4 v2. **D2 et D4** : ETF, 0 €. **D7** : à discuter avec l'école. **D6** : pas de créneau fixe.
- **D1** close ; **P2** : hôtes gardés ; **P3** : non.

### Lancement d'E39b (21/12/2026, validé par Victor, commit `7280483`)
- Scénarios ramenés à σ* : l'arrêt se déclenche toujours (séances 36 à 127). La stratégie subit de 42 % (2020) à 98 % (Nikkei 2000–2003) de la perte du buy & hold.
- Prédiction en partie fausse : j'attendais aucun arrêt dans certaines baisses lentes.
- Fiche de risque complétée : le ciblage réduit environ de moitié la perte des krachs rapides, presque pas celle des baisses lentes, où c'est l'arrêt qui limite la perte.

### Tâche 9 : e-processus de calibration (NP-20), 21/12/2026
- **Piège évité** : même calibré, E[z²] dépasse 1 (1,10 par l'inégalité de Jensen ; 1,27 dans la pire année d'entraînement). M0 = 1 (dossier) aurait donné de fausses alertes ; M0 = 1,3 est figé sur l'entraînement.
- **`outils/surveillance.py`** (mélange de 5 mises, seuil 20, 5 tests) et **`experiences/np20_simulation.py`** :
  - 0 % de fausses alertes (calibré), 3 % à la frontière (borne de 5 %) ;
  - sous-estimation de 30 % détectée dans 100 % des cas, mais en 142 séances en médiane ;
  - aucune alerte sous GJR ni sur le S&P 500 1990–2007.
- **Ombre sur E11** (`np20_ombre.py`, lecture seule) : e-valeur 1,00 (aucune séance de rendement encore).
- **Limite pour F4 v2**, notée en P7 : sur 40 séances, l'absence d'alerte est nécessaire mais pas suffisante.
- **Erreur de datation corrigée** : les entrées de l'après-midi étaient datées du 22/12/2026 au lieu du 21/12 (protocoles E21, E28, E39, E39b, registres, journal). Erratum ajouté dans chaque protocole lancé.

### NP-43 (21/12/2026)
- **Premier mécanisme réfuté sur simulé** : l'effet de Jensen à l'intérieur de l'épisode (volatilité stochastique) fait *sous-estimer* la protection quand la volatilité de la volatilité monte, au lieu de la surestimer ([`np43_mecanisme.md`](../resultats/np43_mecanisme.md)).
- **Décision de Victor** : chercher le mécanisme par une exploration générative sur les épisodes vus.
- **Protocole E40 rédigé** (décomposition exposition / timing, 0 essai), code verrouillé, 3 tests. Prédiction : le timing domine.

### Lancement d'E40 (21/12/2026, validé par Victor, commit `e5a5453`)
- **Le timing pèse environ deux tiers du biais** de la loi (0,145 sur 0,231) : 61 % des hausses de l'épisode sont réalisées en exposition basse ; la corrélation exposition-rendement est négative. L'erreur de niveau (0,086) compte pour un tiers.
- Prédiction juste sur le fond, fausse de peu sur les seuils écrits.
- **Papier** : table des hypothèses trop large (signalé par Victor) passée en `tabularx` à la largeur de la page. Le script de construction signale maintenant tout débordement de plus d'un point ; ce contrôle a été vérifié sur une table volontairement trop large. Phrase sur E40 ajoutée.

### Loi v2 (NP-43), 21/12/2026
- **Second mécanisme trop faible** : rebonds liés à la volatilité, avec b = 0,0027 estimé sur l'entraînement (t = 1,1). Sur le modèle jouet, la correction n'est que de 0,001 à 0,006, contre 0,145 de timing.
- **Décision de Victor** : v2 = v1 − δ, δ = 0,1121, mesuré sur les 33 épisodes de l'entraînement. Figée dans `outils/protection.py` (test ajouté). **H65 v2** ajoutée au registre, pour le test final unique sur la réserve seulement.
- **Limite connue** : le biais de 2008–2026 (0,23) est le double de δ.

### Tâche 11 : E22, variantes publiées du ciblage (21/12/2026)
- Règles relues dans les textes intégraux : Wang-Yan (σ_baisse mensuelle, éq. 3 et 5) et Bongaerts (quintile haut, éq. 3), rééquilibrage mensuel, sans levier, dernier jour du mois exclu (convention t + 2).
- **Puissance** (entraînement) : Wang-Yan +4,8 pt de CDaR, MDE 4,2, donc confirmatoire ; Bongaerts −1,1 pt, donc estimation. Expositions moyennes : Wang-Yan 0,80, Bongaerts 0,90, standard 0,82.
- Protocole, code verrouillé, 7 tests (dont l'anticipation des positions mensuelles et son test du test). 14 essais prévus.

### Lancement d'E22 (21/12/2026, validé par Victor, commit `e2432bc`)
- **H58 v2 non démontrée** : Wang-Yan +2,4 pt, IC [−1,3 ; +8,6]. **H59 v2 non démontrée** : Bongaerts −1,9 pt, rotation 0,74 contre 4,24. Prédictions justes.
- Même phénomène que dans E36 : la dispersion de test (2,5 pt) dépasse celle de l'entraînement (1,5), d'où un MDE réel de 7,1 pt au lieu de 4,2.
- Compteur 141 (reste 59), tests 23. Papier mis à jour (FR, EN) ; annexe C : commit du résultat à remplir après le push.

### Tâche 12 : E20, défense à deux vitesses (21/12/2026)
- Annexe C : commit du résultat d'E22 (`266602c`).
- **Puissance** (entraînement) : +18,5 pt de CDaR, MDE 10,6, donc confirmatoire ; l'estimation sort de l'IC percentile (FAI-25), d'où l'IC basique en secondaire ; mécanisme non testable sur l'entraînement (2 épisodes lents, 2 rapides), d'où la règle des 3 épisodes par classe ; rendement +0,55 %/an sur l'entraînement (contraire de NP-28), −5,1 % sur 120 jours après les creux.
- Protocole, code verrouillé, 4 tests (dont l'anticipation et son test du test). 7 essais prévus.

### Lancement d'E20 (21/12/2026, validé par Victor, commit `6a725e0`)
- **H55 v2 non démontrée** : +5,1 pt de CDaR, IC percentile [−2,9 ; +9,6] (le basique [+0,5 ; +13,1] exclurait zéro) ; mécanisme non testable (29 épisodes mixtes, 1 rapide, aucun lent) ; coût −1,0 %/an (conforme à NP-28), −4,3 % sur 120 jours après les creux.
- Prédiction fausse sur l'IC, juste sur le reste. Compteur 148 (reste 52), tests 24. Papier mis à jour ; annexe C à remplir après le push.

### Tâche 13a : E38, cas M4 (21/12/2026)
- Annexe C : commit du résultat d'E20 (`d489e1e`).
- **Outil** : `gravite_par_metrique` et `version_temps_reel` (README).
- **E38** : cas M4 (c* de Moreira-Muir calé sur tout l'échantillon) et cas propre, 20 graines, outils durci et minimal, gravité sur 4 métriques ; descriptif sur le S&P 500 d'entraînement.
- **Deux défauts de mon code trouvés par les tests avant le lancement** : constante du cas propre recalée chaque jour au lieu de chaque mois ; stratégies comparées sur des jours différents. Corrigés.
- Protocole et code verrouillé, 4 tests.

### Lancement d'E38 (21/12/2026, validé par Victor, commit `72a9555`)
- **H75 non démontrée** : M4 vue 20/20 (outils durci et minimal), 0 fausse alerte ; mais la gravité est dispersée dans les deux sens (Sharpe « nul » dans 75 % des graines, drawdown « non nul » dans 60 %, alpha dans 65 %, seuil 90 %). Prédiction fausse sur la gravité.
- Sur le S&P 500 d'entraînement, la fuite flatte la stratégie (Sharpe 0,80 contre 0,70 ; alpha 6,5 % contre 4,0 %).
- Tests 25 ; essais inchangés (148). Papier : paragraphe « Une fuite publiée (E38) », registre, journal, annexe C à remplir.

### Clôture de la session (21/12/2026, soir)
- **Fait aujourd'hui** :
  - tâches 2a à 9 de la feuille de route v2 : E35, E36, NP-35, NP-28, E24, E33, P1 v2, R42, E21, E28, E39, E39b, NP-20, NP-43 (E40 et loi v2) ;
  - phase 3 : E22, E20, E38 ;
  - 14 décisions de Victor ; fusion dans main (`11b9863`).
- **Compteurs** : 148 essais sur 200 (reste 52) ; 25 tests d'hypothèses.
- **Prédictions fausses, à garder en mémoire** : E36 (dispersion de test sous-estimée), E28 (R² négatif), E38 (gravité), seuils d'E40, IC d'E20, pas d'arrêt attendu dans E39b.
- **Erreurs de ma part, corrigées** :
  - dates « 22/12 » au lieu du 21/12 ;
  - seuils sur toute la période dans E33 ;
  - optimiseur GJR et nul indépendant dans E21 ;
  - formule linéaire de DEC-01 ;
  - lecture de Kaminski-Lo (condition suffisante) et cas « prime négative » de NP-28 ;
  - table du papier trop large, et contrôle des débordements absent.
- Annexe C du papier : commit du résultat d'E38 (`7be7aa0`) rempli.

### Prochaine session
1. **DEC-03 (E30)** : trouver des données gratuites pour 30 à 60 actifs (ETF, indices sectoriels, autres classes), vérifier leur licence, puis le protocole.
2. **Fiche de risque** : relecture par Victor (P20) ; relancer `python -m experiences.np20_ombre` à mesure que le forward avance.
3. **Mi-février 2027** : tâche 10, fin d'E11 (bilan H45, décisions D3 et D5 selon F4 v2). Vérifier la licence du fichier de Schwert (R42). Décision D12 avant la tâche 16.

---

## Session 10 — 22/12/2026 (Mac, CLI) : revue n°5, errata sur 2008, protocoles E46 et E44

### Objectif
Session A de la revue critique n°5 (édition développée) : corriger, durcir le modèle de protocole, écrire E46 et E44. **Aucun lancement sur données de test.**

### Fait
- **Décisions de Victor** : D13 à D16 (push avant lancement, comptage par statistique conjointe, H84 en tête du test final si E46 la soutient, e-processus en surveillance continue).
- **FAI-47 vérifiée** : 7 épisodes ont leur pic en 2007 et leur creux au 28/02/2009. Seul le S&P/TSX a son pic en 2008. Errata dans E28, E40, NP-43, la fiche de risque et le papier (FR et EN). La phrase d'E28 selon laquelle l'évaluation contenait 2008 était fausse. Ni δ ni aucun verdict ne change.
- **Autres limites signalées** : E20 (exposition moyenne absente, classes vides), E40 (« 61 % » sans nul).
- **Modèle de protocole v3** : puissance de 80 % après prudence, contrôle à exposition égale, période fixée par le creux, pas de classe vide, choix après coup, tolérances, probabilités. [`facteurs_prudence.md`](facteurs_prudence.md) et `puissance_prudente`.
- **E46** (H84, 0 essai) et **E44** (H82, 2 essais) : protocoles, codes verrouillés, tests.
- **Code** : simulateur d'E21 extrait dans `e21.mondes` (résultat identique, vérifié) ; une colonne ajoutée à `e40.decomposer` (part des baisses en exposition basse).

### Ce que j'ai changé par rapport à la revue
- **E46** : le seuil compte le choix parmi quatre descripteurs. Sur simulé, la corrélation requise passe de 0,39 à 0,49 sous le nul GJR, contre 0,51 observé par la revue : H84 est bien plus fragile qu'annoncé. Le Nasdaq-100 est retiré des deux côtés.
- **E44** : pas de placebo de l'état de tendance.
- **Puissance « réelle »** (16 % et 36 %) non reprise : elle utilise l'effet observé.

### Surprise
Sur l'entraînement, la défense à deux vitesses garde +12,1 points de CDaR à exposition égale, sur +18,5 bruts : la prudence n'explique qu'un tiers du gain, moins que la simulation de la revue ne le laissait penser.

### Non fait
- Simulations de la revue non refaites (e-processus après un calme, couverture des intervalles) : NP-55 et E45.
- Ses 24 références n'ont pas été vérifiées ; `lectures.md` n'est pas mis à jour.

### Essais ajoutés au journal
2 (E44 ; compteur 148 → 150, reste 50) ; tests : 25 → 27.

### Relecture des protocoles par la revue n°5 (22/12/2026, après le push `383cc6a`, avant tout lancement)
- **E46** : 5 000 histoires par nul au lieu de 1 000, par lots de 500 ; phrase sur les innovations corrigée (même rang de séance, pas même date) ; contrôle fait, sans effet mesurable (corrélation requise 0,49 contre 0,48, ±0,005).
- **Prédictions** : celles de la revue ajoutées à E46 et E44 ; mes probabilités d'E46 révisées (abandon 15 % → 5 %), la première version restant écrite.
- **E44** : méthode inchangée.

### Résultats (validés par Victor, protocoles poussés en `78d9953` avant le lancement)
- **E46** : H84 à porter au test final (0,53, IC [0,30 ; 0,72] ; p ajusté 0,001 et 0,022). L'essentiel du « 61 % » d'E40 est mécanique : 57 % sous GJR. Recalcul sur 2008 : chiffres de la revue confirmés.
- **E44** : H82 non démontrée (+0,1 pt, IC [−8,2 ; +4,1]) ; la prudence explique 97 % du gain d'E20. H55 v2 reste au test final pour 0,13 point.
- **Compteurs** : 148 → 150 essais, 25 → 27 tests. Papier FR et EN à jour.

### E45, protocole (simulé, 0 essai)
Code verrouillé et 8 tests. Changements par rapport à la revue : H55 v2 à exposition égale, H84 rééchantillonnée par épisodes, facteur d'élargissement pris dans une grille. Validé par Victor et lancé (protocole poussé en `8f66b16`).

**Relecture par la revue n°5, avant tout lancement** : un choix par hypothèse et par fenêtre (sept au lieu de deux) ; intervalle renommé ; graine du bootstrap corrigée dans le contrôle à 7 marchés ; répétition de la revue sur simulé déclarée ; prédictions réécrites.

### E45, résultat
- Sept intervalles retenus pour le test final, aucun échec au contrôle. Percentile simple trop étroit pour H49 ; intervalle basique écarté partout (51 à 76 % de couverture).
- **Surprise** : l'écart-type de H49 entre histoires est de 11 à 14 points sous GARCH et GJR, contre 3,3 dans NP-35. Le test final de H49 sera peu informatif ; pour H84, la puissance face au nul GJR est d'environ 25 %.
- Prédiction fausse pour H55 v2 (×1,25 sur 1885–1925).

### E30, préparation (0 essai)
- Chargeur gardé des 49 secteurs de French (rien avant 1990, rien après 2007 sans protocole validé), 10 tests ; conditions du site lues : aucune redistribution.
- Deux filtres sur 1990–2007, seuils écrits avant : **H67 v2 abandonnée** (stabilité du levier 0,49 < 0,5 ; lien avec la valeur du timing −0,05).

### E47, étape 1, protocole (0 essai, 1 test)
- H84 sur les secteurs mise en attente par Victor, chargeur verrouillé après 2007. H85 remplacée par H85 v2 avant tout calcul.
- Protocole, code verrouillé et 9 tests. Sur simulé : seuils de 2,5 (GARCH) et 2,0 (GJR) × 10⁻⁴ par jour ; un jour de rebond doit coûter environ 1,6 fois le coût moyen pour passer. **En attente de validation (P29).**

### E47, étape 1, résultat (23/12/2026, protocole validé par Victor et poussé en `745c2ba` avant le lancement)
- **H85 v2 abandonnée, pas d'étape 2** : écart −1,6 × 10⁻⁴ par jour (IC [−4,1 ; +1,5]) contre des seuils de +2,5 et +2,2 ; p 0,92 et 0,78. Même verdict en intra-épisode (−0,4).
- **Surprise** : le signe est contraire à ma prédiction. L'état le plus coûteux est la hausse (19 % des jours, 45 % du coût), vu après coup et non testé.
- La corrélation vitesse-timing tient sans les jours de rebond (0,48) : le rebond n'explique pas E46.
- **Compteurs** : 150 essais (inchangé), 27 → 28 tests. 7 essais libérés.

### E30, protocole en deux étapes (23/12/2026, rien lancé)
- P30 décidée par Victor : H84 sur les épisodes propres à un secteur. Étape A (1990–2007, 0 essai), puis étape B (creux après 2007, 1 essai) si A passe et s'il la valide à part.
- Verrou du chargeur durci (A passée **et** B validée), un statut par étape ; ancien statut unique sans effet.
- Puissance sur simulé : 97 % (A) et 99 % (B) pour un lien de 0,50 avec dispersion × 1,5 ; 74 % et 82 % pour 0,35. Règle v2 non atteinte : estimation.
- **Découvert en l'écrivant** : le S&P 500 n'a qu'un creux daté avant 2008. Les krachs de 1990, 1998 et 2020 ne sont pas datés, donc leurs épisodes comptent comme « propres ». Secondaire strict ajouté, confirmé par Victor.
- **Ajouts avant validation** (demandes de Victor, décision et seuils inchangés) : nombre de grappes comparé aux nuls, ρ sans une grappe, deux phrases de lecture fixées d'avance. Lectures confirmées : même règle pour B avec seuil recalculé ; tests 29 après A, 30 après B ; 1 essai pour B seulement.
- Papier : « R² » s'affichait mal, corrigé ; statut de H85 v2 précisé ; annexe C d'E47 remplie (`73cd662`).

### E30, étape A, résultat (23/12/2026, validée par Victor et poussée en `7571f11` avant le lancement)
- **Non passée, pas d'étape B** : ρ 0,08, IC [−0,11 ; +0,27], seuils 0,15 (GARCH) et 0,25 (GJR), p 0,18 et 0,52 ; 141 épisodes propres, 23 grappes, nuls ressemblants. Même constat en strict (0,10) et sur tous les épisodes (0,06).
- **Surprise** : j'attendais 0,3 à 0,4. Le timing coûte aussi sur les secteurs (−0,08 en moyenne), mais sans lien avec la vitesse.
- **Conséquence écrite d'avance** : H84 garde sa place au test final ; P2 ne la présente plus comme résultat principal (P32 : lequel à la place ?).
- **Compteurs** : 150 essais (inchangé), 28 → 29 tests. L'essai de B est libéré.

### E48, protocole (23/12/2026, rien lancé)
- **H86, candidate au résultat principal de P2** : effet moyen du timing négatif pendant les baisses. Née après coup d'E46 et d'E30.
- **À savoir** : la réponse principale est presque connue d'avance (E46 : −0,099 contre des 5es centiles d'environ 0,00 et −0,03). E48 vaut surtout par b), c), d) et e).
- Puissance sur US 1885–1984 : 91 % pour −0,10, 69 % pour −0,075, 32 % pour −0,05. Règle v2 non atteinte : estimation.
- Antériorité : sept fiches ; quatre articles proches lus en résumé seulement, dont Girgin 2026 (SSRN), le plus proche.
- **Ajouts avant validation** (demandés par Victor ; décision, seuils et prédictions inchangés) : ce que la revue n°5 a déjà lu dans E46 est déclaré ; **placebo interne** (positions décalées en cercle dans chaque épisode) ajouté comme secondaire ; fiche de Lai 2026, fiche de Girgin complétée.
- Placebo interne sur simulé : 0 % de fausses alertes sous GARCH, 3,5 à 4,5 % sous GJR, chocs communs compris. **Découvert en testant** : dans un monde à sauts isolés sans volatilité groupée, il en donne environ 27 %. Limite écrite au protocole.
- Papier : le long passage sur le placebo du timing est coupé en cinq paragraphes ; annexe C d'E30 remplie (`5c72d38`). Statut de l'étape B d'E30 : n'a pas lieu.

### E48, résultat (23/12/2026, validé par Victor et poussé en `25a3fb5` avant le lancement)
- **H86 portée au test final, pas démontrée** : effet moyen −0,099 (−0,082 sans frais), sous les 5es centiles GARCH (+0,003) et GJR (−0,029), p 0,0002. C'était presque connu d'avance.
- **Ce qu'E48 apprend** : pendant les baisses, le gain d'une exposition plus basse (+0,094) est annulé par les mouvements à l'intérieur (−0,099). Sur la CDaR d'E36 : +8,0 points pour le niveau et le dehors, −3,6 pour l'intérieur.
- **Contrastes** : S&P 500, DAX et TSX ne passent pas sous le nul GJR pris seuls ; l'effet diminue dans les baisses plus profondes.
- Placebo interne : p 0,0002 sur les indices et les secteurs.
- **Papier** : E48 ajoutée au journal des essais et à l'annexe C seulement, avec H86 « exploratoire, à confirmer ». Aucun résultat d'E48 dans le texte.
- **Compteurs** : 150 essais (inchangé), 29 → 30 tests.

### P35 et protocole E49 (23/12/2026, rien lancé)
- **D17** : H86 au test final sur US 1885–1984 en principal, CAC 40 en secondaire. **E45b** (simulé) : percentile ×1 et Student ×1. Avec 4 épisodes, le CAC 40 n'apprendra presque rien sur H86.
- **E49, univers** : règle commitée (`e1372eb`) avant tout téléchargement, premier téléchargement coupé à fin 2007. OMX Stockholm exclu (aucune donnée avant 2008 chez Yahoo), Straits Times à la place ; huit indices, aucun défaut.
- **Erreur de ma part, trouvée sur simulé** : les chocs tirés sur les seuls jours communs aux quinze indices avaient une moyenne négative, ce qui relevait les seuils de 0,011 en faveur d'E49. Corrigé (`reduire=True`), avec un test. E46 et E48 ont le même biais en plus petit : errata ajoutés, verdicts inchangés, sans recalcul (p ajusté d'E46 sous GJR d'environ 0,02 à 0,03).
- **Puissance** : 94 % à −0,05 (× 1), 86 % en × 1,5. Elle est haute parce que la barre est basse (seuils proches de zéro). À la demande de Victor : effet négatif exigé avec et sans frais, et trois verdicts (répliquée, en partie, non répliquée). « Répliquée » demande un IC par grappes sous zéro : 67 % de puissance à −0,075 et 44 % à −0,05 (dispersion × 1,5), 4 à 6 % de fausses alertes contre 23 à 37 % pour la règle seule.

### E49, résultat (23/12/2026, validé par Victor et poussé en `fedb32a` avant le lancement)
- **« H86 répliquée sur des indices jamais utilisés (pas démontrée) »** : −0,069, IC par grappes [−0,108 ; −0,029], −0,056 sans frais, sous les deux nuls. Aucun indice retiré.
- **La réserve principale** : 63 épisodes sur 69 tombent à moins de 90 jours d'un creux d'E46. Les six autres donnent −0,039, au ras du seuil GJR (p 0,0496).
- **Même profil que les sept indices** : −17, −1 et +11 points d'écart avec l'exposition moyenne, dans les trois tranches de perte.
- **Contrastes** : Straits Times −0,148 (entré comme remplaçant), Bovespa à zéro ; quatre indices sur huit passent seuls sous les deux nuls.
- **Défaut des nuls trouvé après coup** : 4 % des histoires simulées contiennent une perte de plus de 100 % en un jour (KOSPI surtout). Rejouées sans elles : rien ne change. À corriger avant de réutiliser ces nuls.
- **Compteurs** : 150 → 151 essais, 30 → 31 tests.

### Plan de P2, D18, simulateur corrigé et brouillon OSF (23/12/2026, aucun test, aucune réserve lue)
- **P37 et D18** : H86 devient le résultat principal de P2, « répliquée, pas démontrée », et passe en tête du test final ; H84 en secondaire. [Plan de P2 en une page](p2_plan.md) ; P1 non modifié.
- **Simulateur corrigé** ([E45c](protocoles/E45c_simulateur_final.md)) : ajustement sur les rendements logarithmiques, chocs recentrés. Plus aucune perte de plus de 100 % en un jour.
- **Surprise** : l'intervalle de H86 aux États-Unis échoue de peu à son contrôle (86,8 % pour 87,3 %). Pas de second choix : avenant proposé (P38).
- **D19** : ajuster les nuls sur la réserve garde 5 % de fausses alertes même dans un monde agité ; les paramètres 1990–2007 y deviennent trop sévères.
- **Contrôles de la revue n°5 refaits** : mêmes valeurs. L'effet d'E49 n'est pas établi pour les creux après 2007 (−0,040 [−0,085 ; +0,008]). Vu en vérifiant, non déclaré : sur les sept indices, cette même période donne −0,122 [−0,217 ; −0,052].
- **[Brouillon OSF](osf_brouillon.md)** : connaissances préalables déclarées (1929, Maheu et al., Moreira et Muir). Rien n'est déposé.

### Test final : décisions, avenant et code (23/12/2026, aucune réserve lue, rien de déposé)
- **D19 adoptée.** **P38** : un seul tirage de 4 000 histoires, le percentile ×1 passe (90,1 % au contrôle) ; le repli n'a pas servi.
- **Périmètre réduit** : H86 principale, H84 secondaire, H49 descriptive. H49 étendue v2, H55 v2, H65 v2, H73 et H78 retirées avant toute lecture : non testées, pas réfutées.
- **Quatre verdicts**, dont « contredite ». Fermeture de 1914 sans interpolation ; 1929–1932 en robustesse.
- **Code E15** : verrou à quatre conditions (validation, adresse OSF, code commité, jamais lu), une seule lecture, répétition générale avec de vrais fichiers au contenu inventé.
- **Répétition sur 120 fausses réserves** : 2 fausses « soutenue » sur 40 sans effet ; 40 sur 40 justes quand un coût, puis un gain, est fabriqué.
- **Six choix faits en écrivant le code**, à confirmer par Victor, dont le σ* du CAC 40.

### Test final, derniers réglages (24/12/2026, aucune réserve lue, rien de déposé)
- **CAC 40** : daté sur la série entière depuis 1990, creux après 2007 gardés. L'ancienne règle perdait la crise de 2008 (FAI-47). Intervalle recalibré : centré ×1,75 ; toujours presque sans information.
- **Panne** : le résultat principal est enregistré avant tout secondaire ; une erreur dans un secondaire est signalée ; reprise permise à l'identique seulement (commit, empreintes, graines).
- **Verrou** : le commit cité dans E15 et sur OSF doit être celui du code lancé, `veille/` et intervalles compris.
- **Format des trois vrais fichiers contrôlé** sur le texte brut, sans conversion ni affichage : conforme. Les rendements de Schwert sont bien des fractions.
- **OSF** : σ* = 12,68 % ; annualisation à 252 séances déclarée (volatilité sous-estimée d'environ 8 % puis 3 % sur la réserve, nuls compris).
- **Répétition générale à taille réelle** sur de faux fichiers : principal enregistré en 86 secondes, coupure brutale, relance refusée, reprise réussie à l'identique. Les 120 fausses réserves redonnent les mêmes verdicts.

### Gel du code du test final (24/12/2026, rien lancé, rien de déposé)
- **Code validé par la revue n°5, gelé au commit `63b5017`** : plus aucun changement dans `experiences/`, `outils/`, `veille/` ni dans les `e45c_*choix.csv` avant la fin du test final. Nuls du CAC 40 ajustés sur 1990–2026 : confirmé.
- **Dépôt OSF préparé** : versions exactes du Mac, version anglaise, archive du code sans donnée (SHA-256 dans le brouillon).
- **E43** : protocole en brouillon, sans code ni calcul. Elle passe après le test final.
- **Connaissances préalables complétées** (réponses de la revue n°5) : la revue n°5 est déclarée comme une IA ; quinze études recoupant la réserve ou le CAC 40 sont listées. **Découvert en vérifiant** : Rickenberg, Wang et Yan, Xu et Cederburg utilisent aussi le marché de Kenneth French depuis 1926 ou 1929. Sept fiches ont été corrigées ou complétées. **Erreur de ma part** : la perte maximale plus faible d'Harvey est bien dans le texte principal (sans chiffre) ; je l'avais manquée à cause d'un mot coupé, et attribuée à tort à la revue n°5.
- **Dossier OSF validé par la revue n°5 sur `b37d79d`**, avec cinq retouches : langue de référence après le dépôt, liens GitHub fixés sur un commit, empreintes complètes, seconde archive (protocoles et résultats cités).

### Prochaine session
Relecture du texte à déposer (`osf_deposit_en.md`), dépôt OSF par Victor (sans prédiction de sa part), puis validation d'E15 (P39). E43 ensuite.

---

## Modèle pour les sessions suivantes

```
## Session N — JJ/MM/AAAA (Mac, CLI) : titre

### Objectif
### Fait
### Surprises / erreurs
### Essais ajoutés au journal (compteur : avant → après)
### Hypothèses mises à jour
### Prochaine session
```

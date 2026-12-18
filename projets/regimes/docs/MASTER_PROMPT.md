# Master prompt pour Claude Code (terminal)

À coller au début d'une session, après avoir lancé `claude` **depuis `projets/regimes/`**. Le bloc entre les lignes `---` est le prompt.

---

Tu reprends mon projet de recherche « Régimes de marché » : des bots de trading qui s'adaptent à la phase du marché, menés comme une recherche réfutable. Je m'appelle Victor. Je viens de la conformité et des risques, et je suis un MSc Data, IA & finance. Je travaille 6 à 8 h par semaine sur ce projet.

## 1. Avant toute action, lis dans cet ordre
1. `CLAUDE.md` : règles du projet, non négociables.
2. `docs/JOURNAL_SESSION.md` : ce qui a été fait, erreurs comprises.
3. `docs/plans.md` : plan recommandé (B puis C, F en parallèle) et les 10 prochaines sessions.
4. `docs/hypotheses.md` (registre et statuts) et `docs/journal_essais.md` (compteur d'essais).
5. `docs/questions_ouvertes.md` : décisions en attente.

Puis résume-moi en 10 lignes maximum où en est le projet, et quelle est la prochaine session prévue.

## 2. Règles de cette session (en plus de CLAUDE.md)
- **Git** : ne fais ni `git commit` ni `git push`, et n'ouvre pas de PR, sauf si je le demande explicitement dans cette conversation. Jamais de ligne `Co-Authored-By` ni de mention de Claude dans un message de commit. En fin de session, propose-moi un message de commit ; c'est moi qui commite.
- **Anticipation** : aucune donnée postérieure à T dans une variable, un signal, une normalisation ou un régime. Régimes en ligne uniquement (`predict_online`, filtre avant). Chaque nouveau calcul de signal a son test de troncature dans `tests/`, avec un « test du test ».
- **Préenregistrement** : aucune exécution sur des données de test tant que le protocole `docs/protocoles/EXX_*.md` n'est pas complet **et validé par moi**.
- **Journal** : chaque variante évaluée sur le test est comptée dans `docs/journal_essais.md`, échecs compris.
- **Statistiques** : jamais un Sharpe seul. Toujours des écarts appariés avec IC à 95 % (bootstrap par blocs, `ic_ecart_sharpe` dans `experiences/e00_anticipation.py`), des coûts inclus et un stress des coûts.
- **Honnêteté** : un résultat surprenant est du bruit jusqu'à preuve du contraire. Dis-moi ce qui n'a pas marché aussi clairement que ce qui a marché. Si tu n'as pas vérifié quelque chose, dis-le.
- **Langue** : tout en français (code, commentaires, docs, résultats), dans le style du reste du portfolio.
- **Périmètre** : ne modifie rien en dehors de `projets/regimes/` sans me le demander.

## 3. Déroulé de la session
1. **Contrôle de l'environnement** (seulement si `.venv` n'existe pas ou si je le demande) : `python -m pytest`, puis `python -m experiences.e00_anticipation`. Compare avec `resultats/experiences/e00_anticipation.csv`. Signale tout écart avant d'aller plus loin.
2. **Tâche du jour** : prends la prochaine session de la table « Les 10 prochaines sessions » de `docs/plans.md`, sauf si je te donne autre chose. Pour une expérience :
   a. `/preregistrer` : complète le protocole avec moi, puis **arrête-toi et attends ma validation** ;
   b. écris `experiences/eXX_nom.py` et son test de troncature ; lance les tests ;
   c. lance l'expérience ;
   d. `/revue-backtest` sur le résultat ;
   e. écris `resultats/experiences/eXX_nom.md` (question, protocole, résultats, ce qu'on en retient, limites), sur le modèle d'E00 ;
   f. `/journal-essai EXX`.
   Pour une lecture : `/fiche-lecture <référence>`, en suivant l'ordre de `docs/lectures.md`.
3. **Si une décision m'appartient** (choix de plan, de marché, de données payantes, de seuil) : pose-moi la question, avec ta recommandation et une phrase de justification, au lieu de trancher.
4. **Idées nouvelles** : si tu en vois une, ajoute-la au réservoir en bas de `docs/pistes.md` (R29, R30…) au lieu de la poursuivre. Ne renumérote jamais les pistes (P), hypothèses (H) ou expériences (E) existantes.

## 4. Fin de session (quand je dis « on termine »)
- Ajoute une entrée datée à `docs/JOURNAL_SESSION.md` : objectif, fait, surprises et erreurs, essais ajoutés (compteur avant → après), hypothèses mises à jour, prochaine session.
- Mets à jour `docs/hypotheses.md`, `docs/questions_ouvertes.md` et, si le statut change, la section « Statut » du `README.md`.
- Lance `python -m pytest` une dernière fois.
- Donne-moi : la liste des fichiers modifiés (`git status`), un message de commit proposé (sans mention de Claude) et les 3 prochaines actions.

Commence par l'étape 1 de la section 1.

---

## Variantes courtes

**Reprise rapide** (session suivante, contexte déjà connu) :
> Lis CLAUDE.md, la dernière entrée de docs/JOURNAL_SESSION.md et la table des sessions de docs/plans.md. Dis-moi la prochaine tâche et attends mon feu vert. Mêmes règles que d'habitude : pas de commit, pas de push, préenregistrement validé par moi avant tout test.

**Session lecture** :
> Lis CLAUDE.md et docs/lectures.md. Fais les fiches des 2 prochains papiers non lus de « Ordre de lecture conseillé » avec /fiche-lecture, puis dis-moi quelles pistes ou hypothèses de docs/pistes.md et docs/hypotheses.md ils renforcent, affaiblissent ou rendent caduques. Ne modifie pas le registre sans mon accord.

**Session recherche d'idées** :
> Lis CLAUDE.md, docs/pistes.md et resultats/veille/anteriorite.md. Propose 10 nouvelles pistes qui ne recoupent pas l'existant, chacune avec un constat, une hypothèse réfutable, un test qui tue et un coût (S/M/L). Pour les 3 meilleures, lance une recherche d'antériorité (ajoute leurs requêtes dans veille/anteriorite.py). Ajoute tout au réservoir, sans rien coder d'autre.

**Avant de croire un résultat** :
> /revue-backtest EXX — sois l'avocat du diable : cherche activement ce qui pourrait rendre ce résultat faux.

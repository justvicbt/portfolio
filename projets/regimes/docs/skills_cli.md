# Skills et plugins utiles pour Claude Code (CLI sur le Mac)

Recherche faite le 16/12/2026 : documentation officielle de Claude Code (pages settings, skills, plugins) et catalogue de plugins (« Anthropic Directory »). Les noms de plugins et de marketplaces évoluent : **vérifie dans le CLI avec `/plugin` (onglet Discover) avant d'installer**. Les lignes marquées « à vérifier » n'ont pas été confirmées.

## Rappels d'installation (d'après la documentation officielle)

```text
/plugin                                   # parcourir les marketplaces (onglet Discover)
/plugin marketplace add <owner/repo>      # ajouter une marketplace GitHub
/plugin install <plugin>@<marketplace>    # installer
/plugin marketplace list | update | remove
```
En ligne de commande : `claude plugin install <plugin>@<marketplace> --scope project` (portée par défaut : utilisateur ; aussi `local`), puis `claude plugin list`.
La marketplace officielle `claude-plugins-official` (dépôt `anthropics/claude-plugins-official`) est ajoutée automatiquement au premier lancement interactif.

**Skills** : un dossier `<nom>/SKILL.md` (frontmatter YAML : `description` au minimum, plus `name`, `argument-hint`, `allowed-tools`, etc.).
- `~/.claude/skills/` : skills personnelles, pour tous tes projets sur le Mac.
- `.claude/skills/` d'un projet : skills partagées avec le dépôt.
- L'ancien format `.claude/commands/*.md` marche toujours.

## 1. Déjà prêtes dans ce projet (`projets/regimes/.claude/skills/`)

Disponibles quand tu lances `claude` depuis `projets/regimes/`. Tape `/` pour les voir.

| Skill | Ce qu'elle fait |
|---|---|
| `/fiche-lecture` | Fiche d'une demi-page au format du projet (filtré ou lissé ? coûts ? nombre d'essais ?) |
| `/preregistrer` | Protocole d'expérience à remplir avant tout lancement sur le test |
| `/audit-anticipation` | Relecture des pièges connus + test de troncature obligatoire |
| `/journal-essai` | Consigne une expérience : journal, compteur, registre, DSR |
| `/revue-backtest` | Liste de contrôle en 9 points avant de croire un résultat |

**Conseil** : copie `fiche-lecture` et `revue-backtest` dans `~/.claude/skills/` pour t'en servir aussi dans Paddock ou ailleurs.

## 2. Commandes intégrées à Claude Code à connaître

Présentes dans cet environnement (tape `/` dans le CLI pour confirmer la liste sur ta version).

| Commande | Usage dans ce projet |
|---|---|
| `/init` | Générer ou mettre à jour un `CLAUDE.md` (déjà fait ici ; utile pour Paddock ou Figgie si besoin) |
| `/code-review` | Relecture des bugs de ton diff avant un commit (niveaux low → max) |
| `/simplify` | Nettoyage du code modifié (qualité, pas bugs) |
| `/security-review` | Avant de publier quoi que ce soit qui touche aux clés d'API ou au futur code d'exécution |
| `/fewer-permission-prompts` | Proposer une liste d'autorisations à partir de tes usages réels |
| `/config`, `/model`, `/help` | Réglages, modèle, aide |
| `/loop` | Relancer une tâche à intervalle (utile plus tard pour surveiller un paper trading) |

## 3. Plugins du catalogue qui peuvent servir

| Plugin (éditeur, niveau) | Composants utiles | Intérêt pour le projet | Prudence |
|---|---|---|---|
| **Data** (Anthropic) — source `anthropics/knowledge-work-plugins`, dossier `data` | `statistical-analysis`, `explore-data`, `validate-data`, `data-visualization`, `create-viz` | Contrôle qualité des données (checklist de `donnees.md`), graphiques des résultats | Contient aussi des connecteurs (BigQuery, Snowflake…) dont tu n'as pas besoin : ne les active pas |
| **Exa Deep Research** (Exa, partenaire) | `search`, `exa-agent` + serveur MCP Exa | Recherche web profonde pour l'antériorité des pistes (complète OpenAlex) | Demande une clé API Exa (payante au-delà d'un quota) |
| **TraderMonty Research** (communautaire) | `quant-method-selector`, `market-news-analyst`, `us-stock-analysis` | `quant-method-selector` : choisir le test statistique adapté à une question de trading | Communautaire : lis les SKILL.md avant d'installer |
| **GitHub Portfolio Builder** (communautaire) | `github-portfolio-builder` | Relire ton portfolio GitHub comme une pièce de candidature, avec 5 améliorations classées | Communautaire ; ne lui donne pas d'accès en écriture |
| **Trading Skills by ValuEdge** (communautaire) | `trading-backtest-audit`, `trading-market-regime-analysis`, `trading-strategy-backtesting`, `trading-position-sizing` | À comparer avec tes propres skills (audit, régimes) pour repérer des contrôles oubliés | Passe par des serveurs MCP distants de l'éditeur : tes données et requêtes sortent de ta machine. Plutôt orienté actions US et trading discrétionnaire |
| **github** (officiel, via `claude-plugins-official`) | Serveur MCP GitHub (issues, PR, recherche) | Recherche de dépôts plus riche que l'API publique pour la veille | Donne des droits d'écriture : garde `git push` en « ask » et ne l'utilise pas pour publier sans le vouloir |
| **equity-research** (Anthropic FSI) | Analyse de résultats d'entreprises, notes | Peu utile ici (actions individuelles, fondamental) | — |

## 4. Skills générales d'Anthropic

Elles sont disponibles dans cette session cloud. Pour le CLI, la marketplace `anthropics/skills` sur GitHub est **à vérifier** (je n'ai pas pu la confirmer dans la documentation).

| Skill | Usage |
|---|---|
| `pdf` | Lire et extraire des papiers en PDF (fiches de lecture), produire le rapport final en PDF |
| `xlsx` | Exporter le registre des hypothèses ou les résultats pour un tableur |
| `docx` | Mémoire ou rapport au format Word si l'école l'exige |
| `skill-creator` | Créer, tester et améliorer tes propres skills (par exemple, améliorer `/fiche-lecture` après 5 utilisations) |
| `deep-research` | Recherche documentaire multi-sources avec synthèse (antériorité, état de l'art) |
| `dataviz` | Graphiques cohérents (courbes de capital, matrice stratégie × régime) |

## 5. Skills à créer toi-même plus tard (idées)

| Skill | Rôle |
|---|---|
| `/nouvelle-experience` | Crée le squelette `experiences/eXX_nom.py` + test de troncature + protocole, à partir d'un numéro de piste |
| `/dsr` | Calcule le Deflated Sharpe Ratio à partir du journal des essais |
| `/fiche-modele` | Génère la fiche de risque de modèle (piste P30) au format SR 11-7 |
| `/veille-hebdo` | Relance les collectes arXiv/OpenAlex et liste les **nouveaux** papiers depuis la dernière fois |
| `/bilan-session` | Fin de session : met à jour `JOURNAL_SESSION.md`, le registre et la liste des prochaines actions |

## 6. Réglages recommandés

Déjà dans `projets/regimes/.claude/settings.json` (lu quand `claude` est lancé depuis ce dossier) :
- `"attribution": {"commit": "", "pr": "", "sessionUrl": false}` : **aucune mention de Claude** dans les commits et les PR. L'ancienne clé `includeCoAuthoredBy` est dépréciée.
- `git push`, `git commit` et `pip install` en « ask » : Claude doit te demander à chaque fois.
- Lecture de `.env` interdite.

Pour l'appliquer à **tous** tes projets (Paddock, Figgie…), mets le bloc `attribution` dans `~/.claude/settings.json` :
```json
{
  "attribution": { "commit": "", "pr": "", "sessionUrl": false }
}
```

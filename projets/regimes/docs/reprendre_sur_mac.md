# Reprendre le projet sur le Mac (Claude Code en CLI)

## 0. État au 16/12/2026

- **Sur GitHub** : une branche `claude/regimes-veille` a été poussée pendant la première session. Elle contient **un** commit (veille, audit, E00, tests), dont le message se termine par une mention `Co-Authored-By: Claude`. Elle n'est **pas** fusionnée dans `main`. Elle ne contient **pas** la documentation de la deuxième session (pistes, hypothèses, plans, protocoles, skills…).
- **Archive** `regimes-2026-12-16.zip` (envoyée dans la conversation) : le dossier `projets/regimes/` complet à jour, sans `data/` (caches, clones, données régénérables), plus `PATCH_README_RACINE.md`, la ligne à ajouter au README du portfolio.

## 1. Récupérer le travail sans Claude comme co-auteur

**Option recommandée : repartir de l'archive, faire ton propre commit, et supprimer la branche distante.**

```bash
cd ~/chemin/vers/portfolio            # ton clone local du dépôt justvicbt/portfolio
git switch main && git pull
git switch -c regimes                  # ta branche, ton nom
unzip ~/Downloads/regimes-2026-12-16.zip -d projets/
# Ajoute à la main au README racine la ligne de PATCH_README_RACINE.md
# (tableau des projets + arborescence), puis supprime ce fichier.
git add projets/regimes README.md
git commit -m "Régimes de marché : veille, audit, E00, pistes, hypothèses et plans"
# Quand tu le décides :
git push -u origin regimes
# Et pour retirer la branche poussée par Claude :
git push origin --delete claude/regimes-veille
```

**Option alternative : réécrire le commit existant sans la mention.**
```bash
git fetch origin claude/regimes-veille
git switch -c regimes origin/claude/regimes-veille
git commit --amend                    # supprime les deux dernières lignes du message
# Puis copie par-dessus le contenu de l'archive (doc de la session 2), et commit.
```
Dans les deux cas, ne pousse que quand tu le veux. Le `.claude/settings.json` du projet empêche aussi Claude d'ajouter la mention à l'avenir (clé `attribution`).

## 2. Environnement Python

Les tests et E00 ont tourné avec **Python 3.13** sous Linux (versions exactes dans `requirements.txt`). Tes autres projets utilisent Python 3.14 : `hmmlearn` et `jumpmodels` ont des parties compilées, et leurs wheels pour 3.14 sur macOS arm64 sont **à vérifier**. En cas d'échec d'installation, utilise 3.13.

```bash
cd projets/regimes
brew install python@3.13              # si besoin
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest                      # attendu : 5 passed
python -m experiences.e00_anticipation
```
**Contrôle** : E00 doit redonner exactement les chiffres de `resultats/experiences/e00_anticipation.csv` (JM C : Sharpe 0,780 ; JM B : 1,171). Sinon, note l'écart (versions de bibliothèques, plateforme) dans le journal avant d'aller plus loin.

Pour régénérer la veille (facultatif : les résultats sont déjà dans `resultats/`) :
```bash
python -m veille.papiers       # arXiv + OpenAlex (export.arxiv.org, api.openalex.org)
python -m veille.repos         # API de recherche GitHub sans jeton (10 requêtes/min)
python -m veille.audit 90      # clone ~85 dépôts : plusieurs Go dans data/repos
python -m veille.anteriorite   # antériorité par piste
```
Les réponses d'API sont mises en cache dans `data/cache/`. Les résultats peuvent différer légèrement d'un jour à l'autre (citations, nouveaux dépôts).

## 3. Claude Code sur le Mac

- Installation et mise à jour : suivre la page officielle `https://code.claude.com/docs/en/setup`.
- **Lance `claude` depuis `projets/regimes/`** : c'est là que se trouvent `CLAUDE.md`, `.claude/settings.json` et les skills du projet. Depuis la racine du portfolio, le `CLAUDE.md` du sous-dossier est lu seulement quand Claude ouvre des fichiers de ce dossier, et les skills et réglages ne sont pas chargés.
- Vérifie que les skills sont vues : tape `/` et cherche `fiche-lecture`, `preregistrer`, `audit-anticipation`, `journal-essai`, `revue-backtest`.
- Skills et plugins à installer : voir [`skills_cli.md`](skills_cli.md).

## 4. Messages de départ suggérés pour les sessions CLI

Session 1 (reprise) :
> Lis CLAUDE.md puis docs/JOURNAL_SESSION.md. Vérifie l'environnement : lance les tests et E00, compare avec resultats/experiences/e00_anticipation.csv et dis-moi s'il y a un écart. Ne commite rien.

Session 3 (première expérience du plan B) :
> /preregistrer P28 — complète docs/protocoles/E03_placebo.md avec moi, puis, une fois que je l'ai commité, écris experiences/e03_placebo.py avec son test, lance-le, et termine par /journal-essai E03.

Lecture :
> /fiche-lecture arXiv 2605.23959

Avant de croire un résultat :
> /revue-backtest E04

## 5. Ce qui n'est pas dans l'archive (et comment le retrouver)

| Élément | Où / comment |
|---|---|
| `data/cache/` (~35 Mo de réponses d'API) | Régénéré par les scripts de veille |
| `data/repos/` (~4,5 Go de dépôts clonés) | `python -m veille.audit 90` |
| Données Nasdaq-100 | Téléchargées automatiquement par E00 depuis le dépôt jump-models |
| Le PDF du plan v2 | Tu l'as déjà (« Plan_bots_trading_par_regime.pdf ») ; à ranger dans `docs/` si tu veux qu'il soit versionné |

## 6. Points d'attention

- `resultats/veille/papiers.csv` ne contient pas les résumés des papiers (droits des éditeurs) : ils restent dans le cache local.
- Le README du projet décrit l'état après la première session ; la section « Documentation » renvoie à tout le reste.
- Les numéros de pistes (P1–P36), d'hypothèses (H1–H45) et d'expériences (E00–E08) servent de références croisées entre les fichiers : garde-les stables. Ajoute à la suite, ne renumérote pas.

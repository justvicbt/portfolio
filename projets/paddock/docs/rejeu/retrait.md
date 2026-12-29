# Retirer une course, ou toutes

La marche à suivre si un ayant droit me demande de retirer des données. Le site d'abord, parce que c'est ce que tout le monde voit, puis l'historique de GitHub, qui garde les anciennes versions. J'ai répété les commandes sur une copie du dépôt le 28 décembre 2026, pour une course et pour toutes. Les étapes chez Vercel et chez GitHub viennent de leur documentation, je ne les ai pas essayées.

Où sont les données :

| Fichiers | Contenu |
|---|---|
| `site/public/donnees/`, et `site/public/courses/` dans l'historique | Une course par fichier, tour par tour |
| `site/tests/parite.json` et `distributions.json` | Des scénarios de test tirés de plusieurs courses |
| `docs/rejeu/results/` : les `*_cas.csv`, `validation_undercuts.csv`, `penalites.csv`, `classements.csv` et les `controle_2023_2024_*.csv` | Une ligne par arrêt ou par pilote. Ils ne sont pas sur le site |

## 1. Le site

Dans l'urgence, je mets le site en pause : Vercel, projet, Settings, General, « Pause Project ». Le site répond alors par une erreur 503, le temps de faire la suite.

### Une course

Depuis `projets/paddock/`, avec la base chargée. Je crée une branche, puis j'ajoute le nom de la course à « sauf » dans `site/publication.json`. Pour Suzuka 2025 :

```json
{ "courses": "toutes", "sauf": ["2025-suzuka"] }
```

```bash
python -m paddock exporter
python scripts/ecrire_parite.py
cd site && npm run types && npm test && npm run build
```

Je peux donner plusieurs courses. Leurs noms sont ceux des fichiers de `site/public/donnees/`. L'automatisation lit le même réglage : elle ne remettra pas en ligne une course retirée. Je fusionne ensuite dans `main`, et Vercel reconstruit le site.

Pour Suzuka 2025, il faut aussi remplacer trois images qui la montrent, `site/public/partage.png`, `site/public/partage-en.png` et `docs/rejeu/ecran_rejouer.png`, et la description des deux premières dans `site/index.html` et `site/en.html`.

### Toutes les courses

J'arrête d'abord l'automatisation, sinon elle ajouterait la course suivante : `gh workflow disable paddock-courses.yml`. Je supprime le projet chez Vercel (Settings, General, « Delete Project »), ce qui supprime aussi tous ses déploiements. Puis je retire les fichiers, les liens vers le site et les trois images, et je fusionne dans `main` :

```bash
git rm -r site/public/donnees site/tests/parite.json site/tests/distributions.json
```

Les tests du site ne passent plus : ils lisent ces fichiers.

### Les anciens déploiements

Chaque déploiement garde sa propre adresse, avec les fichiers de son époque. Pour une seule course, je supprime donc chez Vercel tous les déploiements antérieurs au retrait (Deployments, menu du déploiement, « Delete »).

### Les fichiers de l'étude

Si la demande les vise aussi, je retire les lignes de la course :

```bash
sed -i '' '/^2025,Suzuka,/d' docs/rejeu/results/*.csv
```

Deux tests échouent alors, parce qu'ils recalculent les mesures publiées à partir de ces lignes. Je garde les mesures, j'écris à côté qu'elles datent d'avant le retrait, et j'adapte les deux tests.

## 2. L'historique de GitHub

À faire une fois le retrait fusionné dans `main`. Réécrire l'historique change l'identifiant de tous les commits à partir du premier export (`6cee96b`). Ceux d'avant ne bougent pas, protocoles et résultats bruts compris, sauf si je retire aussi des fichiers de l'étude.

1. Je fusionne ou je ferme les pull requests ouvertes, et je suspends la tâche qui modifie la branche `regimes` chaque matin.

2. Je pars d'un clone neuf, avec [git-filter-repo](https://github.com/newren/git-filter-repo) 2.47 ou plus (`brew install git-filter-repo`) :

   ```bash
   git clone https://github.com/justvicbt/portfolio.git ~/portfolio-retrait
   cd ~/portfolio-retrait
   git archive -o ../garde.tar HEAD projets/paddock/site/tests projets/paddock/docs/rejeu/results
   cat > ../chemins.txt <<'FIN'
   projets/paddock/site/public/courses/2025-suzuka.json
   projets/paddock/site/public/donnees/2025-suzuka.json
   projets/paddock/site/tests/parite.json
   projets/paddock/site/tests/distributions.json
   FIN
   ```

   Pour toutes les courses, les deux premières lignes deviennent `projets/paddock/site/public/courses/` et `projets/paddock/site/public/donnees/`. Si je retire aussi des fichiers de l'étude, j'ajoute leurs chemins.

3. Je réécris l'historique, et je remets la version propre des fichiers qui restent. Je note le « First Changed Commit » affiché.

   ```bash
   git filter-repo --sensitive-data-removal --invert-paths --paths-from-file ../chemins.txt
   tar xf ../garde.tar
   git add projets/paddock
   git diff --cached --quiet || git commit -m "Paddock : fichiers remis sans les données retirées"
   ```

4. Je contrôle. La première commande ne doit rien afficher, la seconde donne les branches réécrites.

   ```bash
   git log --all --oneline -- projets/paddock/site/public/courses/2025-suzuka.json projets/paddock/site/public/donnees/2025-suzuka.json
   grep refs/heads .git/filter-repo/changed-refs
   ```

5. Je pousse seulement ces branches. C'est irréversible.

   ```bash
   git push --force origin $(sed -n 's|^refs/heads/||p' .git/filter-repo/changed-refs)
   ```

6. Je supprime mes autres copies du dépôt et je les clone à nouveau. Un push depuis une ancienne copie remettrait les données en ligne.

## 3. Ce que je ne peux pas effacer seul

Après ce push, les anciens commits restent lisibles sur GitHub par leur identifiant et par la pull request qui a publié le site. Seul le [support de GitHub](https://support.github.com) peut les effacer. Je lui donne le nom du dépôt, le nombre de pull requests touchées, le « First Changed Commit » et la raison, sans joindre de données. Il juge chaque demande et peut refuser : sa [documentation](https://docs.github.com/fr/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) dit qu'il n'efface que des données sensibles.

S'il refuse, il reste à supprimer le dépôt entier et à en publier un nouveau depuis le clone propre. Je perds alors les pull requests, les tickets et les étoiles. Les copies (« forks ») et les fichiers déjà téléchargés par d'autres restent hors de ma portée.

À la fin, je réponds à l'ayant droit : ce qui a été retiré, quand, et ce qui dépend encore de GitHub.

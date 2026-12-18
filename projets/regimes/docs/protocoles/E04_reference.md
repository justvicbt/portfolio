# E04 — Le détecteur bat-il une règle simple et un ciblage de volatilité ?

- **Hypothèses** : H9, H17 · **Pistes** : P31, référence du plan v2 · **Statut** : brouillon — **à faire en premier**

## Question
Le jump model ou le HMM apportent-ils quelque chose que n'apportent pas déjà (a) une règle simple et (b) un ciblage de volatilité ?

## Hypothèse et prédiction
Prédiction honnête, à réfuter : le ciblage de volatilité obtient l'essentiel du gain sur le drawdown, et le détecteur n'ajoute qu'un peu de Sharpe, non significatif.

## Données
Nasdaq-100, test 2008–2024 (comme E00), puis les marchés de H12.

## Méthode — les concurrents
1. Buy & hold.
2. **Règle 200 jours** : investi si prix > moyenne mobile 200 jours (décision en t, exécution en t+1).
3. **Règle 200 jours + volatilité** : investi si prix > MM200 **et** volatilité 20 jours < médiane glissante de 3 ans.
4. **Ciblage de volatilité** (Moreira & Muir) : poids = min(1, vol cible / vol estimée par EWMA 20 jours), vol cible = volatilité médiane de l'entraînement.
5. **JM C** et **HMM C** d'E00 (0/1).
6. **JM C progressif** : poids = probabilité haussière filtrée (`predict_proba_online`).
7. **JM C + ciblage de volatilité** : poids = (5) × (6).

Aucun paramètre n'est optimisé sur le test : 200 jours, 20 jours et 3 ans sont des conventions fixées à l'avance.

## Variantes et nombre d'essais
7 variantes (+7 au journal).

## Métriques
- **Principale** : drawdown maximal.
- Secondaires : Sharpe, rendement annuel, Calmar, turnover, écarts appariés JM − ciblage de volatilité et JM − règle 200 jours (IC à 95 %).

## Critère de décision
- **H9 non réfutée** si JM C (ou JM C + volatilité) bat le ciblage de volatilité seul avec un IC d'écart de Sharpe > 0 **ou** un drawdown inférieur de 20 % relatifs.
- **H17 « simple suffit »** : non réfutée si l'écart JM − règle 200 jours + volatilité a un IC qui contient zéro sur le Sharpe et que le drawdown est à ±20 %.

## Pourquoi c'est important
C'est l'adversaire et le plan B du projet (plan v2, recommandation 2). Si la règle simple ou le ciblage de volatilité suffisent, ils vont en production (Plan F).

## Résultat
*(à remplir)*

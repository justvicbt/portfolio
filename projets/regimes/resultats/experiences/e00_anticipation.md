# E00 — Combien de performance l'anticipation fabrique-t-elle ?

Code : [`experiences/e00_anticipation.py`](../../experiences/e00_anticipation.py) · Données brutes : [`e00_anticipation.csv`](e00_anticipation.csv), [`e00_ecarts_sharpe.csv`](e00_ecarts_sharpe.csv)

## Question

L'audit des dépôts GitHub (voir [`audit_verifie.md`](../veille/audit_verifie.md)) montre qu'il est facile de décoder les régimes sur toute la série, puis de les utiliser comme signal. C'est le cas avec `model.predict(X)` de hmmlearn, `smoothed_marginal_probabilities` de statsmodels ou `predict()` de jumpmodels. Ces trois méthodes utilisent des données postérieures à la date de décision. Cette expérience mesure ce que ce biais rapporte sur un même marché, avec un même modèle et une même règle de trading.

## Protocole

- **Marché** : Nasdaq-100 en données journalières. Entraînement de 1990 à 2007, test de 2008 à septembre 2024 (environ 16,7 ans).
- **Variables** : celles de l'exemple jumpmodels, c'est-à-dire rendement moyen, écart à la baisse et ratio de Sortino, lissés exponentiellement sur des demi-vies de 5, 20 et 60 jours. Toutes sont calculées sur le passé. Le centrage-réduction utilise les statistiques de l'entraînement.
- **Modèles** : HMM gaussien à 2 états (hmmlearn, meilleur de 10 initialisations) et jump model à 2 états (pénalité de saut de 50, reprise de l'exemple, sans optimisation).
- **Règle** : investi à 100 % si le régime connu à la clôture de la veille est haussier, en cash sinon. Coût de 10 points de base par changement de position.
- **Quatre niveaux d'honnêteté** :
  - **A** : modèle ajusté sur tout l'historique, régimes décodés sur toute la série. C'est la pratique la plus courante sur GitHub.
  - **B** : modèle ajusté sur l'entraînement seulement, mais régimes du test décodés d'un bloc (Viterbi ou lissage).
  - **C** : honnête, avec inférence en ligne (filtrée) jour après jour.
  - **D** : comme C, avec 1 à 5 jours de délai d'exécution supplémentaire (hypothèse H4 du plan).
- **Statistiques** : écarts de Sharpe estimés par bootstrap par blocs appariés (blocs de 20 jours, 2 000 tirages). Chaque variante est comparée à la version honnête du même modèle, sur les mêmes jours.

## Résultats (test 2008–2024, nets de coûts)

| Variante | Sharpe | Rendement annuel | Volatilité | Drawdown max | Bascules / an |
|---|---|---|---|---|---|
| Buy & hold | 0,70 | 14,5 % | 23,0 % | −49,6 % | — |
| HMM A · tout l'historique, Viterbi global | 1,08 | 13,2 % | 12,2 % | −13,2 % | 3,3 |
| HMM B · entraînement seul, Viterbi sur le test | 0,91 | 12,3 % | 13,9 % | −20,6 % | 1,5 |
| HMM B' · entraînement seul, lissé (avant-arrière) | 0,91 | 12,3 % | 13,9 % | −20,6 % | 1,5 |
| **HMM C · en ligne (filtré)** | **0,76** | 10,0 % | 13,7 % | −28,8 % | 2,1 |
| HMM D · + 1 / 2 / 3 / 5 j de délai | 0,81 / 0,77 / 0,81 / 0,86 | | | −25,7 à −17,9 % | 2,1 |
| JM A · tout l'historique, `predict()` global | 1,34 | 20,2 % | 14,5 % | −13,6 % | 1,0 |
| JM B · entraînement seul, `predict()` sur le test | 1,17 | 19,2 % | 16,1 % | −15,9 % | 0,8 |
| **JM C · en ligne (`predict_online`)** | **0,78** | 12,4 % | 16,8 % | −28,3 % | 1,1 |
| JM D · + 1 / 2 / 3 / 5 j de délai | 0,79 / 0,74 / 0,75 / 0,74 | | | −31,9 à −28,2 % | 1,1 |

**Écarts de Sharpe appariés (IC 95 %)**

| Comparaison | Écart | IC 95 % | Lecture |
|---|---|---|---|
| HMM A − HMM C | +0,32 | [+0,08 ; +0,56] | Biais significatif |
| HMM B − HMM C | +0,14 | [+0,06 ; +0,24] | Biais significatif, même sans fuite dans l'entraînement |
| JM A − JM C | +0,56 | [+0,30 ; +0,80] | Biais significatif |
| JM B − JM C | +0,39 | [+0,18 ; +0,58] | Biais significatif |
| HMM + 5 j − HMM C | +0,09 | [−0,06 ; +0,24] | Bruit |
| JM + 5 j − JM C | −0,04 | [−0,17 ; +0,06] | Bruit |
| HMM C − Buy & hold | +0,06 | [−0,33 ; +0,45] | Indiscernable |
| JM C − Buy & hold | +0,08 | [−0,22 ; +0,40] | Indiscernable |

## Ce qu'on en retient

1. **L'anticipation crée la majeure partie de la performance affichée.** Avec le jump model, décoder le test d'un bloc fait passer le Sharpe de 0,78 à 1,17, alors que le modèle n'a jamais vu ces données à l'entraînement. Un backtest qui utilise `predict()` au lieu de `predict_online()` est donc faux, même avec un découpage entraînement/test propre. C'est le piège le plus discret : le découpage donne une impression de rigueur.
2. **La version honnête ne bat pas le buy & hold en Sharpe de façon mesurable**, mais elle **réduit nettement le drawdown** : environ −28 % contre −50 %. C'est exactement ce que le plan annonçait : le gain le plus probable est une baisse des pertes maximales, pas une hausse du rendement.
3. **Surprise, à confirmer ailleurs : 1 à 5 jours de délai ne dégradent pas le résultat de façon mesurable.** Ces détecteurs réagissent lentement de toute façon. Leur valeur, quand elle existe, vient des régimes longs (2008, 2022), pas du timing fin. Le HMM avec 5 jours de délai fait même mieux (0,86), mais l'intervalle de confiance montre que c'est du bruit. Ce résultat ouvre une piste (P1 dans [`docs/pistes.md`](../../docs/pistes.md)) : si attendre ne coûte rien, on peut attendre *mieux informé*.
4. Pour HMM B, le Viterbi et le lissage avant-arrière donnent ici exactement les mêmes positions. Les deux décodages « d'un bloc » se valent.

## Mise à jour du 18/12/2026, après lecture de la littérature

Les chiffres ci-dessus n'ont pas changé : la relance sur Mac redonne des CSV identiques octet par octet.

- **Délai : la version « honnête » C est optimiste d'un jour.** Dans E00 C, le régime connu à la clôture de t décide la position du jour t+1, sans aucun délai d'exécution. Shu, Yu & Mulvey (2024), le protocole de référence pour ce modèle, appliquent le signal de la clôture t à partir de t+2 : leur cas de base correspond à **E00 D+1** (Sharpe 0,79 pour le JM, 0,81 pour le HMM). L'écart D+1 − C n'est pas significatif (+0,01 pour le JM, IC [−0,06 ; +0,09]). Les conclusions ne changent donc pas, mais **à partir d'E03, la référence honnête est D+1** (décision de Victor, 18/12/2026). Voir la [fiche Shu 2024](../../docs/fiches/2024_shu_jump-model.md).
- **La méthode d'E00 n'est pas nouvelle.** Comparer une version propre et une version fautive en ne changeant qu'une règle, avec un écart apparié, est la démarche de Zhang, Li, Peng & Chen (2026, arXiv 2605.23959), sur des panels d'actions et 5 types de fuite. Ce qu'E00 ajoute, c'est un canal de fuite qu'ils ne mesurent pas : le **décodage des régimes d'un bloc** (Viterbi, lissage, `predict()`). Voir la [fiche Zhang 2026](../../docs/fiches/2026_zhang_one-switch.md).
- **Les tests de troncature ne prouvent pas l'absence d'anticipation.** Ils comparent deux exécutions à des dates choisies. Fonseca (2026, arXiv 2607.04958) montre que ce type de test peut rater des fuites, et qu'un test silencieux ne certifie rien. Les tests du projet sont un filet de sécurité, pas une preuve. Voir la [fiche Fonseca 2026](../../docs/fiches/2026_fonseca_non-interference.md).

## Limites

- Un seul marché, un seul découpage et des paramètres repris tels quels. Ce n'est pas une stratégie à garder, c'est la mesure d'un biais.
- La période de test contient deux grands marchés baissiers (2008 et 2022). Le résultat honnête dépend beaucoup de ces deux épisodes (piège 4 du plan).
- Le bootstrap par blocs suppose une dépendance limitée à environ 20 jours. Les régimes durent plus longtemps, donc les intervalles sont probablement un peu trop étroits.
- Les données Nasdaq-100 viennent de Yahoo Finance via le dépôt jumpmodels. Ce sont des prix d'indice sans dividendes, et l'indice lui-même n'est pas investissable sans frais de réplication.

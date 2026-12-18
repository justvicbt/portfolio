# Audit des dépôts — vérification manuelle

L'audit automatique ([`audit.md`](audit.md)) repère des soupçons par expressions régulières. Ici, une quinzaine de dépôts de régimes ont été relus dans le code, qu'ils aient été signalés par une règle ou trouvés par une recherche manuelle (`grep` sur les appels HMM, K-means et Markov).

**Conclusion méthodologique d'abord : l'audit par expressions régulières ne trouve pas les failles qui comptent.**
- Tous les soupçons forts relus étaient des faux positifs (5 dépôts : tubakhxn, dbogatic, je-suis-tm, financialnoob ×2 règles, QuhiQuhihi).
- Les deux failles graves confirmées (akash-kumar5, LSEG) n'ont déclenché **aucune** règle.

Une anticipation se voit dans le comportement du code, pas dans son texte. L'outil utile est un **test dynamique de troncature** : relancer le calcul des signaux avec les données coupées à la date T, et vérifier qu'il redonne les mêmes signaux. Voir la piste P3 dans [`docs/pistes.md`](../../docs/pistes.md).

## Ce qui fonctionne (à imiter)

| Dépôt | Ce qui est bien fait |
|---|---|
| [QuhiQuhihi/regime_model](https://github.com/QuhiQuhihi/regime_model) (130★) | Probabilités **filtrées** (récurrence avant seule), réajustement mensuel sur une fenêtre glissante de 504 jours, exécution à la clôture suivante, coûts de 5 pb par dollar échangé, tests unitaires sur le calcul des coûts. Le README reconnaît que la règle d'allocation a été conçue sur la même histoire. C'est le meilleur exemple trouvé. |
| [Yizhan-Oliver-Shu/jump-models](https://github.com/Yizhan-Oliver-Shu/jump-models) (bibliothèque) | Elle sépare `predict_online()` (honnête) de `predict()` (utilise tout l'échantillon). L'exemple le signale explicitement. Le piège tient donc à l'usage, pas à la bibliothèque, mais le nom `predict()` invite à la faute. L'expérience E00 mesure son coût : +0,39 de Sharpe fictif. |
| [jackson-video-resources/markov-hedge-fund-method](https://github.com/jackson-video-resources/markov-hedge-fund-method) (513★) | Le backtest walk-forward est réellement sans anticipation : matrice de transition estimée sur `labels[:t]`, position appliquée au rendement de t+1. Le HMM du script est purement descriptif (faux positif de l'audit). |

## Failles confirmées

| Dépôt | Faille | Effet |
|---|---|---|
| [akash-kumar5/CryptoMarket_Regime_Classifier](https://github.com/akash-kumar5/CryptoMarket_Regime_Classifier) (52★) | Le HMM est ajusté et décodé (Viterbi) sur **tout** le jeu de données, test compris. Un LSTM apprend ensuite à prédire ces étiquettes. Les cibles du test contiennent donc de l'information future, et les paramètres du HMM ont vu le test. | La précision affichée mesure la capacité à recopier un étiquetage a posteriori, pas à prévoir. Aucune comparaison avec la référence triviale « le régime de demain = celui d'aujourd'hui », alors que les régimes sont très persistants. |
| [LSEG-API-Samples/…MarketRegimeDetection…](https://github.com/LSEG-API-Samples/Article.RD.Python.MarketRegimeDetectionUsingStatisticalAndMLBasedApproaches) (66★) | Réentraînement tous les 20 jours **sans réaligner les numéros d'états**. Or la position est `+1 si état == 1, sinon −1`. Après un réajustement, l'état 1 peut désigner l'autre régime. | Le signe de la position peut s'inverser sans que le marché ait changé. L'inférence est bien en ligne (pas d'anticipation), mais il n'y a ni coûts ni contrôle de cohérence des étiquettes. |
| [jackson-video-resources/markov-hedge-fund-method](https://github.com/jackson-video-resources/markov-hedge-fund-method) (513★) | Pas de coûts, alors que la position (+1/0/−1) peut changer chaque jour. Le champ `n_trades` compte en réalité des jours. | Le Sharpe affiché est brut et le nombre d'opérations est surestimé. |

## Faux positifs de l'audit automatique (et pourquoi)

| Dépôt | Soupçon (règle ou recherche manuelle) | Pourquoi ce n'est pas une faille |
|---|---|---|
| [Marblez/HMM_Trading](https://github.com/Marblez/HMM_Trading) | `fit(obs)` puis `predict(obs)` (manuel) | Le HMM est réajusté chaque jour sur l'historique disponible, et seul le dernier état du Viterbi est utilisé. Le dernier état ne dépend que du passé. |
| [financialnoob/pairs_trading](https://github.com/financialnoob/pairs_trading) (351★) | `lissage_statsmodels`, `split_aleatoire` | `smoothed_marginal_probabilities[-1]` sur une fenêtre qui s'agrandit : au dernier point, probabilité lissée = probabilité filtrée. C'est correct, mais fragile : le même code avec `[-2]` serait faux. Le `train_test_split` sert à la sélection des paires, pas au backtest (non relu en détail). |
| [je-suis-tm/quant-trading](https://github.com/je-suis-tm/quant-trading) (11 k★) | `split_aleatoire` | `shuffle=False` est bien présent, mais après une parenthèse imbriquée que l'expression régulière ne sait pas sauter. |
| [tubakhxn/Market-Regime-Detection-System](https://github.com/tubakhxn/Market-Regime-Detection-System) | `hmm_predict_global`, `cluster_global` | Le code HMM est commenté. Le K-means actif est ajusté sur tout l'historique, mais ne sert qu'à colorier un graphique. |
| [dbogatic/stock-evaluation](https://github.com/dbogatic/stock-evaluation) | `lissage_statsmodels` | Probabilités lissées tracées dans un graphique descriptif, pas utilisées pour trader. |
| [QuhiQuhihi/regime_model](https://github.com/QuhiQuhihi/regime_model) | `cluster_global` | Un mélange gaussien sert de comparaison dans l'étude, pas de signal. |
| [uday-31/detecting-market-regime-changes](https://github.com/uday-31/detecting-market-regime-changes) | `fit(X)` puis `predict(X)` (manuel) | Le HMM étiquette l'entraînement ; un classifieur prend le relais en validation. C'est plausiblement correct, mais pas relu en entier. |

## Les trois pièges qui reviennent

1. **Décoder d'un bloc** (Viterbi, lissage, `predict()`) au lieu de filtrer. C'est le plus coûteux (E00) et le plus discret, car il survit à un découpage entraînement/test propre.
2. **Changement de numéro d'état au réentraînement** (« label switching »). Personne ne le teste. Le remède est simple : réaligner les états par appariement des centres (méthode hongroise) ou les trier par une statistique stable (volatilité, rendement).
3. **Pas de coûts et pas de référence triviale.** 56 % des dépôts audités ne modélisent aucun coût. Aucun dépôt de régimes ne compare son détecteur à une règle simple (moyenne 200 jours, volatilité contre médiane).

À cela s'ajoute l'absence de tests : 68 % des dépôts n'en ont aucun, et 83 % n'ont pas d'intégration continue.

# Audit statique des dépôts

84 dépôts audités (clone + lecture des fichiers .py et .ipynb). Chaque règle est un soupçon trouvé par expression régulière ; les cas forts sont relus à la main dans `audit_verifie.md`.

## Fréquence de chaque soupçon

| Règle | Gravité | Ce que ça veut dire | Dépôts touchés |
|---|---|---|---|
| `lissage_statsmodels` | forte | Probabilités de régime lissées (utilisent toute la série, donc le futur) | 4 / 84 (5%) |
| `hmm_predict_global` | forte | HMM ajusté puis décodé (Viterbi/predict) sur la même série complète, sans boucle glissante | 3 / 84 (4%) |
| `split_aleatoire` | forte | train_test_split sans shuffle=False sur une série temporelle | 7 / 84 (8%) |
| `cluster_global` | moyenne | Clustering (KMeans/GMM) ajusté sur tout l'historique puis utilisé comme signal | 6 / 84 (7%) |
| `normalisation_globale` | moyenne | Normalisation (scaler) ajustée sur tout l'échantillon | 4 / 84 (5%) |
| `decalage_negatif` | a_verifier | shift(-k) : donnée future (légitime pour une cible, fuite si c'est une variable) | 17 / 84 (20%) |
| `remplissage_arriere` | moyenne | bfill : remplit le passé avec une valeur future | 20 / 84 (24%) |
| `constituants_actuels` | moyenne | Liste actuelle des constituants d'indice (biais du survivant) | 2 / 84 (2%) |
| `sans_couts_modelises` | — | Coûts de transaction absents du code | 47 / 84 (56%) |
| `sans_tests` | — | Aucun test automatisé | 57 / 84 (68%) |
| `sans_ci` | — | Aucune intégration continue | 70 / 84 (83%) |

## Détail par dépôt

| Dépôt | Étoiles | Fichiers | Coûts | Tests | Soupçons |
|---|---|---|---|---|---|
| [jackson-video-resources/markov-hedge-fund-method](https://github.com/jackson-video-resources/markov-hedge-fund-method) | 513 | 1 | non | non | — |
| [kieranjwood/slow-momentum-fast-reversion](https://github.com/kieranjwood/slow-momentum-fast-reversion) | 281 | 12 | non | non | decalage_negatif (2), remplissage_arriere (1) |
| [GifariKemal/xaubot-ai](https://github.com/GifariKemal/xaubot-ai) | 132 | 136 | oui | oui | split_aleatoire (1), decalage_negatif (2) |
| [QuhiQuhihi/regime_model](https://github.com/QuhiQuhihi/regime_model) | 130 | 20 | oui | oui | cluster_global (1) |
| [tubakhxn/Market-Regime-Detection-System](https://github.com/tubakhxn/Market-Regime-Detection-System) | 114 | 2 | non | non | hmm_predict_global (1), cluster_global (1) |
| [davidxu277/alpha-timing](https://github.com/davidxu277/alpha-timing) | 114 | 5 | oui | oui | decalage_negatif (1), remplissage_arriere (2) |
| [nmj94/momentum-lab](https://github.com/nmj94/momentum-lab) | 91 | 61 | oui | oui | remplissage_arriere (1) |
| [RyanJHamby/stock-screener](https://github.com/RyanJHamby/stock-screener) | 80 | 44 | non | oui | — |
| [mirkovicdev/CLUSTERING-MARKET-REGIMES](https://github.com/mirkovicdev/CLUSTERING-MARKET-REGIMES) | 73 | 8 | non | non | cluster_global (3) |
| [jo-cho/trading-rules-using-machine-learning](https://github.com/jo-cho/trading-rules-using-machine-learning) | 71 | 8 | non | non | cluster_global (1), normalisation_globale (1) |
| [0xagarg/xau-ai-trading-bot](https://github.com/0xagarg/xau-ai-trading-bot) | 64 | 136 | oui | oui | split_aleatoire (1), decalage_negatif (2) |
| [zhou343-de/easyup-platform](https://github.com/zhou343-de/easyup-platform) | 57 | 3 | oui | non | — |
| [akash-kumar5/CryptoMarket_Regime_Classifier](https://github.com/akash-kumar5/CryptoMarket_Regime_Classifier) | 52 | 19 | oui | non | decalage_negatif (2), remplissage_arriere (1) |
| [Nikhil-Kumar-Patel/Hidden-Makov-Model](https://github.com/Nikhil-Kumar-Patel/Hidden-Makov-Model) | 46 | 2 | non | non | — |
| [issaz/signature-regime-detection](https://github.com/issaz/signature-regime-detection) | 43 | 49 | non | oui | — |
| [Marblez/HMM_Trading](https://github.com/Marblez/HMM_Trading) | 41 | 13 | non | non | — |
| [lamres/hmm_market_behavior](https://github.com/lamres/hmm_market_behavior) | 41 | 2 | oui | non | — |
| [theo-dim/regime_detection_ml](https://github.com/theo-dim/regime_detection_ml) | 34 | 2 | non | non | — |
| [tiagomonteiro0715/AI-Powered-Energy-Algorithmic-Trading-Integrating-Hidden-Markov-Models-with-Neural-Networks](https://github.com/tiagomonteiro0715/AI-Powered-Energy-Algorithmic-Trading-Integrating-Hidden-Markov-Models-with-Neural-Networks) | 29 | 3 | non | non | — |
| [emerzon/mtdata-mcp](https://github.com/emerzon/mtdata-mcp) | 26 | 821 | oui | oui | lissage_statsmodels (2), remplissage_arriere (17) |
| [git-kevinxuhuili/KalmaN-Filter-Based-Pairs-Trading-Strategy-with-HMM](https://github.com/git-kevinxuhuili/KalmaN-Filter-Based-Pairs-Trading-Strategy-with-HMM) | 24 | 5 | non | non | hmm_predict_global (1) |
| [oka-labs1742/auto-trade-v2](https://github.com/oka-labs1742/auto-trade-v2) | 24 | 1 | non | non | — |
| [Artelys/knitro-modeling-examples](https://github.com/Artelys/knitro-modeling-examples) | 24 | 14 | oui | non | cluster_global (2) |
| [0x596173736972/MarketRegimeTrader](https://github.com/0x596173736972/MarketRegimeTrader) | 22 | 17 | oui | non | — |
| [ruuOnChain/HedgeFund-Skills](https://github.com/ruuOnChain/HedgeFund-Skills) | 22 | 9 | non | non | — |
| [Mattbusel/srfm-lab](https://github.com/Mattbusel/srfm-lab) | 21 | 1728 | oui | oui | split_aleatoire (3), decalage_negatif (13), remplissage_arriere (28) |
| [amin-sharifi-github/alphafx-trading-system](https://github.com/amin-sharifi-github/alphafx-trading-system) | 21 | 12 | non | non | — |
| [CameronScarpati/lob-regime-scanner](https://github.com/CameronScarpati/lob-regime-scanner) | 20 | 39 | oui | oui | remplissage_arriere (1) |
| [AIM-IT4/StochasticModelsAssetPricing](https://github.com/AIM-IT4/StochasticModelsAssetPricing) | 20 | 2 | non | non | — |
| [akash-kumar5/Live-Market-Regime-Classifier](https://github.com/akash-kumar5/Live-Market-Regime-Classifier) | 19 | 4 | non | non | — |
| [nitinblue/income-desk](https://github.com/nitinblue/income-desk) | 19 | 421 | oui | oui | decalage_negatif (1), remplissage_arriere (1) |
| [prakulhiremath/LOB-Latent-Regimes](https://github.com/prakulhiremath/LOB-Latent-Regimes) | 19 | 7 | non | non | remplissage_arriere (6) |
| [yvesdhondt/MarketMoodRing](https://github.com/yvesdhondt/MarketMoodRing) | 17 | 14 | non | non | decalage_negatif (1) |
| [ARahimiQuant/forecasting-economic-and-market-regimes](https://github.com/ARahimiQuant/forecasting-economic-and-market-regimes) | 17 | 4 | non | non | constituants_actuels (1) |
| [jingerzz/clarion-intelligence-system](https://github.com/jingerzz/clarion-intelligence-system) | 17 | 119 | oui | oui | remplissage_arriere (5) |
| [SMalaekeh/qqq-options-alpha-research](https://github.com/SMalaekeh/qqq-options-alpha-research) | 17 | 7 | non | non | — |
| [uday-31/detecting-market-regime-changes](https://github.com/uday-31/detecting-market-regime-changes) | 16 | 16 | non | oui | — |
| [microprediction/regimelib](https://github.com/microprediction/regimelib) | 16 | 77 | non | oui | — |
| [kjpou1/regimetry](https://github.com/kjpou1/regimetry) | 15 | 73 | non | non | split_aleatoire (1), decalage_negatif (1) |
| [dbogatic/stock-evaluation](https://github.com/dbogatic/stock-evaluation) | 15 | 11 | non | non | lissage_statsmodels (1) |
| [kratu/wess_hmm](https://github.com/kratu/wess_hmm) | 15 | 6 | non | non | — |
| [ArturSepp/GoalBasedAllocation](https://github.com/ArturSepp/GoalBasedAllocation) | 14 | 60 | non | oui | remplissage_arriere (2) |
| [tanish35/Momentum-Investing](https://github.com/tanish35/Momentum-Investing) | 14 | 2 | oui | non | — |
| [wellbeing18/pgm-oil](https://github.com/wellbeing18/pgm-oil) | 14 | 4 | non | non | decalage_negatif (2), remplissage_arriere (2) |
| [vrd07/Quant_Trading](https://github.com/vrd07/Quant_Trading) | 13 | 357 | oui | oui | decalage_negatif (7), remplissage_arriere (6) |
| [vladyslavmHord/VORTEX](https://github.com/vladyslavmHord/VORTEX) | 13 | 40 | oui | oui | — |
| [WQU-Capstone/Automated_Options_Trading_System](https://github.com/WQU-Capstone/Automated_Options_Trading_System) | 13 | 1 | non | non | lissage_statsmodels (1) |
| [blackswan-quants/marketregime_hmm](https://github.com/blackswan-quants/marketregime_hmm) | 12 | 21 | non | oui | — |
| [JATINDHURVE/Regime-Identification-using-Hidden-Markov-Model-and-Portfolio-optimization](https://github.com/JATINDHURVE/Regime-Identification-using-Hidden-Markov-Model-and-Portfolio-optimization) | 12 | 4 | non | non | remplissage_arriere (1) |
| [ypeng12/Quant.ai](https://github.com/ypeng12/Quant.ai) | 11 | 1165 | oui | oui | decalage_negatif (72), remplissage_arriere (108) |
| [manuelmusngi/regime_switching_modeling-energy-futures](https://github.com/manuelmusngi/regime_switching_modeling-energy-futures) | 10 | 14 | non | non | hmm_predict_global (2) |
| [felipemoret77/robust-deep-market-making](https://github.com/felipemoret77/robust-deep-market-making) | 10 | 50 | non | non | — |
| [AmpyFin/Euler](https://github.com/AmpyFin/Euler) | 10 | 59 | non | oui | remplissage_arriere (1) |
| [CHRIS5992/NiftyScalpingBot](https://github.com/CHRIS5992/NiftyScalpingBot) | 10 | 17 | oui | non | decalage_negatif (2), remplissage_arriere (1) |
| [akeele/StockMarketHMM](https://github.com/akeele/StockMarketHMM) | 10 | 7 | non | non | — |
| [je-suis-tm/quant-trading](https://github.com/je-suis-tm/quant-trading) | 11476 | 26 | oui | non | split_aleatoire (2), cluster_global (1), decalage_negatif (1) |
| [jamesmawm/High-Frequency-Trading-Model-with-IB](https://github.com/jamesmawm/High-Frequency-Trading-Model-with-IB) | 2964 | 7 | non | non | — |
| [51bitquant/binance_grid_trader](https://github.com/51bitquant/binance_grid_trader) | 996 | 32 | non | non | — |
| [KidQuant/Pairs-Trading-With-Python](https://github.com/KidQuant/Pairs-Trading-With-Python) | 871 | 1 | non | non | — |
| [jianweiweng05/qsx-strategy-score](https://github.com/jianweiweng05/qsx-strategy-score) | 857 | 26 | oui | oui | — |
| [rolling-panda-san/notebooks](https://github.com/rolling-panda-san/notebooks) | 791 | 29 | non | non | split_aleatoire (1) |
| [hzjken/crypto-arbitrage-framework](https://github.com/hzjken/crypto-arbitrage-framework) | 704 | 7 | oui | non | — |
| [philipperemy/FX-1-Minute-Data](https://github.com/philipperemy/FX-1-Minute-Data) | 697 | 6 | non | non | — |
| [chrism2671/PyTrendFollow](https://github.com/chrism2671/PyTrendFollow) | 475 | 40 | oui | oui | decalage_negatif (1) |
| [moss-site/moss-trade-bot-skills](https://github.com/moss-site/moss-trade-bot-skills) | 392 | 303 | oui | oui | remplissage_arriere (5) |
| [financialnoob/pairs_trading](https://github.com/financialnoob/pairs_trading) | 351 | 24 | oui | non | lissage_statsmodels (1), split_aleatoire (1), remplissage_arriere (2) |
| [shenyichen105/Deep-Reinforcement-Learning-in-Stock-Trading](https://github.com/shenyichen105/Deep-Reinforcement-Learning-in-Stock-Trading) | 323 | 4 | non | non | — |
| [aoki-h-jp/funding-rate-arbitrage](https://github.com/aoki-h-jp/funding-rate-arbitrage) | 315 | 9 | oui | non | — |
| [bradleyboyuyang/Statistical-Arbitrage](https://github.com/bradleyboyuyang/Statistical-Arbitrage) | 291 | 4 | non | non | — |
| [wywongbd/pairstrade-fyp-2019](https://github.com/wywongbd/pairstrade-fyp-2019) | 273 | 46 | oui | non | — |
| [SpencerPao/Quantitative_Strategies](https://github.com/SpencerPao/Quantitative_Strategies) | 221 | 7 | oui | non | — |
| [marketneutral/pairs-trading-with-ML](https://github.com/marketneutral/pairs-trading-with-ML) | 219 | 2 | non | non | normalisation_globale (1) |
| [tibkiss/huba-v1](https://github.com/tibkiss/huba-v1) | 201 | 66 | oui | oui | — |
| [simaomsarmento/PairsTrading](https://github.com/simaomsarmento/PairsTrading) | 180 | 25 | oui | non | normalisation_globale (1), decalage_negatif (1), remplissage_arriere (1) |
| [hudson-and-thames/arbitrage_research](https://github.com/hudson-and-thames/arbitrage_research) | 166 | 32 | oui | non | decalage_negatif (1), constituants_actuels (3) |
| [DipperPol/quant-formulas-trading](https://github.com/DipperPol/quant-formulas-trading) | 159 | 12 | non | oui | — |
| [The-FinAI/trials](https://github.com/The-FinAI/trials) | 137 | 22 | oui | oui | — |
| [wangy8989/Pairs-Trading-with-Machine-Learning](https://github.com/wangy8989/Pairs-Trading-with-Machine-Learning) | 129 | 2 | non | non | normalisation_globale (1) |
| [lamres/renko_trend_following_strategy_catalyst](https://github.com/lamres/renko_trend_following_strategy_catalyst) | 126 | 4 | oui | non | — |
| [51bitquant/multi_pairs_martingle_bot](https://github.com/51bitquant/multi_pairs_martingle_bot) | 126 | 12 | oui | non | — |
| [sapphire921/HFT-Pairs-Trading](https://github.com/sapphire921/HFT-Pairs-Trading) | 107 | 2 | oui | non | — |
| [razielapps/chfjpy_bot](https://github.com/razielapps/chfjpy_bot) | 101 | 4 | non | non | — |
| [rlindland/options-market-making](https://github.com/rlindland/options-market-making) | 91 | 2 | non | non | — |
| [jerryxyx/TreasuryFutureTrading](https://github.com/jerryxyx/TreasuryFutureTrading) | 88 | 4 | oui | oui | — |

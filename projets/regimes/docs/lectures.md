# Liste de lecture

Construite à partir de la veille ([`papiers.md`](../resultats/veille/papiers.md), [`anteriorite.md`](../resultats/veille/anteriorite.md)) et du plan v2. Une fiche par papier lu, dans [`fiches/`](fiches/), avec le [modèle](fiches/_modele.md) (une demi-page). Un papier sans coûts ni test hors échantillon vaut une idée, pas une preuve.

**Où trouver les textes** : arXiv (libre) ; SSRN (souvent la version de travail gratuite) ; la bibliothèque de l'INSEEC (accès aux revues : à vérifier) ; Google Scholar (« All versions », pour trouver un PDF auteur).

Légende : **★★★** à lire avant de coder la piste concernée · **★★** pendant · **★** pour approfondir. « Cit. loc. » = nombre de papiers du corpus qui le citent.

## 1. Validation et biais (à lire en premier)

| Prio | Référence | Pourquoi | Pistes |
|---|---|---|---|
| ★★★ | Bailey & López de Prado (2014), *The Deflated Sharpe Ratio*, JPM 40(5) | Corriger le Sharpe du nombre d'essais (cit. loc. 70) | Toutes |
| ★★★ | Bailey, Borwein, López de Prado & Zhu (2016/2017), *The Probability of Backtest Overfitting*, J. Comp. Finance | PBO, CSCV (cit. loc. 51) | Toutes |
| ★★★ | López de Prado (2018), *Advances in Financial Machine Learning*, ch. 3, 4, 7, 11–14 | Étiquetage, CV purgée, pourquoi les backtests mentent | P14, P26 |
| ★★★ | Zhang, Li, Peng & Chen (2026), *When Alpha Disappears: A One-Switch Benchmark for Decision-Time Leakage in Financial Backtests*, arXiv 2605.23959 | Concurrent direct de P3 · **fiche faite** ([18/12/2026](fiches/2026_zhang_one-switch.md)) | P3, P24 |
| ★★★ | Fonseca (2026), *Look-Ahead-Freedom as Temporal Non-Interference*, arXiv 2607.04958 | Définition formelle de l'absence d'anticipation · **fiche faite** ([18/12/2026](fiches/2026_fonseca_non-interference.md)) | P3 |
| ★★ | Bhand & Joshi (2026), *The Illusion of Alpha: Quantifying Hidden Data Leakage in Financial Machine Learning*, Research Square (prépublication) | Mesure de la fuite, comme E00 | P3, P24 |
| ★★ | Zhang & Stadie (2026), *Temporal Leakage in LLM Backtesting*, arXiv 2608.02985 | Indispensable avant P36 | P36 |
| ★★ | Harvey, Liu & Zhu (2016), *… and the Cross-Section of Expected Returns*, RFS (cit. loc. 69) | Seuils de t-stat face aux essais multiples | Toutes |
| ★★ | Sullivan, Timmermann & White (1999), *Data-Snooping, Technical Trading Rule Performance, and the Bootstrap*, JF | Ancêtre du test placebo | P28 |
| ★★ | Bailey, Borwein, López de Prado & Zhu (2014), *Pseudo-Mathematics and Financial Charlatanism*, Notices AMS (cit. loc. 41) | Vulgarisation du surapprentissage | — |
| ★ | Falck, Rej & Thesmar (2022), *When do systematic strategies decay?*, Quantitative Finance | Dérive des stratégies | P22 |

## Fiches d'antériorité du 20/12/2026 (dossier complet, tâche 2)

Accès au texte indiqué en tête de chaque fiche : **intégral** (lu dans le PDF auteur ou en accès libre), **agent** (texte arXiv lu par un agent de lecture web, non relu par moi), **résumé** (texte payant ou inaccessible : champs détaillés non vérifiés, à relire avant tout protocole qui en dépend).

| Fiche | Accès | Pistes |
|---|---|---|
| [Cederburg et al. 2020](fiches/2020_cederburg_vol-geree.md), portefeuilles gérés par la volatilité (JFE) | intégral | référence de production, DEC-02 |
| [Wang & Yan 2021](fiches/2021_wang_vol-baissiere.md), volatilité baissière (JBF) | intégral | NP-27 |
| [Harvey et al. 2018](fiches/2018_harvey_ciblage-vol.md), effet du ciblage de volatilité (JPM) | intégral | DEC-03 |
| [Bongaerts, Kang & van Dijk 2020](fiches/2020_bongaerts_ciblage-conditionnel.md), ciblage conditionnel (FAJ) | intégral | NP-27, P16 |
| [Kurth et al. 2026](fiches/2026_kurth_tendance.md), la tendance est-elle encore une amie ? (arXiv) | agent | P18, NP-16 |
| [Gençay 2026](fiches/2026_gencay_evaluation-honnete.md), évaluation honnête (arXiv) | agent | NP-10, budget |
| [Dao et al. 2016](fiches/2016_dao_convexite-tendance.md), convexité de la tendance (arXiv) | agent | NP-16, NP-25 |
| [Chen 2026](fiches/2026_chen_reprises.md), contractions et reprises (arXiv) | agent (partiel) | FAI-15, NP-23 |
| [Kaminski & Lo 2014](fiches/2014_kaminski_stop-loss.md), règles d'arrêt (JFM) | intégral (version SSRN 2007) | NP-28, NP-03 |
| [Pagan & Sossounov 2003](fiches/2003_pagan_marches-baissiers.md), marchés haussiers et baissiers (JAE) | **intégral** (PDF fourni par Victor, 21/12/2026) | NP-26, NP-41 |
| Maheu, McCurdy & Song 2010, *Components of bull and bear markets* (document de travail Toronto n°402 ; JBES 2012) : tableau 2, pics et creux US 1885–2010 (Bry-Boschan et Lunde-Timmermann) | intégral (version de travail) | NP-35 |
| Lo & MacKinlay 1988, *Stock market prices do not follow random walks* (RFS) : ratio de variance et z* | non lu en session (formule contrôlée par simulation dans NP-28) | NP-28 |
| Magdon-Ismail, Atiya, Pratap & Abu-Mostafa 2004, *On the maximum drawdown of a Brownian motion* (J. Appl. Prob.) : E[MDD] = (2σ²/μ) Q_p(μ²T/2σ²) | intégral (version de travail 2003) | NP-35 |
| [Girgin 2026](fiches/2026_girgin_baisses-lentes.md), baisses lentes et krachs rapides (SSRN) | résumé (**à lire par Victor**) | NP-61, NP-57 |
| [Lai 2026](fiches/2026_lai_cout-ciblage.md), coût du ciblage : occasions manquées et frais (SSRN) | résumé | NP-61 |
| [Imai 2026](fiches/2026_imai_levier-vol.md), levier géré par la volatilité à exposition moyenne égale (JIS) | résumé | NP-61, NP-52 |
| [Xu 2026](fiches/2026_xu_target-timing.md), « target timing » (JPM) | résumé | NP-61 |
| [Rickenberg 2019](fiches/2019_rickenberg_cible-cvar.md), cibler la VaR et la CVaR (SSRN) | intégral, en partie | NP-61 |
| [Dreyer & Hubrich 2019](fiches/2019_dreyer_queue-vol-geree.md), volatilité gérée et queues (JIS) | intégral, en partie | NP-61 |
| [Moreira & Muir 2017](fiches/2017_moreira_vol-geree.md), portefeuilles gérés par la volatilité (JF) | intégral (version de travail), en partie | NP-61, référence de production |
| [Liu, Tang & Zhou 2019](fiches/2019_liu_vol-timing.md), le ciblage marche-t-il vraiment ? (JPM) | résumé | référence de production |
| [Kim, Tse & Wald 2016](fiches/2016_kim_tsmom-vol.md), momentum et mise à l'échelle (JFM) | résumé | NP-16 |

## 2. Détection de régime

| Prio | Référence | Pourquoi | Pistes |
|---|---|---|---|
| ★★★ | Shu, Yu & Mulvey (2024), *Downside Risk Reduction Using Regime-Switching Signals: A Statistical Jump Model Approach*, J. Asset Management, arXiv 2402.05272 | Protocole hors échantillon avec coûts et délais ; base de E00 · **fiche faite** ([18/12/2026](fiches/2024_shu_jump-model.md)) | Toutes |
| ★★★ | Hamilton (1989), *A New Approach to the Economic Analysis of Nonstationary Time Series and the Business Cycle*, Econometrica (cité par 247 papiers du corpus) | Fondation ; filtre de Hamilton = filtré contre lissé | P1 |
| ★★★ | Ang & Timmermann (2012), *Regime Changes and Financial Markets*, Annual Review of Financial Economics | Synthèse | — |
| ★★ | Nystrup, Kolm & Lindström (2021), *Feature selection in jump models*, Expert Systems with Applications | Sparse jump model | P23 |
| ★★ | Aydınhan, Kolm, Mulvey & Shu (2024), *Identifying patterns in financial markets: extending the statistical jump model for regime identification*, Annals of Operations Research | Jump model continu (probabilités) | P4 |
| ★★ | Shu, Yu & Mulvey (2024), *Dynamic asset allocation with asset-specific regime forecasts*, arXiv 2406.09578 | Un détecteur par actif | P6 |
| ★★ | Guidolin (2011), *Markov Switching Models in Empirical Finance* (chapitre de synthèse) | État de l'art des modèles markoviens | — |
| ★★ | Kole & van Dijk (2016), *How to Identify and Forecast Bull and Bear Markets?*, J. Applied Econometrics | Règles contre modèles | E04 |
| ★★ | Maheu & McCurdy (2000), *Identifying Bull and Bear Markets in Stock Returns*, JBES | Classique | — |
| ★★ | Lunde & Timmermann (2004), *Duration Dependence in Stock Prices*, JBES | Durée des régimes | P11, E06 |
| ★★ | Horvath, Issa & Muguruza (2024), *Clustering market regimes using the Wasserstein distance*, J. Computational Finance, arXiv 2110.11848 | Clustering non paramétrique | P23 |
| ★ | Adams & MacKay (2007), *Bayesian Online Changepoint Detection*, arXiv 0710.3742 | BOCPD | P9 |
| ★ | Kritzman, Page & Turkington (2012), *Regime Shifts: Implications for Dynamic Strategies*, FAJ | Régimes et allocation, application pratique | — |
| ★ | Gidea & Katz, *Topological data analysis of financial time series: Landscapes of crashes*, Physica A, arXiv 1703.04385 | Piste exotique (TDA) | — |

## 3. Allocation sous régimes

| Prio | Référence | Pourquoi |
|---|---|---|
| ★★ | Ang & Bekaert (2002), *International Asset Allocation With Regime Shifts*, RFS (cit. loc. 92) | Corrélations en crise |
| ★★ | Ang & Bekaert (2004), *How Regimes Affect Asset Allocation*, FAJ (cit. loc. 42) | Version praticien |
| ★★ | Guidolin & Timmermann (2007), *Asset allocation under multivariate regime switching*, JEDC (cit. loc. 59) | Allocation multivariée |
| ★★ | Gârleanu & Pedersen (2013), *Dynamic Trading with Predictable Returns and Transaction Costs*, JF | Rebalancement partiel (P20) |
| ★ | Grossman & Zhou (1993), *Optimal Investment Strategies for Controlling Drawdowns*, Math. Finance | Contrôle du drawdown |
| ★ | DeMiguel, Garlappi & Uppal (2009), *Optimal Versus Naive Diversification*, RFS | 1/N est difficile à battre |

## 4. Stratégies

| Prio | Référence | Pourquoi | Pistes |
|---|---|---|---|
| ★★★ | Moskowitz, Ooi & Pedersen (2012), *Time Series Momentum*, JFE (cit. loc. 132, le plus repris du corpus) | Stratégie de tendance de référence | — |
| ★★★ | Moreira & Muir (2017), *Volatility-Managed Portfolios*, JF (cit. loc. 73) | Ciblage de volatilité | P16, P31 |
| ★★ | Cederburg, O'Doherty, Wang & Yan (2020), *On the performance of volatility-managed portfolios*, JFE (cit. loc. 32) | La critique hors échantillon | P16 |
| ★★ | Hurst, Ooi & Pedersen (2017), *A Century of Evidence on Trend-Following Investing*, JPM | Robustesse historique de la tendance | P18 |
| ★★ | Daniel & Moskowitz (2016), *Momentum crashes*, JFE | Quand la tendance casse | P18 |
| ★★ | Wood, Roberts & Zohren (2021), *Slow Momentum with Fast Reversion*, J. Financial Data Science | Détection de ruptures + momentum | P15 |
| ★★ | Lempérière et al. (2014), *Two centuries of trend following*, J. Investment Strategies | Tendance sur 200 ans | — |
| ★ | Gatev, Goetzmann & Rouwenhorst (2006), *Pairs Trading*, RFS ; Krauß (2016), *Statistical arbitrage pairs trading strategies: review and outlook*, J. Economic Surveys | Retour à la moyenne | — |
| ★ | He, Manela, Ross & von Wachter (2022), *Fundamentals of Perpetual Futures*, SSRN | Funding crypto | P17 |
| ★ | Novy-Marx & Velikov (2015/2016), *A Taxonomy of Anomalies and Their Trading Costs*, RFS | Les coûts tuent les stratégies actives | P13 |

## 5. Gouvernance du risque de modèle (ton terrain)

| Prio | Référence | Pourquoi |
|---|---|---|
| ★★ | Federal Reserve / OCC (2011), *SR 11-7 : Supervisory Guidance on Model Risk Management* | Cadre de référence de la validation de modèle |
| ★★ | BCE, *Guide to internal models* (TRIM) | Équivalent européen |
| ★ | Mitchell et al. (2019), *Model Cards for Model Reporting*, FAT* | Format de fiche de modèle |

## Ordre de lecture conseillé (sessions 2 à 4 du plan)

1. Shu, Yu & Mulvey 2024 (le protocole à imiter).
2. Zhang et al. 2026 + Fonseca 2026 (avant de toucher à P3).
3. Bailey & López de Prado 2014 (DSR), à appliquer au journal des essais.
4. Moreira & Muir 2017 + Cederburg et al. 2020 (avant E04).
5. Sullivan, Timmermann & White 1999 (avant E03).
6. Hamilton 1989, sections sur le filtre et le lissage (avant E01).

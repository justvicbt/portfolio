"""Thèmes de recherche, requêtes et réglages de la veille.

Chaque thème correspond à une couche du système (détecteur, stratégies, allocation, validation).
Modifier une requête change le corpus : le journal de veille (resultats/veille/journal.md)
garde la trace de chaque collecte avec sa date et ses requêtes.
"""
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
CACHE = RACINE / "data" / "cache"
RESULTATS = RACINE / "resultats" / "veille"

# Thème -> requêtes en anglais (la littérature l'est). Les requêtes arXiv cherchent dans
# le titre et le résumé ; celles d'OpenAlex couvrent aussi les revues (Hamilton 1989 n'est pas sur arXiv).
THEMES: dict[str, list[str]] = {
    "detecteur": [
        "market regime detection",
        "regime switching asset allocation",
        "hidden Markov model financial markets regimes",
        "statistical jump model regimes",
        "Markov switching stock returns",
        "change point detection financial time series",
        "clustering market regimes",
        "regime identification machine learning returns",
    ],
    "strategies": [
        "time series momentum",
        "trend following futures",
        "mean reversion trading strategy",
        "pairs trading cointegration",
        "volatility managed portfolios",
        "volatility targeting",
        "cryptocurrency funding rate basis carry",
        "cryptocurrency trading strategy regime",
    ],
    "allocation": [
        "dynamic asset allocation regime",
        "tactical asset allocation regime switching",
        "drawdown control portfolio",
    ],
    "validation": [
        "backtest overfitting",
        "deflated Sharpe ratio",
        "combinatorial purged cross validation",
        "transaction costs trading strategy turnover",
        "meta-labeling",
    ],
}

# Un papier est gardé s'il contient au moins un de ces mots dans le titre ou le résumé.
# Sans ce filtre, « regime » ramène de la science politique et « momentum » de la physique.
MOTS_FINANCE = (
    "market", "stock", "equity", "return", "portfolio", "asset", "trading", "trader",
    "volatility", "price", "financial", "finance", "futures", "bitcoin", "crypto",
    "investor", "investment", "sharpe", "backtest", "hedge", "index", "bond", "currency",
)

# Catégories arXiv retenues : finance quantitative + statistiques/ML appliqués.
CATEGORIES_ARXIV = ("q-fin.ST", "q-fin.PM", "q-fin.TR", "q-fin.CP", "q-fin.RM", "q-fin.GN",
                    "q-fin.MF", "stat.ML", "stat.AP", "econ.EM")

PAPIERS_PAR_REQUETE_OPENALEX = 100
PAPIERS_PAR_REQUETE_ARXIV = 100
ANNEE_MIN = 1980

# --- GitHub ---
# La recherche GitHub exige tous les mots dans le nom, la description ou le README :
# des requêtes courtes et des sujets (topic:) ramènent plus que des phrases.
REQUETES_GITHUB: dict[str, list[str]] = {
    "detecteur": [
        "market regime", "regime detection", "regime switching", "hidden markov trading",
        "hmm regime", "jump model", "topic:regime-detection", "topic:market-regime",
        "markov switching", "changepoint detection", "topic:hidden-markov-model",
    ],
    "strategies": [
        "time series momentum", "trend following", "mean reversion strategy",
        "pairs trading", "volatility targeting", "funding rate arbitrage", "statistical arbitrage",
    ],
    "moteurs": [
        "topic:backtesting", "backtesting engine", "topic:algorithmic-trading",
    ],
    "validation": [
        "backtest overfitting", "deflated sharpe", "purged cross validation", "walk forward optimization",
    ],
}
REPOS_PAR_REQUETE = 30
ETOILES_MIN = 10

# Dépôts cités dans le plan ou incontournables : récupérés quoi qu'en dise la recherche.
REPOS_REFERENCE = [
    "Yizhan-Oliver-Shu/jump-models", "hmmlearn/hmmlearn", "deepcharles/ruptures",
    "statsmodels/statsmodels", "polakowo/vectorbt", "nautechsystems/nautilus_trader",
    "mementum/backtrader", "stefan-jansen/zipline-reloaded", "ccxt/ccxt", "freqtrade/freqtrade",
    "QuantConnect/Lean", "hudson-and-thames/mlfinlab", "bashtage/arch", "kernc/backtesting.py",
    "stefan-jansen/machine-learning-for-trading", "esvhd/pypbo", "AI4Finance-Foundation/FinRL",
]

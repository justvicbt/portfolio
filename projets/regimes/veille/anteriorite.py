"""Recherche d'antériorité ciblée : pour chaque piste, existe-t-il déjà des papiers proches ?

    python -m veille.anteriorite

Écrit resultats/veille/anteriorite.csv et anteriorite.md. Pour chaque piste, on interroge
OpenAlex avec plusieurs formulations et on garde les 6 premiers résultats par pertinence.
Lecture : un résultat proche ne tue pas la piste, il dit quoi lire avant de commencer et
où la contribution doit se situer (réplication, extension, ou idée réellement neuve).
"""
import urllib.parse

import pandas as pd

from .config import RESULTATS
from .http import obtenir
from .papiers import CHAMPS, OPENALEX, est_finance, normaliser

REQUETES: dict[str, list[str]] = {
    "P1 lissage à retard fixe": [
        "fixed-lag smoothing regime switching trading",
        "fixed lag smoother hidden Markov model financial",
        "regime detection delay smoothed versus filtered probabilities portfolio",
    ],
    "P2 alignement des états": [
        "label switching hidden Markov model rolling estimation finance",
        "regime label consistency re-estimation walk-forward",
    ],
    "P3 test anti-anticipation": [
        "look-ahead bias backtest detection",
        "data leakage financial machine learning backtest",
    ],
    "P4 incertitude du détecteur et exposition": [
        "regime uncertainty position sizing entropy",
        "model uncertainty regime probabilities portfolio exposure",
    ],
    "P5 régimes de stratégies": [
        "strategy timing regime switching factor returns",
        "factor momentum regime",
        "timing trend following and mean reversion strategies regimes",
    ],
    "P6 détecteur sur panel de marchés": [
        "panel hidden Markov model multiple countries stock market regimes",
        "pooled regime switching model international equity markets",
    ],
    "P7 dépendance et corrélations comme variable de régime": [
        "absorption ratio systemic risk regimes",
        "correlation regimes asset allocation",
    ],
    "P8 options et VIX comme variables de régime": [
        "VIX term structure regime equity timing",
        "implied volatility regime detection",
    ],
    "P9 ruptures pour déclencher le réentraînement": [
        "change point detection model retraining concept drift finance",
        "Bayesian online changepoint detection trading",
    ],
    "P10 ensemble de détecteurs": [
        "ensemble regime detection models disagreement",
    ],
    "P11 semi-Markov et durée des régimes": [
        "hidden semi-Markov model stock returns duration",
        "duration dependent Markov switching bull bear",
    ],
    "P12 régimes multi-échelles": [
        "hierarchical hidden Markov model financial markets multiscale regimes",
    ],
    "P13 coûts de transaction dépendants du régime": [
        "transaction costs liquidity regimes crisis bid-ask spread",
    ],
    "P14 étiquettes économiques (meta-labeling)": [
        "meta-labeling financial machine learning",
        "triple barrier labeling",
    ],
    "P15 momentum à vitesse adaptative": [
        "slow momentum fast reversion changepoint",
        "momentum turning points trend following speed",
    ],
    "P16 ciblage de volatilité conditionnel": [
        "conditional volatility targeting regime",
        "volatility managed portfolios real time critique",
    ],
    "P17 portage crypto conditionnel": [
        "bitcoin futures basis funding rate carry returns",
        "cryptocurrency perpetual futures funding rate",
    ],
    "P18 crisis alpha": [
        "crisis alpha managed futures trend following",
    ],
    "P19 hystérésis et rebalancement optimal sous coûts": [
        "no-trade region transaction costs rebalancing",
        "optimal rebalancing band transaction costs",
    ],
    "P22 dérive de modèle et arrêt automatique": [
        "model risk monitoring drift detection trading strategies",
        "strategy decay out-of-sample performance alpha decay",
    ],
    "P23 banc d'essai de détecteurs de régime": [
        "benchmark comparison regime detection methods financial time series",
        "evaluation of regime switching models out-of-sample",
    ],
    "P24 biais d'anticipation dans la littérature des régimes": [
        "smoothed probabilities look-ahead regime switching trading strategy",
        "in-sample regime classification overstated performance",
    ],
    "P25 simulateur de régimes connus": [
        "synthetic financial time series regime switching simulation generative",
    ],
    "P28 test placebo par régimes aléatoires": [
        "permutation test trading strategy random entry",
        "bootstrap reality check data snooping",
    ],
}


def main() -> None:
    lignes = []
    for piste, requetes in REQUETES.items():
        vus = set()
        for q in requetes:
            params = {"search": q, "per-page": 15, "select": CHAMPS,
                      "filter": "type:article|preprint|review|book-chapter"}
            for o in obtenir(f"{OPENALEX}?{urllib.parse.urlencode(params)}", pause=0.2)["results"]:
                p = normaliser(o)
                if p["openalex"][0] in vus or not est_finance(p):
                    continue
                vus.add(p["openalex"][0])
                lignes.append({"piste": piste, "requete": q, "titre": p["titre"], "auteurs": p["auteurs"],
                               "annee": p["annee"], "citations": p["citations"], "source": p["source"],
                               "doi": p["doi"], "arxiv": p["arxiv"]})
                if sum(1 for l in lignes if l["requete"] == q) >= 6:
                    break
        print(f"{piste:55} {sum(1 for l in lignes if l['piste'] == piste):3}")
    df = pd.DataFrame(lignes)
    df.to_csv(RESULTATS / "anteriorite.csv", index=False)

    md = ["# Antériorité par piste (recherche OpenAlex ciblée)", "",
          "Généré par `python -m veille.anteriorite`. Six premiers résultats par formulation, après filtre "
          "finance. **À lire comme une liste de lecture, pas comme un verdict de nouveauté** : la recherche par "
          "mots-clés rate des travaux formulés autrement, et un titre proche ne fait pas la même chose.", ""]
    for piste, g in df.groupby("piste", sort=False):
        md += [f"## {piste}", "", "| Papier | Année | Cit. | Lien |", "|---|---|---|---|"]
        for r in g.sort_values("citations", ascending=False).to_dict("records"):
            lien = (f"[doi](https://doi.org/{r['doi']})" if r["doi"] else
                    f"[arXiv](https://arxiv.org/abs/{r['arxiv']})" if r["arxiv"] else "")
            aut = str(r["auteurs"]).split(",")[0]
            md.append(f"| {str(r['titre']).replace('|', '/')} — {aut} | {r['annee']} | {r['citations']} | {lien} |")
        md.append("")
    (RESULTATS / "anteriorite.md").write_text("\n".join(md), encoding="utf-8")


if __name__ == "__main__":
    main()

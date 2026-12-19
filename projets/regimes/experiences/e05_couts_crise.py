"""E05 — Coûts de crise : le ciblage de volatilité garde-t-il sa réduction de drawdown ?

Protocole : docs/protocoles/E05_couts_crise.md. Le lancement est REFUSÉ tant que le protocole porte
la mention « en attente de la validation » (règle : rien sur les données de test avant la validation).

Positions d'E09 sans modification (ciblage de volatilité, JM D+1), coût d'un changement exécuté le
jour s = 10 pb × |Δposition| × m(s), avec m(s) = 1 / 2 / 4 selon la volatilité sur 20 jours jusqu'à s − 1
comparée à ses centiles 75 et 95 d'entraînement. Plus un stress ×3 permanent.

    python -m experiences.e05_couts_crise
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from experiences.e00_anticipation import (COUT, DEBUT_TEST, DEBUT_TRAIN, FIN_TEST, FIN_TRAIN, SORTIE,
                                          ic_ecart_sharpe)
from experiences.e03_placebo import GRAINE, metriques, rendements
from experiences.e04_reference import BLOCS_SHARPE, appliquer, charger_prix, ic_ecart_drawdown, volatilite_20
from experiences.e09_replication import FIN_E09, JM, MARCHES, VOL, charger_marche, poids

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E05_couts_crise.md"
CENTILES = (0.75, 0.95)
BH = "0 · Buy & hold"
STRATEGIES = (VOL, JM)
MULTIPLE_PERMANENT = 3
SEUIL_RATIO = 0.5
MARCHES_REQUIS = 4
TOUS_MARCHES = ("NDX",) + MARCHES


def protocole_valide(texte: str) -> bool:
    return "en attente de la validation" not in texte


def multiplicateur(ret: pd.Series) -> pd.Series:
    """m(s) : 1, 2 ou 4 selon la volatilité sur 20 jours jusqu'à s − 1 (centiles 75 et 95 de l'entraînement)."""
    vol = volatilite_20(ret)
    s75, s95 = vol.loc[DEBUT_TRAIN:FIN_TRAIN].quantile(list(CENTILES))
    m = pd.Series(np.select([vol > s95, vol > s75], [4.0, 2.0], default=1.0), index=ret.index)
    return m.shift(1).fillna(1.0)   # coût d'une exécution en s : dernière clôture connue = s − 1


def soutient(reduction_cond: float, reduction_base: float) -> bool:
    """Le marché soutient H10 si la stratégie garde au moins la moitié de sa réduction de drawdown."""
    return reduction_base > 0 and reduction_cond / reduction_base >= SEUIL_RATIO


def verdict(soutiens: list[bool]) -> str:
    n = sum(soutiens)
    if n >= MARCHES_REQUIS:
        return "non réfutée"
    if len(soutiens) - n >= MARCHES_REQUIS:
        return "réfutée"
    return "non concluant"


def donnees_marche(code: str) -> tuple[pd.DataFrame, str]:
    return (charger_prix(), FIN_TEST) if code == "NDX" else (charger_marche(code), FIN_E09)


def garde_fou(code: str, series: dict, dates: pd.DatetimeIndex) -> None:
    """À 10 pb constants, on doit retrouver les chiffres publiés par E04 (Nasdaq-100) ou E09."""
    if code == "NDX":
        pub = pd.read_csv(SORTIE / "e04_reference.csv")
    else:
        pub = pd.read_csv(SORTIE / "e09_metriques.csv").query("marche == @code")
    pub = pub.query("cout_pb == 10").set_index("variante")
    for nom in (BH,) + STRATEGIES:
        m = metriques(series[(nom, "10 pb")][None, :], dates)
        for cle in ("drawdown_max", "sharpe"):
            assert abs(m[cle][0] - pub.loc[nom, cle]) < 1e-9, f"garde-fou {code} : {nom} {cle}"


def main() -> None:
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E05 non validé : lancement refusé (voir docs/protocoles/E05_couts_crise.md).")
    metr, ecarts, debut = [], [], time.time()
    for k, code in enumerate(TOUS_MARCHES, 1):
        prix, fin = donnees_marche(code)
        r = prix["ret"].loc[DEBUT_TEST:fin]
        ret, dates, ans = r.values, r.index, len(r) / 252
        m = multiplicateur(prix["ret"]).reindex(dates).to_numpy()
        w = poids(prix, fin)
        pos = {BH: np.ones(len(ret)), **{n: appliquer(w[n], r) for n in STRATEGIES}}
        couts = {"10 pb": np.full(len(ret), COUT), "conditionnel": COUT * m,
                 f"×{MULTIPLE_PERMANENT}": np.full(len(ret), COUT * MULTIPLE_PERMANENT)}
        series = {}
        for nom, p in pos.items():
            change = np.abs(np.diff(p, prepend=0.0))
            for regime, c in couts.items():
                rr = rendements(p, ret, c)[0]
                series[(nom, regime)] = rr
                met = {cle: float(v[0]) for cle, v in metriques(rr[None, :], dates).items()}
                paye = change * c
                metr.append({"marche": code, "variante": nom, "couts": regime, **met,
                             "cout_annuel": paye.sum() / ans,
                             "part_cout_m4": paye[m == 4].sum() / paye.sum() if paye.sum() else 0.0})
        garde_fou(code, series, dates)
        dd = {cle: metriques(v[None, :], dates)["drawdown_max"][0] for cle, v in series.items()}
        for nom in STRATEGIES:
            base = dd[(nom, "10 pb")] - dd[(BH, "10 pb")]
            for regime in list(couts)[1:]:
                r1, r2 = series[(nom, regime)], series[(BH, regime)]
                red = dd[(nom, regime)] - dd[(BH, regime)]
                l = {"marche": code, "variante": nom, "couts": regime, "reduction_10pb": base,
                     "reduction": red, "ratio": red / base if base else np.nan, "soutient": soutient(red, base)}
                l["ecart_dd"], l["dd_ic_bas"], l["dd_ic_haut"] = ic_ecart_drawdown(r1, r2)
                for bloc in BLOCS_SHARPE:
                    s = ic_ecart_sharpe(pd.Series(r1), pd.Series(r2), bloc=bloc, graine=GRAINE)
                    l["ecart_sharpe"], l[f"sh_ic_bas_{bloc}"], l[f"sh_ic_haut_{bloc}"] = s
                ecarts.append(l)
        eta = (time.time() - debut) / k * (len(TOUS_MARCHES) - k)
        print(f"{k}/{len(TOUS_MARCHES)} marchés faits ({code}), reste ~{eta:.0f} s", flush=True)
    pd.DataFrame(metr).to_csv(SORTIE / "e05_metriques.csv", index=False)
    ecarts = pd.DataFrame(ecarts)
    ecarts.to_csv(SORTIE / "e05_ecarts.csv", index=False)
    decider(ecarts)


def decider(ecarts: pd.DataFrame) -> None:
    lignes = []
    for (nom, regime), g in ecarts.groupby(["variante", "couts"], sort=False):
        v = verdict(list(g["soutient"]))
        principal = nom == VOL and regime == "conditionnel"
        lignes.append({"variante": nom, "couts": regime, "marches_soutiennent": int(g["soutient"].sum()),
                       "verdict": v, "principal": principal})
        print(f"{'PRINCIPAL ' if principal else ''}{nom}, coûts {regime} : ratios "
              f"{dict(zip(g['marche'], g['ratio'].round(2)))} → H10 {v}")
    pd.DataFrame(lignes).to_csv(SORTIE / "e05_verdicts.csv", index=False)


if __name__ == "__main__":
    main()

"""Figures du papier, en français et en anglais, régénérées depuis les CSV de résultats.

    python -m papier.figures

Aucune nouvelle évaluation : les figures lisent les résultats publiés, sauf la figure 6 qui retrace les courbes
de valeur de variantes déjà évaluées (E09/E13, S&P 500 en rendement total), sans rien choisir sur le test.
"""
from pathlib import Path

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from experiences.e00_anticipation import SORTIE

DOSSIER = Path(__file__).resolve().parent / "figures"
NOMS = {"NDX": "Nasdaq-100", "SPX": "S&P 500", "DAX": "DAX", "N225": "Nikkei 225", "FTSE": "FTSE 100",
        "HSI": "Hang Seng", "TSX": "S&P/TSX", "SMI": "SMI"}
T = {
    "fr": {"biais_x": "Gain de Sharpe dû au décodage d'un bloc (IC 95 %)", "biais_t": "Biais d'anticipation du jump model",
           "ecart_x": "Écart de drawdown maximal (points, IC 95 %)", "ecart_t": "Le détecteur contre le ciblage de volatilité",
           "jm": "JM D+1 − ciblage", "jmvol": "JM × ciblage − ciblage", "mde": "effet minimal détectable",
           "placebo_y": "Part des placebos battus", "cdar": "CDaR 95 % (principale)", "ddmax": "Drawdown maximal",
           "seuil": "seuil de 95 %", "placebo_t": "Le ciblage de volatilité contre ses placebos (E12)",
           "e05_y": "Part de la réduction de drawdown gardée", "e05_t": "Coûts de crise (E05)",
           "cond": "coût de crise ×1/2/4", "x3": "×3 permanent", "e08_x": "Fuites trouvées sur 20 graines",
           "durcie": "outil durci", "minimale": "troncature naïve (30 dates)", "e08_t": "Détection des fuites connues (E08)",
           "valeur": "Valeur (base 100, échelle log.)", "bh": "Buy & hold", "vol": "Ciblage de volatilité", "jmd": "JM D+1",
           "courbe_t": "S&P 500 en rendement total, cash rémunéré, 10 pb (E13)"},
    "en": {"biais_x": "Sharpe gain from block decoding (95% CI)", "biais_t": "Look-ahead bias of the jump model",
           "ecart_x": "Maximum drawdown difference (points, 95% CI)", "ecart_t": "Detector versus volatility targeting",
           "jm": "JM D+1 − targeting", "jmvol": "JM × targeting − targeting", "mde": "minimum detectable effect",
           "placebo_y": "Share of placebos beaten", "cdar": "CDaR 95% (primary)", "ddmax": "Maximum drawdown",
           "seuil": "95% threshold", "placebo_t": "Volatility targeting against its placebos (E12)",
           "e05_y": "Share of the drawdown reduction kept", "e05_t": "Crisis costs (E05)",
           "cond": "crisis cost ×1/2/4", "x3": "permanent ×3", "e08_x": "Leaks found out of 20 seeds",
           "durcie": "hardened tool", "minimale": "naive truncation (30 dates)", "e08_t": "Detection of known leaks (E08)",
           "valeur": "Value (base 100, log scale)", "bh": "Buy & hold", "vol": "Volatility targeting", "jmd": "JM D+1",
           "courbe_t": "S&P 500 total return, cash earning T-bill, 10 bp (E13)"},
}
CAS_EN = {1: "E00 A: HMM fitted and decoded on full series", 2: "E00 B: Viterbi on the test set",
          3: "E00 B': forward-backward smoothing", 4: "JM predict() on the test set", 5: "Normalisation on full series",
          6: "Feature shifted by −1 day", 7: "Backfill over gaps", 8: "Centred moving average",
          9: "M1: leak on last business day of quarter", 10: "M2: rare threshold on future returns"}


def style() -> None:
    plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "figure.dpi": 150, "savefig.bbox": "tight"})


def fig_biais(t: dict, chemin: Path) -> None:
    e00 = pd.read_csv(SORTIE / "e00_ecarts_sharpe.csv")
    l = e00[e00.variante.str.startswith("JM B")].iloc[0]
    lignes = [("NDX", l.ecart_sharpe, l.ic95_bas, l.ic95_haut)]
    e09 = pd.read_csv(SORTIE / "e09_ecarts.csv").query("cout_pb == 10 and variante == 'B · JM predict() sur le test'")
    lignes += [(r.marche, r.ecart_sharpe, r.sh_ic_bas_20, r.sh_ic_haut_20) for r in e09.itertuples()]
    fig, ax = plt.subplots(figsize=(4.6, 2.4))
    for i, (m, e, b, h) in enumerate(lignes):
        ax.errorbar(e, i, xerr=[[e - b], [h - e]], fmt="o", color="#1f4e79", capsize=3)
    ax.axvline(0, color="grey", lw=0.8)
    ax.set_yticks(range(len(lignes)), [NOMS[m] for m, *_ in lignes])
    ax.invert_yaxis()
    ax.set_xlabel(t["biais_x"])
    ax.set_title(t["biais_t"], fontsize=9)
    fig.savefig(chemin, metadata={"CreationDate": None})
    plt.close(fig)


def fig_ecarts(t: dict, chemin: Path) -> None:
    mde = pd.read_csv(SORTIE / "mde_a_posteriori.csv")
    jm = mde[mde.comparaison.str.startswith("4 · JM")]
    jv = mde[mde.comparaison.str.startswith("7 · JM")]
    e4 = pd.read_csv(SORTIE / "e04_ecarts.csv").assign(marche="NDX")
    e9 = pd.read_csv(SORTIE / "e09_ecarts.csv")
    e10 = pd.read_csv(SORTIE / "e10_ecarts.csv")
    base = pd.concat([e4, e9]).query("cout_pb == 10 and variante == '4 · JM D+1' and reference == '3 · Ciblage de volatilité'")
    base = pd.concat([base, e10.query("cout_pb == 10 and variante == '4 · JM D+1' and groupe == 'nouveau'")])
    jv_ic = e10.query("cout_pb == 10 and variante == '7 · JM × ciblage de volatilité'")
    ordre = list(NOMS)
    fig, ax = plt.subplots(figsize=(4.8, 3.0))
    for k, (d, coul, dec, lab) in enumerate(((base, "#1f4e79", -0.15, t["jm"]), (jv_ic, "#c0504d", 0.15, t["jmvol"]))):
        for j, r in enumerate(d.set_index("marche").reindex(ordre).itertuples()):
            if pd.isna(r.ecart_dd):
                continue
            ax.errorbar(100 * r.ecart_dd, j + dec, xerr=[[100 * (r.ecart_dd - r.dd_ic_bas)], [100 * (r.dd_ic_haut - r.ecart_dd)]],
                        fmt="o", color=coul, capsize=2, ms=4, label=lab if j == 0 else None)
    for j, m in enumerate(ordre):
        v = jv.set_index("marche").get("mde_dd_pt", pd.Series()).get(m, np.nan)
        if not np.isnan(v):
            ax.plot([v], [j + 0.15], marker="|", color="#c0504d", ms=9, alpha=0.6, label=t["mde"] if j == 0 else None)
    ax.axvline(0, color="grey", lw=0.8)
    ax.set_yticks(range(len(ordre)), [NOMS[m] for m in ordre])
    ax.invert_yaxis()
    ax.set_xlabel(t["ecart_x"])
    ax.set_title(t["ecart_t"], fontsize=9)
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.18), ncol=3)
    fig.savefig(chemin, metadata={"CreationDate": None})
    plt.close(fig)


def fig_placebo(t: dict, chemin: Path) -> None:
    r = pd.read_csv(SORTIE / "e12_rangs.csv").set_index("marche").reindex(list(NOMS))
    x = np.arange(len(r))
    fig, ax = plt.subplots(figsize=(4.8, 2.4))
    ax.bar(x - 0.2, 100 * r.part_battue, 0.4, color="#1f4e79", label=t["cdar"])
    ax.bar(x + 0.2, 100 * r.part_battue_dd_max, 0.4, color="#9dc3e6", label=t["ddmax"])
    ax.axhline(95, color="#c0504d", ls="--", lw=0.9, label=t["seuil"])
    ax.set_xticks(x, [NOMS[m] for m in r.index], rotation=30, ha="right")
    ax.set_ylabel(t["placebo_y"] + " (%)")
    ax.set_ylim(0, 105)
    ax.set_title(t["placebo_t"], fontsize=9)
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.32), ncol=3)
    fig.savefig(chemin, metadata={"CreationDate": None})
    plt.close(fig)


def fig_couts(t: dict, chemin: Path) -> None:
    e = pd.read_csv(SORTIE / "e05_ecarts.csv").query("variante == '3 · Ciblage de volatilité'")
    marches = list(dict.fromkeys(e.marche))
    x = np.arange(len(marches))
    fig, ax = plt.subplots(figsize=(4.4, 2.2))
    for k, (cout, coul, lab) in enumerate((("conditionnel", "#1f4e79", t["cond"]), ("×3", "#9dc3e6", t["x3"]))):
        v = e[e.couts == cout].set_index("marche").reindex(marches).ratio
        ax.bar(x + (k - 0.5) * 0.4, v, 0.4, color=coul, label=lab)
    ax.axhline(0.5, color="#c0504d", ls="--", lw=0.9)
    ax.set_xticks(x, [NOMS[m] for m in marches], rotation=30, ha="right")
    ax.set_ylabel(t["e05_y"])
    ax.set_ylim(0, 1.05)
    ax.set_title(t["e05_t"], fontsize=9)
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.38), ncol=2)
    fig.savefig(chemin, metadata={"CreationDate": None})
    plt.close(fig)


def fig_outil(t: dict, chemin: Path, langue: str) -> None:
    c = pd.read_csv(SORTIE / "e08_corpus.csv").query("fuite_attendue == True")
    n = c.groupby(["cas", "libelle", "version"]).fuite_vue.sum().unstack("version").reset_index().sort_values("cas")
    noms = [CAS_EN[k] if langue == "en" else lib for k, lib in zip(n.cas, n.libelle)]
    y = np.arange(len(n))
    fig, ax = plt.subplots(figsize=(4.8, 3.0))
    ax.barh(y - 0.2, n.durcie, 0.4, color="#1f4e79", label=t["durcie"])
    ax.barh(y + 0.2, n.minimale, 0.4, color="#9dc3e6", label=t["minimale"])
    ax.set_yticks(y, noms, fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel(t["e08_x"])
    ax.set_xlim(0, 21)
    ax.set_title(t["e08_t"], fontsize=9)
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.3, -0.18), ncol=2)
    fig.savefig(chemin, metadata={"CreationDate": None})
    plt.close(fig)


def series_spx_tr() -> dict[str, pd.Series]:
    """Variantes déjà évaluées (E09/E13), retracées pour la figure : aucune sélection sur le test."""
    from experiences.e04_reference import appliquer
    from experiences.e09_replication import FIN_E09, JM, VOL, charger_marche, poids
    from experiences.e13_rendement_total import cash_aligne, charger_rf, rendement_actif, rendements_avec_cash
    prix = charger_marche("SPX")
    r = prix["ret"].loc["2008-01-01":FIN_E09]
    w = poids(prix, FIN_E09)
    actif = rendement_actif("SPX", r.index, prix["ret"]).values
    cash = cash_aligne(charger_rf(), r.index)[0].values
    pos = {"bh": np.ones(len(r)), "vol": appliquer(w[VOL], r), "jmd": appliquer(w[JM], r)}
    return {k: pd.Series(100 * np.cumprod(1 + rendements_avec_cash(p, actif, cash)[0]), index=r.index) for k, p in pos.items()}


def fig_courbes(t: dict, chemin: Path, series: dict) -> None:
    fig, ax = plt.subplots(figsize=(4.8, 2.6))
    for k, coul in (("bh", "grey"), ("vol", "#1f4e79"), ("jmd", "#c0504d")):
        ax.plot(series[k].index, series[k].values, color=coul, lw=1, label=t[k])
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_yticks([50, 100, 200, 400, 800])
    ax.set_ylabel(t["valeur"])
    ax.set_title(t["courbe_t"], fontsize=9)
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    fig.savefig(chemin, metadata={"CreationDate": None})
    plt.close(fig)


def main() -> None:
    style()
    series = series_spx_tr()
    for langue, t in T.items():
        d = DOSSIER / langue
        d.mkdir(parents=True, exist_ok=True)
        fig_biais(t, d / "biais.pdf")
        fig_outil(t, d / "outil.pdf", langue)
        fig_ecarts(t, d / "ecarts.pdf")
        fig_couts(t, d / "couts.pdf")
        fig_placebo(t, d / "placebo.pdf")
        fig_courbes(t, d / "courbes.pdf", series)
        print(f"figures {langue} : {sorted(p.name for p in d.glob('*.pdf'))}")


if __name__ == "__main__":
    main()

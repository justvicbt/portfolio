"""Graphiques PNG (docs/strategie/ par défaut) ; palette testée pour les daltoniens, chaque point porte aussi une étiquette."""
from .config import DOCS_DIR

from paddock.socle.couleurs import (AXIS, COULEUR_GOMME, GRID, INK, INK_2, MARQUEUR_GOMME, MUTED,  # noqa: F401
                                    SERIES, SURFACE)
from paddock.socle.style import noter, plt, titrer, virgules  # noqa: E402  (style commun des figures)
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

COMPOUND_COLOR = {c: COULEUR_GOMME[c] for c in ("SOFT", "MEDIUM", "HARD")}
COMPOUND_LABEL = {"SOFT": "Tendre", "MEDIUM": "Medium", "HARD": "Dur"}
CIRCUIT_LABEL = {"Sakhir": "Bahreïn", "Catalunya": "Espagne", "Hungaroring": "Hongrie", "Monza": "Italie (Monza)"}


def fr(x: float, nd: int) -> str:
    """Nombre à la française : virgule décimale."""
    return f"{x:.{nd}f}".replace(".", ",")


def _save(fig, name: str, dossier=DOCS_DIR) -> str:
    dossier.mkdir(parents=True, exist_ok=True)
    path = dossier / name
    virgules(fig)
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return str(path)


def _ordre(circuits) -> list[str]:
    """Les circuits publiés dans leur ordre habituel, puis les autres dans l'ordre reçu."""
    vus = list(dict.fromkeys(circuits))
    return [c for c in CIRCUIT_LABEL if c in vus] + [c for c in vus if c not in CIRCUIT_LABEL]


def degradation_chart(table: pd.DataFrame, saison: int = 2025, dossier=DOCS_DIR) -> str:
    table = table[table["model"] == "A"]
    circuits = _ordre(table["circuit"])
    fig, ax = plt.subplots(figsize=(8, 4.6))
    dodge = {"SOFT": -0.22, "MEDIUM": 0.0, "HARD": 0.22}
    for row in table.itertuples():
        y = circuits.index(row.circuit) + dodge[row.compound]
        color = COMPOUND_COLOR[row.compound]
        ax.plot([row.slope_ci_low, row.slope_ci_high], [y, y], color=color, lw=2, solid_capstyle="round")
        ax.plot(row.slope_s_per_lap, y, MARQUEUR_GOMME[row.compound], ms=8, color=color, mec=SURFACE, mew=2)
        ax.annotate(f"{COMPOUND_LABEL[row.compound]}  {fr(row.slope_s_per_lap, 3)}", (row.slope_ci_high, y),
                    xytext=(6, 0), textcoords="offset points", va="center", fontsize=8.5, color=INK_2)
    ax.set_yticks(range(len(circuits)), [CIRCUIT_LABEL.get(c, c) for c in circuits])
    ax.invert_yaxis()
    ax.axvline(0, color=AXIS, lw=1)
    ax.set_xlim(min(-0.01, table["slope_ci_low"].min() - 0.01), max(0.19, table["slope_ci_high"].max() + 0.05))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Secondes perdues par tour d'âge du pneu (corrigé du carburant)")
    handles = [plt.Line2D([], [], marker=MARQUEUR_GOMME[c], ls="", ms=8, color=COMPOUND_COLOR[c],
                          label=COMPOUND_LABEL[c]) for c in COMPOUND_COLOR]
    # Figure publiée : légende en bas à droite ; sur d'autres courses, matplotlib cherche une place libre.
    ax.legend(handles=handles, loc="lower right" if circuits == list(CIRCUIT_LABEL) else "best", frameon=False, ncol=3)
    fig.tight_layout()
    titrer(fig, "Dégradation des pneus par course", f"Grands Prix {saison}, tours propres, carburant corrigé (modèle A)")
    noter(fig, "Point : estimation OLS (effet fixe pilote). Trait : intervalle de confiance à 95 %, "
          "erreurs clusterisées par relais.\nSource : OpenF1, tours propres uniquement.", -0.02)
    return _save(fig, "degradation.png", dossier)


def strategy_chart(comparisons: list, pit_loss: pd.DataFrame, dossier=DOCS_DIR) -> str:
    circuits = _ordre(c.circuit for c in comparisons)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    offsets = {"A": -0.13, "B": 0.13}
    colors = {"A": SERIES[0], "B": SERIES[1]}
    labels = {"A": "Seuil, modèle A (carburant fixé)", "B": "Seuil, modèle B (tendance estimée)"}
    for comp in comparisons:
        y = circuits.index(comp.circuit) + offsets[comp.model]
        lo, hi = np.percentile(comp.breakeven_draws, [5, 95])
        ax.plot([lo, hi], [y, y], color=colors[comp.model], lw=2, solid_capstyle="round")
        ax.plot(comp.breakeven_s, y, "o", ms=8, color=colors[comp.model], mec=SURFACE, mew=2)
    loss = pit_loss.set_index("circuit")["median_pit_loss_s"]
    for c in circuits:
        y = circuits.index(c)
        ax.plot(loss[c], y, marker="D", ms=8, color=INK, mec=SURFACE, mew=1.5, ls="")
        ax.annotate(f"{fr(loss[c], 1)} s", (loss[c], y), xytext=(-9, 0), textcoords="offset points",
                    ha="right", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(range(len(circuits)), [CIRCUIT_LABEL.get(c, c) for c in circuits])
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, max(45, max(np.percentile(c.breakeven_draws, 95) for c in comparisons) + 3, loss.max() + 3))
    ax.set_xlabel("Secondes")
    handles = [plt.Line2D([], [], marker="o", ls="-", lw=2, ms=8, color=colors[m], label=labels[m]) for m in "AB"]
    handles.append(plt.Line2D([], [], marker="D", ls="", ms=8, color=INK, label="Perte aux stands mesurée (médiane)"))
    leg = ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.15), frameon=False, ncol=2,
                    fontsize=8.5)
    fig.tight_layout()
    titrer(fig, "Quand un 2e arrêt est-il rentable ?",
           "Seuil de perte aux stands au-delà duquel 1 arrêt reste plus rapide que 2")
    noter(fig, "Seuil = temps gagné par des pneus plus frais avec 2 arrêts. Si le seuil dépasse la perte "
          "aux stands, 2 arrêts sont plus rapides.\nTrait : intervalle à 90 % (2 000 tirages Monte Carlo).", sous=leg)
    return _save(fig, "strategy.png", dossier)


def telemetry_chart(tel: pd.DataFrame, circuit: str, drivers: tuple[str, str], lap_info: dict, saison: int = 2025,
                    dossier=DOCS_DIR, couleurs: dict | None = None) -> str:
    """couleurs : (couleur, trait) par pilote, celles des écuries (socle.couleurs) ; sinon la palette par défaut."""
    couleurs = couleurs or {d: (SERIES[i], "solid") for i, d in enumerate(drivers)}
    fig, axes = plt.subplots(3, 1, figsize=(9, 6.2), sharex=True, gridspec_kw={"height_ratios": [3, 1.6, 0.8]})
    for i, drv in enumerate(drivers):
        d = tel[tel["acronym"] == drv]
        color, ls = couleurs[drv][0], {"solid": "-", "dot": ":"}[couleurs[drv][1]]
        axes[0].plot(d["distance_m"], d["speed_kmh"], color=color, lw=1.6, ls=ls, label=f"{drv}, {lap_info[drv]}")
        axes[1].plot(d["distance_m"], d["throttle_pct"], color=color, lw=1.4, ls=ls)
        axes[2].fill_between(d["distance_m"], i, i + 0.8 * d["brake_on"], step="post", color=color, lw=0)
    first = tel[tel["acronym"] == drivers[0]]
    for s in (2, 3):
        x = first.loc[first["sector"] == s, "distance_m"].min()
        for ax in axes:
            ax.axvline(x, color=AXIS, lw=1, ls=":")
        axes[0].annotate(f"S{s}", (x, 1), xycoords=("data", "axes fraction"), xytext=(3, -12),
                         textcoords="offset points", fontsize=8, color=MUTED)
    axes[0].set_ylabel("Vitesse (km/h)")
    axes[1].set_ylabel("Accélérateur (%)")
    axes[2].set_yticks([0.4, 1.4], list(drivers))
    axes[2].set_ylabel("Frein")
    axes[2].grid(False)
    axes[2].set_xlabel("Distance depuis la ligne (m, intégrée depuis la vitesse)")
    axes[0].legend(loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=9, ncol=2)
    fig.tight_layout()
    titrer(fig, f"Tour le plus rapide : {drivers[0]} contre {drivers[1]}",
           f"{CIRCUIT_LABEL.get(circuit, circuit)} {saison}, vitesse, accélérateur et frein le long du tour",
           1.0 + 0.45 / fig.get_figheight())
    noter(fig, "Source : OpenF1, ~3,7 mesures par seconde. Les pics très courts (freinages) peuvent "
          "être lissés ou manqués.")
    return _save(fig, "telemetry.png", dossier)

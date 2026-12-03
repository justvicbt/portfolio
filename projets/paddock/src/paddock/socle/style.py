"""Style commun des figures matplotlib : fond, grille, titre en gras et sous-titre gris, note de bas de page."""
from . import config  # noqa: F401  (place le cache de polices matplotlib dans data/, avant d'importer matplotlib)

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import ScalarFormatter  # noqa: E402

from .couleurs import AXIS, GRID, INK, INK_2, MUTED, SURFACE  # noqa: E402

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK_2, "xtick.color": MUTED, "ytick.color": MUTED,
    "text.color": INK, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "font.size": 10,
    "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
})


class _Virgule(ScalarFormatter):
    def __call__(self, x, pos=None):
        return super().__call__(x, pos).replace(".", ",")


def virgules(fig) -> None:
    """Virgule décimale sur les axes laissés au format par défaut (les autres ont déjà le leur)."""
    for ax in fig.axes:
        for axe in (ax.xaxis, ax.yaxis):
            if type(axe.get_major_formatter()) is ScalarFormatter:
                axe.set_major_formatter(_Virgule())


def titrer(fig, titre: str, sous_titre: str = "", y: float | None = None) -> None:
    """Titre en gras et sous-titre gris, alignés à gauche au-dessus de la figure (après tight_layout)."""
    y = 1.0 + 0.35 / fig.get_figheight() if y is None else y
    fig.text(0.01, y, titre, ha="left", va="bottom", fontsize=12.5, fontweight="bold")
    if sous_titre:
        fig.text(0.01, y - 0.005, sous_titre, ha="left", va="top", fontsize=9.5, color=INK_2)


def noter(fig, texte: str, y: float = -0.01, sous=None) -> None:
    """Note de bas de page (méthode, source), en petit et en gris ; avec sous=artiste (une légende), juste en dessous."""
    if sous is not None:
        fig.canvas.draw()
        y = sous.get_window_extent().transformed(fig.transFigure.inverted()).y0 - 0.02
    fig.text(0.01, y, texte, ha="left", va="top", fontsize=8, color=MUTED)

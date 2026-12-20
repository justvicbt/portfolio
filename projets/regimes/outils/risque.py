"""Mesures de risque qui utilisent plusieurs épisodes, pas seulement le pire (revue critique FAI-01, NP-04).

Convention du projet : les pertes sont NÉGATIVES (comme `e04_reference.drawdown_max`), pour qu'un écart
r1 − r2 positif veuille toujours dire « r1 perd moins ». Les fonctions acceptent un vecteur de rendements
(T,) ou une matrice (n, T) (une ligne par chemin, pour le bootstrap) et calculent sur le dernier axe.

- `drawdowns`      : série des drawdowns (valeur / plus haut atteint − 1), le départ compte comme un plus haut.
- `cdar`           : Conditional Drawdown at Risk, moyenne des k pires drawdowns journaliers,
                     k = ⌈(1 − α)·T⌉ (Chekhlov, Uryasev et Zabarankin 2005). α → 1 : drawdown maximal.
- `ced`            : Conditional Expected Drawdown (Goldberg et Mahmoud 2016) : moyenne de queue des drawdowns
                     MAXIMAUX sur des fenêtres glissantes de `horizon` jours.
- `ulcer`          : racine de la moyenne des drawdowns au carré (Martin 1987), positive.
- `duree_sous_eau` : plus longue période (en jours) passée sous un plus haut.
- `cvar`           : moyenne des k pires rendements journaliers, k = ⌈(1 − α)·T⌉.
"""
import numpy as np


def _k(T: int, alpha: float) -> int:
    return max(1, int(np.ceil((1 - alpha) * T - 1e-12)))


def drawdowns(r) -> np.ndarray:
    v = np.cumprod(1 + np.atleast_2d(np.asarray(r, dtype=float)), axis=-1)
    pic = np.maximum.accumulate(np.maximum(v, 1.0), axis=-1)
    dd = v / pic - 1
    return dd[0] if np.ndim(r) == 1 else dd


def cdar(r, alpha: float = 0.95):
    dd = np.atleast_2d(drawdowns(r))
    k = _k(dd.shape[-1], alpha)
    pires = np.sort(dd, axis=-1)[..., :k]
    out = pires.mean(axis=-1)
    return float(out[0]) if np.ndim(r) == 1 else out


def ced(r, alpha: float = 0.95, horizon: int = 250) -> float:
    r = np.asarray(r, dtype=float)
    if len(r) < horizon:
        raise ValueError("série plus courte que l'horizon")
    fenetres = np.lib.stride_tricks.sliding_window_view(r, horizon)
    maxi = drawdowns(fenetres).min(axis=-1)              # drawdown maximal de chaque fenêtre
    k = _k(len(maxi), alpha)
    return float(np.sort(maxi)[:k].mean())


def ulcer(r):
    dd = np.atleast_2d(drawdowns(r))
    out = np.sqrt((dd ** 2).mean(axis=-1))
    return float(out[0]) if np.ndim(r) == 1 else out


def duree_sous_eau(r) -> int:
    sous = drawdowns(np.asarray(r, dtype=float)) < 0
    plus_long = courant = 0
    for s in sous:
        courant = courant + 1 if s else 0
        plus_long = max(plus_long, courant)
    return plus_long


def cvar(r, alpha: float = 0.95):
    x = np.atleast_2d(np.asarray(r, dtype=float))
    k = _k(x.shape[-1], alpha)
    out = np.sort(x, axis=-1)[..., :k].mean(axis=-1)
    return float(out[0]) if np.ndim(r) == 1 else out

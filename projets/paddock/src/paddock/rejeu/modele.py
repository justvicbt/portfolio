"""Modèle de pneus d'une course (modèle B du moteur de stratégie), sur les temps bruts : la tendance prend le carburant."""
import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd

from paddock.strategie.degradation import fit_race
from paddock.tableau.analysis import identifiable

from .course import NEUTRE, RATIO_LENT, Course

VOISINS = 4                  # tours de part et d'autre pour le rythme d'un tour d'entrée ou de sortie


@dataclass
class Modele:
    """Paramètres rangés [niveau par gomme, pente par gomme, tendance] ; la gomme de référence a un niveau nul, fixé."""
    gommes: list[str]
    m: np.ndarray
    covariance: np.ndarray
    estimes: list[int]           # indices réellement estimés, les seuls tirés
    bruit: float                 # écart-type d'un tour propre autour du modèle
    niveaux: dict[str, float]    # rythme de chaque pilote, pneu et tendance retirés
    ic_bas: np.ndarray           # borne basse à 95 % de chaque pente

    @property
    def pentes(self) -> np.ndarray:
        k = len(self.gommes)
        return self.m[k:2 * k]

    def ligne(self, gomme: str, age: float, tour: float) -> np.ndarray:
        """Régresseurs d'un tour ; NaN si la gomme n'a pas de pente estimée."""
        x = np.zeros(2 * len(self.gommes) + 1)
        if gomme not in self.gommes:
            return x * np.nan
        i = self.gommes.index(gomme)
        x[[i, len(self.gommes) + i, -1]] = 1, age, tour
        return x

    def tirer(self, normales: np.ndarray) -> np.ndarray:
        """Un jeu de paramètres par ligne de normales ; Cholesky sur les seuls paramètres estimés."""
        out = np.tile(self.m, (len(normales), 1))
        L = np.linalg.cholesky(self.covariance[np.ix_(self.estimes, self.estimes)])
        out[:, self.estimes] += normales @ L.T
        return out


def estimer(course: Course, sans: tuple[str, ...] = ()) -> Modele:
    """Modèle B, éventuellement sans les tours de certains pilotes. ValueError s'il n'est pas identifiable."""
    propres = course.propres[~course.propres["driver"].isin(sans)]
    if propres.empty:
        raise ValueError("aucun tour propre")
    with warnings.catch_warnings():      # le rang est vérifié juste après
        warnings.simplefilter("ignore")
        f = fit_race(propres, estimate_trend=True)
    if not identifiable(f):
        raise ValueError("régression non identifiable")
    noms = [f.offset_name(c) for c in f.compounds] + [f.slope_name(c) for c in f.compounds] + ["lap_number"]
    estimes = [i for i, n in enumerate(noms) if n]
    gardes = [noms[i] for i in estimes]
    m, V = np.zeros(len(noms)), np.zeros((len(noms),) * 2)
    m[estimes] = f.result.params[gardes]
    V[np.ix_(estimes, estimes)] = f.result.cov_params().loc[gardes, gardes]
    ic = f.result.conf_int()
    mod = Modele(f.compounds, m, V, estimes, float(np.sqrt(f.result.mse_resid)), {},
                 np.array([ic.loc[f.slope_name(c), 0] for c in f.compounds]))
    g = propres[propres["compound"].isin(f.compounds)]
    x = np.array([mod.ligne(*r) for r in zip(g["compound"], g["tyre_age"].astype(float), g["lap_number"])])
    mod.niveaux = (g["lap_time_s"] - x @ m).groupby(g["driver"]).mean().to_dict()
    return mod


def tours_normaux(course: Course) -> np.ndarray:
    """Tours courus au rythme de course : ni stands, ni neutralisation, ni premier tour."""
    ok = ~course.stands & ~np.isin(course.etat, (*NEUTRE, "VSC", "")) & np.isfinite(course.duree)
    ok[:2] = False
    return ok


def rythme_attendu(course: Course, mod: Modele) -> np.ndarray:
    """Rythme de chaque pilote à chaque tour d'après le modèle, tendance exclue [tour, pilote].

    Sans gomme estimée ou sans niveau, la médiane de ses tours voisins le remplace."""
    out = np.full_like(course.T, np.nan)
    k = len(mod.gommes)
    for i, c in enumerate(mod.gommes):
        out = np.where(course.gomme == c, mod.m[i] + mod.m[k + i] * course.age, out)
    out += np.array([mod.niveaux.get(d, np.nan) for d in course.pilotes])
    nu = np.where(tours_normaux(course), course.duree, np.nan) - mod.m[-1] * np.arange(len(out))[:, None]
    for n, j in zip(*np.nonzero(np.isnan(out) & np.isfinite(course.T))):
        v = nu[max(n - VOISINS, 0):n + VOISINS + 1, j]
        if np.isfinite(v).any():
            out[n, j] = np.nanmedian(v)
    return out


def tours_lents(course: Course) -> np.ndarray:
    """Tours trop lents pour un vrai duel (crevaison, sortie de piste) : le rival se laisse passer."""
    duree = pd.DataFrame(np.where(course.propre, course.duree, np.nan))
    return course.duree > RATIO_LENT * duree.median().fillna(np.nanmedian(duree)).to_numpy()

"""Version 2 du moteur : trois changements par rapport à moteur.py, décrits dans docs/rejeu/protocole_v2.md.

1. File derrière la safety car ou le drapeau rouge : les tours de retard comptent (file).
2. Incertitude sur la place et l'écart dans cette file (sigma_file), et tirages plus écartés sur les courses fragiles.
3. Pentes et niveaux de gomme ramenés vers ceux des autres courses, selon leur incertitude (ramener).

Tout le reste est celui de la version 1, qui ne change pas.
"""
from dataclasses import dataclass, replace

import numpy as np

from .course import Course
from .modele import Modele
from .moteur import ECART_FILE_S, Parametres, Pilote, Rates, Tirages, _cout_neutralise, central, rejouer, tirer, train

# Tour d'un retardataire autorisé à reprendre son tour, en tours verts : premier quartile de 226 tours de 2025 et 2026,
# les plus lents étant courus une fois la file rejointe.
ALLURE_LIBEREE = 1.03
FENETRES_MAX = 8
PARAMETRES = ["niveau_SOFT", "niveau_HARD", "pente_SOFT", "pente_MEDIUM", "pente_HARD"]


@dataclass
class ParametresV2(Parametres):
    sigma_file: float            # s : incertitude sur l'heure d'entrée dans la file, donc sur la place et l'écart
    largeur: float = 1.0         # facteur sur toutes les autres incertitudes ; plus de 1 sur une course fragile


@dataclass
class TiragesV2(Tirages):
    file: np.ndarray             # [tirage, fenêtre] : normales


@dataclass
class Apriori:
    """Moyenne et dispersion entre courses des niveaux (par rapport au medium) et des pentes de gomme."""
    moyenne: np.ndarray          # ordre de PARAMETRES
    dispersion: np.ndarray       # écart-type d'une course à l'autre

    def pour(self, mod: Modele) -> tuple[list[int], np.ndarray, np.ndarray]:
        """Paramètres de gomme estimés par la course, leur moyenne et leur covariance a priori."""
        k = len(mod.gommes)
        i = [i for i in mod.estimes if i < 2 * k]
        reference = next(g for n, g in enumerate(mod.gommes) if n not in i)
        A = np.zeros((2 * k, len(PARAMETRES)))
        for n, g in enumerate(mod.gommes):
            for gomme, signe in ((g, 1), (reference, -1)):
                if gomme != "MEDIUM":
                    A[n, PARAMETRES.index(f"niveau_{gomme}")] += signe
            A[k + n, PARAMETRES.index(f"pente_{g}")] = 1
        A = A[i]
        return i, A @ self.moyenne, A @ np.diag(self.dispersion ** 2) @ A.T


def ramener(mod: Modele, course: Course, apriori: Apriori) -> Modele:
    """Pentes et niveaux tirés vers les autres courses, d'autant plus qu'ils sont mal mesurés ici.

    La tendance de course n'a pas d'a priori : elle suit par sa covariance avec les pentes."""
    i, moyenne, dispersion = apriori.pour(mod)
    V = mod.covariance
    gain = V[:, i] @ np.linalg.inv(V[np.ix_(i, i)] + dispersion)
    m, cov = mod.m + gain @ (moyenne - mod.m[i]), V - gain @ V[i]
    g = course.propres[course.propres["compound"].isin(mod.gommes) & course.propres["driver"].isin(list(mod.niveaux))]
    x = np.array([mod.ligne(*r) for r in zip(g["compound"], g["tyre_age"].astype(float), g["lap_number"])])
    niveaux = (g["lap_time_s"] - x @ m).groupby(g["driver"]).mean().to_dict()
    return replace(mod, m=m, covariance=(cov + cov.T) / 2, niveaux=niveaux)


def central_v2(par: ParametresV2, n_rivaux: int, n_tours: int) -> TiragesV2:
    return TiragesV2(**vars(central(par, n_rivaux, n_tours)), file=np.zeros((1, FENETRES_MAX)))


def tirer_v2(par: ParametresV2, n_rivaux: int, n_tours: int, n: int, rng: np.random.Generator) -> TiragesV2:
    """Les tirages de la version 1, dans le même ordre, écartés de leur centre par largeur, puis celui de la file."""
    v1, f, perte = tirer(par, n_rivaux, n_tours, n, rng), par.largeur, np.median(par.pertes)
    return TiragesV2(m=par.modele.m + f * (v1.m - par.modele.m), pertes=perte + f * (v1.pertes - perte), aleas=f * v1.aleas,
                     duel=v1.duel, hasard=v1.hasard, bruit=f * v1.bruit, file=rng.standard_normal((n, FENETRES_MAX)))


def rejouer_v2(p: Pilote, par: ParametresV2, plan, tir: TiragesV2, forcer: bool = False) -> np.ndarray:
    return arriver_v2(p, par, plan, tir, forcer)[0]


def arriver_v2(p: Pilote, par: ParametresV2, plan, tir: TiragesV2, forcer: bool = False,
               rates: Rates | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Heures de passage [tirage, tour], et pénalités à ajouter au temps final de chaque tirage."""
    purge = Purges(p, par.part_entree, len(tir.m)) if p.penalites else None
    T = rejouer(p, par, plan, tir, forcer=forcer, file=file, purge=purge, rates=rates)
    return T, purge.dues @ purge.secondes if purge else np.zeros(len(tir.m))


class Purges:
    """Pénalités en temps du pilote rejoué, avec la règle de Course.purges appliquée aux heures de chaque tirage.

    Le vrai tour d'un arrêt gardé contient déjà la vraie purge : seul l'écart avec la purge rejouée s'ajoute."""

    def __init__(self, p: Pilote, part_entree: float, n_tir: int):
        self.p, self.parts = p, (part_entree, 1 - part_entree)
        self.heures, self.secondes = np.array(p.penalites, float).T
        self.dues = np.ones((n_tir, len(self.heures)), bool)
        self.faites: dict[int, np.ndarray] = {}              # tour d'entrée -> secondes purgées, par tirage

    def debut(self, premier: int) -> None:
        """Avant le tour où la course diverge, les purges sont celles de la vraie course."""
        for k, e in enumerate(self.p.course.purges(self.p.nom)):
            if e is not None and e < premier:
                self.dues[:, k] = False
        self.faites = {e: np.full(len(self.dues), self.p.purges.get(e, 0.0)) for e in self.p.entrees if e < premier}

    def purger(self, e: int, heure: np.ndarray) -> None:
        """Arrêt du tour e, fini à cette heure avant pénalité."""
        ici = self.dues & (heure[:, None] > self.heures) & (self.p.etat[e] != "RED")
        self.dues &= ~ici
        self.faites[e] = ici @ self.secondes

    def surcout(self, n: int, vsc: bool, gardes: set) -> np.ndarray:
        """Secondes à ajouter au tour n, d'entrée ou de sortie, hors file."""
        s = np.zeros(len(self.dues))
        for e, part in zip((n, n - 1), self.parts):
            if e in self.faites:
                s += part * self.faites[e]
            if e in self.p.purges and (vsc or e in gardes):   # sous VSC, on part toujours de son vrai tour
                s -= part * self.p.purges[e]
        return s


def file(p: Pilote, par: ParametresV2, tir: TiragesV2, a: int, fin: int, entree: np.ndarray, entrees: set, plan,
         purge: Purges | None = None, ajouts: dict[int, float] | None = None) -> np.ndarray:
    """Heures [tirage, tour a à fin] dans une fenêtre neutralisée ouverte au tour a, entrée à l'heure entree.

    Sur le site, le vrai plan suit le même calcul avec les mêmes tirages : seul l'écart entre les deux s'ajoute à la
    course réelle. Sans changement, il est nul, et la vraie heure reste exacte."""
    perte, k = float(np.median(par.pertes)), min(p.fenetres.index(next(f for f in p.fenetres if f[0] == a)), FENETRES_MAX - 1)
    garde = set() if p.coupe is not None else p.entrees
    pertes = {e: perte if e in garde else tir.pertes[:, train(plan, e) + 1] for e in sorted(entrees) if a - 1 <= e <= fin}
    if p.coupe is not None:
        return attendre(p, par, tir, k, a, fin, entree, pertes)
    reel = attendre(p, par, tir, k, a, fin, np.full(len(entree), p.T[a - 1]),
                    {e: perte for e in sorted(p.entrees) if a - 1 <= e <= fin}, p.purges)

    def heures(purges):
        en_plus = {e: purges.get(e, 0.0) + (ajouts or {}).get(e, 0.0) for e in pertes}     # arrêt raté compris
        return np.round(p.T[a:fin + 1] + (attendre(p, par, tir, k, a, fin, entree, pertes, en_plus) - reel), 6)
    if not purge:
        return heures({})
    # Un premier calcul avec les vraies purges des arrêts gardés dit à quelle heure finit chaque arrêt, donc ce qu'il purge.
    avant = {e: purge.faites.get(e, p.purges.get(e, 0.0)) for e in pertes}
    T = heures(avant)
    for e in pertes:
        if e not in purge.faites:
            purge.purger(e, T[:, e - a])
    apres = {e: purge.faites[e] for e in pertes if e in purge.faites}
    return T if all(np.all(apres[e] == avant[e]) for e in pertes) else heures(apres)


def attendre(p: Pilote, par: ParametresV2, tir: TiragesV2, k: int, a: int, fin: int, entree: np.ndarray,
             pertes: dict[int, float | np.ndarray], purges: dict[int, float | np.ndarray] | None = None) -> np.ndarray:
    """Heure attendue à chaque tour de la fenêtre, d'après les seuls rivaux ; pertes : tour d'entrée -> perte normale ;
    purges : tour d'entrée -> pénalité purgée, qui coûte toute sa durée même derrière la safety car."""
    n_tours, TT = p.course.n_tours, p.TT
    with np.errstate(invalid="ignore"):
        tete = np.array([np.nan if np.isnan(t).all() else np.nanmin(t) for t in TT])
    tour_vert = p.tour_vert

    def retard(t):           # tours de retard à l'entrée : passages de la tête avant l'heure t
        return (tete[a:, None] <= np.atleast_1d(t)).sum(axis=0)

    perte, mon_retard = float(np.median(par.pertes)), retard(entree)
    entree_rivaux, retard_rivaux = TT[a - 1], retard(TT[a - 1])
    out, avant = np.empty((len(entree), fin - a + 1)), entree
    for x in range(a, fin + 1):
        # Une voiture qui n'ira pas au bout du tour suivant abandonne : elle ne sert pas de repère.
        ici = np.isfinite(TT[x]) & np.isfinite(entree_rivaux) & (np.isfinite(TT[x + 1]) if x < n_tours else True)
        if not ici.any():
            out[:, x - a] = avant = avant + tour_vert
            continue
        v = entree_rivaux + perte * _cout_neutralise(p, par, a, x, p.changements)
        ordre = np.flatnonzero(ici)[np.argsort(v[ici])]
        v, tours, passages = v[ordre], retard_rivaux[ordre], np.sort(TT[x][ici])
        moi = entree + par.sigma_file * tir.file[:, k]
        for e, valeur in pertes.items():
            un = np.zeros((p.fin + 2, 1))
            un[e] = 1
            if e <= x:
                moi = moi + valeur * _cout_neutralise(p, par, a, x, un)[0]
        for e, s in (purges or {}).items():
            if a - 1 <= e <= x:
                moi = moi + s * (1 - par.part_entree if e < a else par.part_entree if e == x else 1.0)
        rang, m = np.searchsorted(v, moi), len(v)
        ia, ib = np.maximum(rang - 1, 0), np.minimum(rang, m - 1)
        resserre = _resserrement(v, passages, tours, mon_retard)
        derriere = passages[ia] + np.maximum(np.minimum(ECART_FILE_S, moi - v[ia]), resserre * (moi - v[ia]))
        devant = passages[ib] - np.maximum(np.minimum(ECART_FILE_S, v[ib] - moi), resserre * (v[ib] - moi))
        part = np.clip((moi - v[ia]) / np.maximum(v[ib] - v[ia], 1e-6), 0.02, 0.98)
        entre = passages[ia] + part * (passages[ib] - passages[ia])
        # Seule dans son tour : elle suit la tête avec son retard, puis roule à son allure une fois autorisée à le reprendre.
        y = np.minimum(x + np.maximum(mon_retard - tours[ia], 0), n_tours)
        duree = np.where(np.isfinite(tete[y] - tete[y - 1]), tete[y] - tete[y - 1], tour_vert)
        libre = np.array([[e < l <= t for l in p.course.liberations] for e, t in zip(entree, avant)], bool).reshape(len(entree), -1).any(axis=1)
        seule = np.where(libre | (mon_retard <= tours[ia]),
                         np.maximum(avant + ALLURE_LIBEREE * tour_vert, passages[ia] + ECART_FILE_S), avant + duree)
        meme_a, meme_b = (rang > 0) & (tours[ia] == mon_retard), (rang < m) & (tours[ib] == mon_retard)
        t = np.select([rang == 0, (rang < m) & (tours[ia] == tours[ib]), meme_a, meme_b],
                      [passages[0] - ECART_FILE_S, entre,
                       np.where(rang < m, np.minimum(derriere, passages[ib] - 0.1), derriere),
                       np.maximum(devant, passages[ia] + 0.1)], seule)
        out[:, x - a] = avant = t
    return out


def _resserrement(v: np.ndarray, passages: np.ndarray, tours: np.ndarray, mon_retard: np.ndarray) -> np.ndarray:
    """Part des écarts d'entrée qui reste dans la file à ce tour, mesurée sur les voitures du même tour."""
    def part(i):
        ecart = v[i][-1] - v[i][0] if len(i) > 1 else 0.0
        return float(np.clip((passages[i][-1] - passages[i][0]) / ecart, 0, 1)) if ecart > 0 else None
    tous = part(np.arange(len(v))) or 0.0
    parts = {r: part(np.flatnonzero(tours == r)) for r in np.unique(mon_retard)}
    return np.array([tous if parts[r] is None else parts[r] for r in mon_retard])

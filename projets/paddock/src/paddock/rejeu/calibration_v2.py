"""Réglage de la version 2 sur 2025 et 2026, chaque course étant réglée sans elle.

- A priori des gommes : moyenne et dispersion entre courses, par maximum de vraisemblance (effets aléatoires).
- sigma_file : incertitude d'entrée dans la file, telle que 80 % des passages réels tombent dans l'intervalle.
- tau : comme en version 1, recalculé avec les pentes et niveaux ramenés vers la moyenne.
- largeur : sur les courses fragiles, facteur sur les incertitudes tel que 80 % des vrais arrêts sans neutralisation
  tombent dans l'intervalle à 10 tours. Il vaut 1 sur les courses solides.
Dépassement, air sale et coût d'un arrêt sous neutralisation restent ceux de la version 1.
"""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from paddock.socle.db import get_engine, selection
from paddock.undercut.params import load_season, season_params

from .calibration import (COEFFICIENTS, MIN_TOURS_TRAIN, RESULTATS, Prete, _preparer, ajuster, preparer, tau_pour_couvrir,
                          transversaux)
from .course import NEUTRE, PART_PLUIE
from .modele import Modele, estimer
from .moteur import Parametres
from .moteur_v2 import PARAMETRES, Apriori, attendre
from .validation import VERDICT, Version2, cas_de_course, parametres_v2

GRILLE_FILE = np.arange(0.5, 15.1, 0.5)
TIRAGES_FILE = 400
NIVEAUX = ("solide", "fragile")
SAISON_REFERENCE = 2025      # 2023 et 2024 : mêmes règles techniques qu'en 2025, DRS compris


@dataclass
class Mesures:
    """Ce que le réglage lit d'une course."""
    session_key: int
    annee: int
    circuit: str
    niveau: str
    modele: Modele | None            # None : course mouillée ou régression impossible
    trains: list[tuple]              # (modèle sans le pilote, écart de régresseurs, écart de temps, variance de bruit)
    file: np.ndarray                 # [passage, valeur de GRILLE_FILE] : le vrai passage est dans l'intervalle à 80 %


def estimer_apriori(modeles: list[Modele]) -> Apriori:
    neutre, n = Apriori(np.zeros(len(PARAMETRES)), np.ones(len(PARAMETRES))), len(PARAMETRES)
    lus = []
    for mod in modeles:
        i = neutre.pour(mod)[0]
        A = np.array([Apriori(e, np.ones(n)).pour(mod)[1] for e in np.eye(n)]).T
        lus.append((mod.m[i], mod.covariance[np.ix_(i, i)], A))

    def moindres_carres(log_s):
        s2, H, h, quad = np.exp(2 * np.clip(log_s, -7, 2)), np.zeros((n, n)), np.zeros(n), []
        for y, V, A in lus:
            W = np.linalg.inv(V + (A * s2) @ A.T)
            H, h = H + A.T @ W @ A, h + A.T @ W @ y
            quad.append((y, A, W))
        mu = np.linalg.solve(H, h)
        cout = sum((y - A @ mu) @ W @ (y - A @ mu) - np.linalg.slogdet(W)[1] for y, A, W in quad)
        return (cout + np.linalg.slogdet(H)[1]) / 2, mu

    opt = minimize(lambda v: moindres_carres(v)[0], np.log([0.3, 0.3, 0.03, 0.03, 0.03]), method="Nelder-Mead",
                   options={"maxiter": 3000, "xatol": 0.01, "fatol": 0.001})
    return Apriori(moindres_carres(opt.x)[1], np.exp(np.clip(opt.x, -7, 2)))


def _trains(p: Prete) -> list[tuple]:
    """Pour chaque changement de train d'un pilote : de quoi calculer l'erreur du modèle estimé sans lui."""
    out = []
    for d, g in p.course.propres.groupby("driver"):
        try:
            mod = estimer(p.course, sans=(d,))
        except ValueError:
            continue
        g = g[g["compound"].isin(mod.gommes)].sort_values("lap_number")
        X = np.array([mod.ligne(*r) for r in zip(g["compound"], g["tyre_age"].astype(float), g["lap_number"])])
        y, relais = g["lap_time_s"].to_numpy(), g["stint_number"].to_numpy()
        trains = list(dict.fromkeys(relais))
        for a, b in zip(trains[:-1], trains[1:]):
            ia, ib = relais == a, relais == b
            if min(ia.sum(), ib.sum()) >= MIN_TOURS_TRAIN:
                out.append((mod, X[ib].mean(0) - X[ia].mean(0), y[ib].mean() - y[ia].mean(),
                            mod.bruit ** 2 * (1 / ia.sum() + 1 / ib.sum())))
    return out


def _file(p: Prete, trans) -> np.ndarray:
    """Chaque vrai passage dans une fenêtre neutralisée, prévu depuis la vraie entrée du pilote, pour chaque sigma."""
    c, rng, out = p.course, np.random.default_rng(p.course.session_key), []
    changements = np.zeros_like(c.T, dtype=bool)
    for j, d in enumerate(c.pilotes):
        changements[[n for n in c.arrets(d) if n <= c.n_tours] if c.plans[d] else [], j] = True
    for j, d in enumerate(c.pilotes):
        rivaux = np.arange(len(c.pilotes)) != j
        vu = SimpleNamespace(course=c, TT=c.T[:, rivaux], etat=c.etat[:, j], changements=changements[:, rivaux], fin=c.n_tours,
                             tour_vert=float(np.nanmedian(np.where(c.propre, c.duree, np.nan)[:, rivaux])))
        n = 2
        while n <= c.n_tours:
            if c.etat[n, j] not in NEUTRE or not np.isfinite(c.T[n - 1, j]):
                n += 1
                continue
            a = n
            while n <= c.n_tours and c.etat[n, j] in NEUTRE and np.isfinite(c.T[n, j]):
                n += 1
            fin = n - 1
            if fin < a:
                n += 1
                continue
            normales, vrai = rng.standard_normal((TIRAGES_FILE, 1)), c.T[a:fin + 1, j]
            pertes = {e: rng.choice(p.pertes, TIRAGES_FILE) for e in np.flatnonzero(changements[:, j]) if a - 1 <= e <= fin}
            dedans = []
            for sigma in GRILLE_FILE:
                par = SimpleNamespace(sigma_file=sigma, pertes=p.pertes, part_entree=p.part_entree, autres=trans)
                T = attendre(vu, par, SimpleNamespace(file=normales), 0, a, fin, np.full(TIRAGES_FILE, c.T[a - 1, j]), pertes)
                bas, haut = np.percentile(T, [10, 90], axis=0)
                dedans.append((bas - 1e-6 <= vrai) & (vrai <= haut + 1e-6))
            out.append(np.array(dedans).T)
    return np.concatenate(out) if out else np.zeros((0, len(GRILLE_FILE)), bool)


def mesurer(ligne: dict) -> Mesures:
    p = preparer(get_engine(), int(ligne["session_key"]), ligne["air"])
    utile = p.modele is not None and p.course.pluie <= PART_PLUIE
    jouable = p.niveau != "indisponible"
    return Mesures(p.course.session_key, p.course.annee, p.course.circuit, p.niveau, p.modele if utile else None,
                   _trains(p) if jouable else [],
                   _file(p, transversaux(pd.Series(ligne))) if jouable else np.zeros((0, len(GRILLE_FILE)), bool))


def regler(mesures: list[Mesures], sans: int | None = None) -> dict:
    """Tous les paramètres propres à la version 2, estimés sans la course sans (session_key)."""
    autres = [m for m in mesures if m.session_key != sans]
    apriori = estimer_apriori([m.modele for m in autres if m.modele is not None])
    out = {f"moyenne_{n}": v for n, v in zip(PARAMETRES, apriori.moyenne)}
    out |= {f"dispersion_{n}": v for n, v in zip(PARAMETRES, apriori.dispersion)}
    for niveau in NIVEAUX:
        erreurs = [erreur_ramenee(*t, apriori) for m in autres if m.niveau == niveau for t in m.trains]
        out[f"tau_{niveau}"] = tau_pour_couvrir(pd.DataFrame(erreurs, columns=["erreur", "erreur_type"]))
        couvert = np.concatenate([m.file for m in autres if m.niveau == niveau]).mean(axis=0)
        out[f"sigma_file_{niveau}"] = float(GRILLE_FILE[np.abs(couvert - 0.8).argmin()])
    return out


def erreur_ramenee(mod: Modele, dx: np.ndarray, dy: float, bruit2: float, apriori: Apriori) -> tuple[float, float]:
    i, moyenne, dispersion = apriori.pour(mod)
    gain = mod.covariance[:, i] @ np.linalg.inv(mod.covariance[np.ix_(i, i)] + dispersion)
    m, V = mod.m + gain @ (moyenne - mod.m[i]), mod.covariance - gain @ mod.covariance[i]
    return dy - dx @ m, float(np.sqrt(dx @ V @ dx + bruit2))


def largeur_pour_couvrir(d: pd.DataFrame, cible: float = 0.8) -> float:
    """Facteur, au moins 1, qui met cible des vrais temps entre les deux bornes écartées de la médiane."""
    ecart = d["reel"] - d["prevu"]
    besoin = np.where(ecart > 0, ecart / (d["haut"] - d["prevu"]), ecart / (d["bas"] - d["prevu"]))
    return max(1.0, float(np.quantile(besoin, cible)))


def _regler(args) -> dict:
    return regler(*args)


def _fragiles(args) -> pd.DataFrame:
    """Vrais arrêts d'une course fragile, prévus avec largeur = 1 : de quoi régler la largeur des autres."""
    ligne, reglage = args
    p = preparer(get_engine(), int(ligne["session_key"]), ligne["air"])
    cas = pd.DataFrame(cas_de_course(p, transversaux(pd.Series(ligne)), lire_v2(pd.Series(reglage | {"largeur_fragile": 1.0}), "fragile")))
    h = VERDICT
    cas = cas[(cas["motif"] == "") & cas[f"temps_reel_{h}"].notna()]
    cas = cas[~cas[f"neutralisation_{h}"].astype(bool)]
    return pd.DataFrame({"session_key": ligne["session_key"], "reel": cas[f"temps_reel_{h}"], "prevu": cas[f"temps_v2_{h}"],
                         "bas": cas[f"bas_v2_{h}"], "haut": cas[f"haut_v2_{h}"]})


def figer(sortie=RESULTATS) -> pd.DataFrame:
    """Paramètres communs pour 2023 et 2024 : estimés sur toutes les courses de 2025 et 2026, saison 2025 pour le dépassement,
    l'air sale et le coût sous neutralisation. Une ligne par circuit connu, plus une pour un circuit inconnu."""
    par = pd.read_csv(RESULTATS / "parametres.csv")
    data = load_season(selection(SAISON_REFERENCE))
    saison = season_params(data)
    with ProcessPoolExecutor() as pool:
        lus = list(pool.map(_preparer, zip(par["session_key"].tolist(), par["air"].tolist())))
    ajustement = ajuster(pd.concat([x[6] for x in lus if x[6] is not None], ignore_index=True))
    trains = pd.concat([x[7] for x in lus if x[7] is not None], ignore_index=True)
    lignes = []
    for circuit in [*ajustement.circuits, "inconnu"]:
        c, cov = ajustement.pour(circuit, SAISON_REFERENCE)
        lignes.append({"circuit": circuit, "air": saison.traffic_cost_s, "ratio_sc": float(np.median(saison.sc_ratios)),
                       "ratio_vsc": float(np.median(saison.vsc_ratios)),
                       **{f"tau_{n}": tau_pour_couvrir(trains[trains["niveau"] == n]) for n in NIVEAUX},
                       **{f"duel_{nom}": v for nom, v in zip(COEFFICIENTS, c)},
                       **{f"duel_cov_{i}{j}": cov[i, j] for i in range(4) for j in range(i + 1)}})
    t = pd.DataFrame(lignes)
    t.to_csv(sortie / "parametres_2023_2024.csv", index=False, float_format="%.6g")
    return t


def calibrer_v2(sortie=RESULTATS) -> pd.DataFrame:
    """Une ligne par course, réglée sans elle, puis une dernière ligne réglée sur toutes les courses."""
    par = pd.read_csv(RESULTATS / "parametres.csv")
    with ProcessPoolExecutor() as pool:
        mesures = list(pool.map(mesurer, par.to_dict("records")))
        cles = [*par["session_key"].tolist(), None]
        reglages = list(pool.map(_regler, [(mesures, k) for k in cles]))
        fragiles = [(r, reglages[i]) for i, r in enumerate(par.to_dict("records")) if r["niveau"] == "fragile"]
        arrets = pd.concat(pool.map(_fragiles, fragiles), ignore_index=True)
    for k, r in zip(cles, reglages):
        r["largeur_solide"], r["largeur_fragile"] = 1.0, largeur_pour_couvrir(arrets[arrets["session_key"] != k])
    noms = par[["session_key", "circuit", "annee"]].to_dict("records") + [{"session_key": 0, "circuit": "toutes", "annee": 0}]
    t = pd.DataFrame([n | r for n, r in zip(noms, reglages)])
    if sortie is not None:
        t.to_csv(sortie / "parametres_v2.csv", index=False, float_format="%.6g")
    return t


def lire_v2(ligne: pd.Series, niveau: str) -> Version2:
    """Réglage d'une course, à partir d'une ligne de parametres_v2.csv."""
    return Version2(
            Apriori(ligne[[f"moyenne_{n}" for n in PARAMETRES]].to_numpy(float),
                    ligne[[f"dispersion_{n}" for n in PARAMETRES]].to_numpy(float)),
            float(ligne[f"tau_{niveau}"]), float(ligne[f"sigma_file_{niveau}"]), float(ligne[f"largeur_{niveau}"]))


def parametrer(p: Prete, resultats=RESULTATS, version: int = 2) -> Parametres:
    """Paramètres d'une course rejouable de 2025 ou 2026, à partir des CSV versionnés."""
    t = pd.read_csv(resultats / "parametres.csv").set_index("session_key").loc[p.course.session_key]
    par = Parametres(p.modele, p.pertes, p.part_entree, transversaux(t))
    if version == 1:
        return par
    reglage = pd.read_csv(resultats / "parametres_v2.csv").set_index("session_key").loc[p.course.session_key]
    return parametres_v2(par, lire_v2(reglage, p.niveau), p.course, (), "reprise" in (p.raison or ""))

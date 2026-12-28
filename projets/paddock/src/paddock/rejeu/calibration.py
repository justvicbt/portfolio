"""Paramètres communs à plusieurs courses, estimés pour chaque course sans elle : dépassement, tau, air sale, safety car.

Dépassement : régression logistique sur les duels (deux voitures à moins d'une seconde, drapeau vert, hors arrêts).
L'avantage de rythme vient du modèle de pneus, pas du tour observé, que le duel lui-même ralentit. Effet de circuit et
effet de course sont des effets aléatoires, donc ramenés vers la moyenne selon ce que les données disent d'eux.
"""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit

from paddock.socle.config import ROOT
from paddock.socle.db import copie, get_engine, read_sql, selection
from paddock.undercut.params import load_season, neutralisation_events, neutralised_pit_ratios, season_params

from .course import MIN_ARRETS, NEUTRE, Course, charger
from .modele import Modele, estimer, rythme_attendu, tours_lents, tours_normaux
from .moteur import DUEL_S, Transversaux, confiance, pertes_aux_stands

RESULTATS = ROOT / "docs" / "rejeu" / "results"
PREMIER_TOUR_DUEL = 4        # avant, le peloton du départ n'est pas un duel
FIXES = ["constante", "saison_2026", "avantage", "avantage_2026", "ecart", "duree"]
COEFFICIENTS = ["constante", "avantage", "ecart", "duree"]   # ce que le moteur utilise, pour une course donnée
MIN_TOURS_TRAIN = 5
SEUIL_PROTOTYPE_S = 0.8      # ancien seuil fixe, gardé comme repère
SEED = 2025
SAISONS_REGLAGE = (2025, 2026)   # le réglage est figé : une course de 2027 chargée dans la base n'y entre pas


@dataclass
class Prete:
    """Une course, son modèle de pneus et ses pertes aux stands."""
    course: Course
    modele: Modele | None
    pertes: np.ndarray
    part_entree: float
    niveau: str
    raison: str | None


def preparer(engine, session_key: int, air: float) -> Prete:
    """Course prête à rejouer ; s'il manque des arrêts mesurés, la perte vient du même circuit, une autre saison."""
    course = charger(copie([session_key]), session_key)
    try:
        mod = estimer(course)
    except ValueError:
        return Prete(course, None, np.array([]), 0.5, *confiance(course, None, 0))
    pertes, part = pertes_aux_stands(course, mod, air)
    niveau, raison, emprunt = *confiance(course, mod, len(pertes)), False
    if len(pertes) < MIN_ARRETS and confiance(course, mod, MIN_ARRETS)[0] != "indisponible":
        autres = read_sql(engine, "SELECT session_key FROM sessions WHERE circuit = :c AND session_key != :k "
                                  "ORDER BY date_start DESC", c=course.circuit, k=course.session_key)["session_key"]
        for k in autres:
            autre = charger(copie([k]), k)
            try:
                p2, part2 = pertes_aux_stands(autre, estimer(autre), air)
            except ValueError:
                continue
            if len(p2) >= MIN_ARRETS:
                pertes, part, emprunt = p2, part2, True
                break
        niveau, raison = confiance(course, mod, len(pertes), emprunt)
    return Prete(course, mod, pertes, part, niveau, raison)


def duels(course: Course, mod: Modele) -> pd.DataFrame:
    """Un tour de duel par ligne : le poursuivant part à moins d'une seconde de la voiture classée devant."""
    attendu, lents, normal = rythme_attendu(course, mod), tours_lents(course), tours_normaux(course)
    duree = np.zeros((len(course.pilotes),) * 2)
    lignes = []
    for n in range(2, course.n_tours + 1):
        avant, apres = course.T[n - 1], course.T[n]
        ecarts = avant[:, None] - avant[None, :]
        neutre = np.isin(course.etat[n], NEUTRE)
        duree = np.where((ecarts > 0) & (ecarts < DUEL_S) & ~neutre[:, None], duree + 1, 0)
        ordre = np.argsort(avant)
        ordre = ordre[np.isfinite(avant[ordre])]
        for j, i in zip(ordre[:-1], ordre[1:]):
            if (n < PREMIER_TOUR_DUEL or not 0 < ecarts[i, j] < DUEL_S or not (normal[n, i] and normal[n, j])
                    or not course.etat[n, i] == course.etat[n, j] == "GREEN" or lents[n, i] or lents[n, j]):
                continue
            lignes.append((course.circuit, course.annee, n, course.pilotes[i], course.pilotes[j],
                           attendu[n, j] - attendu[n, i], ecarts[i, j], duree[i, j], apres[i] < apres[j],
                           apres[i] - apres[j]))
    return pd.DataFrame(lignes, columns=["circuit", "annee", "tour", "poursuivant", "rival", "avantage", "ecart",
                                         "duree", "passe", "ecart_apres"]).dropna(subset=["avantage"])


@dataclass
class Ajustement:
    beta: np.ndarray
    cov: np.ndarray
    sigma_circuit: float
    sigma_course: float
    circuits: list[str]

    def pour(self, circuit: str, annee: int) -> tuple[np.ndarray, np.ndarray]:
        """Coefficients et covariance pour une course absente des données : son effet propre reste inconnu."""
        s, M = float(annee >= 2026), np.zeros((4, len(self.beta)))
        M[0, :2], M[1, 2:4], M[2, 4], M[3, 5] = (1, s), (1, s), 1, 1
        libre = self.sigma_course ** 2
        if circuit in self.circuits:
            M[0, len(FIXES) + self.circuits.index(circuit)] = 1
        else:
            libre += self.sigma_circuit ** 2
        cov = M @ self.cov @ M.T
        cov[0, 0] += libre
        return M @ self.beta, cov


def ajuster(t: pd.DataFrame) -> Ajustement:
    """Logistique pénalisée ; les écarts-types des effets de circuit et de course maximisent la vraisemblance (Laplace)."""
    s, y = (t["annee"] >= 2026).to_numpy(float), t["passe"].to_numpy(float)
    X = np.column_stack([np.ones(len(t)), s, t["avantage"], t["avantage"] * s, t["ecart"], np.log(t["duree"])])
    circuits, courses = sorted(t["circuit"].unique()), sorted(set(zip(t["circuit"], t["annee"])))
    Z1 = (t["circuit"].to_numpy()[:, None] == np.array(circuits)).astype(float)
    i2 = np.array([courses.index(c) for c in zip(t["circuit"], t["annee"])])
    X = np.column_stack([X, Z1, i2[:, None] == np.arange(len(courses))])
    n1, n2, depart = len(circuits), len(courses), np.zeros(X.shape[1])

    def resoudre(log_sigmas):
        s1, s2 = np.exp(log_sigmas)
        P = np.r_[np.zeros(len(FIXES)), np.full(n1, s1 ** -2), np.full(n2, s2 ** -2)]
        b = depart.copy()
        for _ in range(50):
            p = expit(X @ b)
            H = (X * (p * (1 - p))[:, None]).T @ X + np.diag(P)
            pas = np.linalg.solve(H, X.T @ (y - p) - P * b)
            b += np.clip(pas, -1, 1)         # un pas entier peut diverger loin de la solution
            if np.abs(pas).max() < 1e-8:
                break
        depart[:] = b
        eta = X @ b
        ll = (y * eta - np.logaddexp(0, eta)).sum() - 0.5 * (P * b * b).sum()
        return b, H, ll - n1 * np.log(s1) - n2 * np.log(s2) - np.log(np.diag(np.linalg.cholesky(H))).sum()

    opt = minimize(lambda v: -resoudre(np.clip(v, -4, 2))[2], np.log([0.5, 0.3]), method="Nelder-Mead",
                   options={"xatol": 0.02, "fatol": 0.01})
    v = np.clip(opt.x, -4, 2)
    b, H, _ = resoudre(v)
    return Ajustement(b, np.linalg.inv(H), *np.exp(v), circuits)


def erreurs_de_train(p: Prete) -> pd.DataFrame:
    """Écart de niveau entre deux trains d'un pilote, une fois retiré ce que prévoit le modèle estimé sans lui."""
    lignes, propres = [], p.course.propres
    for d, g in propres.groupby("driver"):
        try:
            mod = estimer(p.course, sans=(d,))
        except ValueError:
            continue
        g = g[g["compound"].isin(mod.gommes)].sort_values("lap_number")
        X = np.array([mod.ligne(*r) for r in zip(g["compound"], g["tyre_age"].astype(float), g["lap_number"])])
        trains = list(dict.fromkeys(g["stint_number"]))
        for a, b in zip(trains[:-1], trains[1:]):
            ia, ib = (g["stint_number"] == a).to_numpy(), (g["stint_number"] == b).to_numpy()
            if min(ia.sum(), ib.sum()) < MIN_TOURS_TRAIN:
                continue
            dx = X[ib].mean(0) - X[ia].mean(0)
            y = g["lap_time_s"].to_numpy()
            e = y[ib].mean() - y[ia].mean() - dx @ mod.m
            lignes.append((p.course.circuit, p.course.annee, p.niveau, d, e,
                           np.sqrt(dx @ mod.covariance @ dx + mod.bruit ** 2 * (1 / ia.sum() + 1 / ib.sum()))))
    return pd.DataFrame(lignes, columns=["circuit", "annee", "niveau", "pilote", "erreur", "erreur_type"])


def tau_pour_couvrir(e: pd.DataFrame, cible: float = 0.8) -> float:
    """Aléa par train qui met cible des erreurs dans l'intervalle (1,2816 écart-type pour 80 %)."""
    grille = np.arange(0, 1.5, 0.01)
    couvert = [(e["erreur"].abs() < 1.2816 * np.hypot(e["erreur_type"], x)).mean() for x in grille]
    return float(grille[np.abs(np.array(couvert) - cible).argmin()])


def _saison(annee: int) -> pd.DataFrame:
    """Air sale et coût d'un arrêt sous neutralisation, pour chaque course de la saison sans elle."""
    data = load_season(selection(annee))
    ev, ratios = neutralisation_events(data), neutralised_pit_ratios(data)
    lignes = []
    for c in data.sessions["circuit"]:
        sp = season_params(data, exclude_circuit=c, events=ev, ratios=ratios)
        lignes.append((c, annee, sp.traffic_cost_s, float(np.median(sp.sc_ratios)), float(np.median(sp.vsc_ratios))))
    return pd.DataFrame(lignes, columns=["circuit", "annee", "air", "ratio_sc", "ratio_vsc"])


def _preparer(args):
    p = preparer(get_engine(), *args)
    vide = p.niveau == "indisponible"
    # Un duel n'a besoin que du rythme attendu : les courses sèches sans perte mesurée comptent aussi.
    utile = p.modele is not None and p.raison != "course en partie sous la pluie"
    return (p.course.circuit, p.course.annee, p.niveau, p.raison, p.part_entree, p.pertes,
            duels(p.course, p.modele) if utile else None, None if vide else erreurs_de_train(p))


def _sans(args):
    t, circuit, annee = args
    ici = (t["circuit"] == circuit) & (t["annee"] == annee)
    aj = ajuster(t[~ici])
    c, cov = aj.pour(circuit, annee)
    g = t[ici]
    p = expit(np.column_stack([np.ones(len(g)), g["avantage"], g["ecart"], np.log(g["duree"])]) @ c)
    return c, cov, pd.Series(p, index=g.index)


def controles(d: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Qualité du modèle de dépassement, chaque course étant prédite sans elle."""
    d = d.assign(y=d["passe"].astype(float), p=d["p_sans_la_course"], course=d["circuit"] + " " + d["annee"].astype(str),
                 seuil=(d["avantage"] > SEUIL_PROTOTYPE_S).astype(float))
    par_course = d.groupby("course")["y"].agg(["sum", "size"])
    autres = (par_course["sum"].sum() - par_course["sum"]) / (len(d) - par_course["size"])
    d["constante"] = d["course"].map(autres)
    s = pd.DataFrame({"course": d["course"], "n": 1.0, "observes": d["y"], "attendus": d["p"],
                      **{f"brier_{k}": (d[c] - d["y"]) ** 2 for k, c in
                         (("modele", "p"), ("taux_constant", "constante"), ("seuil_fixe", "seuil"))},
                      **{f"log_{k}": -np.log(np.where(d["y"] == 1, d[c], 1 - d[c])) for k, c in
                         (("modele", "p"), ("taux_constant", "constante"))}}).groupby("course").sum()
    tirees = np.random.default_rng(SEED).integers(0, len(s), (10_000, len(s)))
    v, bs = s.sum(), {c: s[c].to_numpy()[tirees].sum(axis=1) for c in s}
    lignes = [("duels", v["n"], np.nan, np.nan), ("depassements", v["observes"], np.nan, np.nan)]

    def ajouter(nom, f):
        lignes.append((nom, f(v), *np.percentile(f(bs), [5, 95])))

    ajouter("observes_sur_attendus", lambda x: x["observes"] / x["attendus"])
    for c in [c for c in s if c.startswith(("brier", "log"))]:
        ajouter(c, lambda x: x[c] / x["n"])
    ajouter("brier_modele_moins_taux_constant", lambda x: (x["brier_modele"] - x["brier_taux_constant"]) / x["n"])
    ajouter("brier_modele_moins_seuil_fixe", lambda x: (x["brier_modele"] - x["brier_seuil_fixe"]) / x["n"])
    decoupes = {"probabilite": pd.qcut(d["p"], 10, precision=2), "duree_du_duel": pd.cut(d["duree"], [0, 1, 2, 3, 5, 8, 100]),
                "avantage_2025": pd.cut(d["avantage"].where(d["annee"] < 2026), [-9, -0.5, 0, 0.5, 1, 1.5, 2, 9]),
                "avantage_2026": pd.cut(d["avantage"].where(d["annee"] >= 2026), [-9, -0.5, 0, 0.5, 1, 1.5, 2, 9])}
    tranches = pd.concat([d.groupby(t.astype(str).where(t.notna()), sort=False).agg(
        n=("y", "size"), attendu=("p", "mean"), observe=("y", "mean")).rename_axis("tranche").reset_index()
        .assign(decoupe=nom).sort_values("attendu") for nom, t in decoupes.items()])
    return {"depassement_qualite": pd.DataFrame(lignes, columns=["mesure", "valeur", "bas_90", "haut_90"]),
            "depassement_tranches": tranches[["decoupe", "tranche", "n", "attendu", "observe"]],
            "depassement_courses": s[["n", "observes", "attendus"]].reset_index()}


def calibrer(sortie=RESULTATS) -> dict[str, pd.DataFrame]:
    """Écrit les paramètres de chaque course et les contrôles du modèle de dépassement."""
    engine = get_engine()
    sessions = read_sql(engine, "SELECT session_key, circuit, year FROM sessions ORDER BY date_start")
    sessions = sessions[sessions["year"].isin(SAISONS_REGLAGE)].reset_index(drop=True)
    with ProcessPoolExecutor() as pool:
        saisons = pd.concat(pool.map(_saison, sorted(set(sessions["year"].tolist()))), ignore_index=True)
        par = sessions.rename(columns={"year": "annee"}).merge(saisons, on=["circuit", "annee"])
        lus = list(pool.map(_preparer, zip(par["session_key"].tolist(), par["air"].tolist())))
        par["niveau"], par["raison"] = [x[2] for x in lus], [x[3] for x in lus]
        d = pd.concat([x[6] for x in lus if x[6] is not None], ignore_index=True)
        e = pd.concat([x[7] for x in lus if x[7] is not None], ignore_index=True)
        ajustes = list(pool.map(_sans, [(d, r.circuit, r.annee) for r in par.itertuples()]))
    d["p_sans_la_course"] = pd.concat([a[2] for a in ajustes])
    for i, nom in enumerate(COEFFICIENTS):
        par[f"duel_{nom}"] = [a[0][i] for a in ajustes]
    for i in range(4):
        for j in range(i + 1):
            par[f"duel_cov_{i}{j}"] = [a[1][i, j] for a in ajustes]
    par["tau"] = [tau_pour_couvrir(e[((e["circuit"] != r.circuit) | (e["annee"] != r.annee)) & (e["niveau"] == r.niveau)])
                  if r.niveau != "indisponible" else np.nan for r in par.itertuples()]
    aj, k = ajuster(d), len(FIXES)
    se = np.sqrt(np.diag(aj.cov))
    modele = pd.DataFrame({"parametre": FIXES + ["sigma_circuit", "sigma_course"],
                           "valeur": [*aj.beta[:k], aj.sigma_circuit, aj.sigma_course],
                           "bas_90": [*(aj.beta - 1.645 * se)[:k], np.nan, np.nan],
                           "haut_90": [*(aj.beta + 1.645 * se)[:k], np.nan, np.nan]})
    ic = slice(k, k + len(aj.circuits))
    circuits = pd.DataFrame({"circuit": aj.circuits, "effet": aj.beta[ic], "erreur_type": se[ic]})
    tables = {"parametres": par, "depassement_modele": modele, "depassement_circuits": circuits, **controles(d)}
    sortie.mkdir(parents=True, exist_ok=True)
    for nom, t in tables.items():
        t.to_csv(sortie / f"{nom}.csv", index=False, float_format="%.6g")
    return tables


def transversaux(ligne: pd.Series, niveau: str | None = None) -> Transversaux:
    """niveau : confiance de la course, pour les paramètres figés, qui donnent un tau par niveau."""
    cov = np.zeros((4, 4))
    for i in range(4):
        for j in range(i + 1):
            cov[i, j] = cov[j, i] = ligne[f"duel_cov_{i}{j}"]
    return Transversaux(ligne["air"], ligne["ratio_sc"], ligne["ratio_vsc"], ligne["tau"] if "tau" in ligne else ligne[f"tau_{niveau}"],
                        ligne[[f"duel_{c}" for c in COEFFICIENTS]].to_numpy(float), cov)

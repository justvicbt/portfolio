"""Validation du moteur sur de vrais arrêts, selon docs/rejeu/protocole.md. Le moteur est figé : rien ne le modifie ici.

Pour chaque arrêt sous drapeau vert, le moteur et deux repères prévoient l'heure et la place du pilote 3 puis 10 tours
plus tard, à partir d'une copie de la course où tout ce qu'il a fait à partir du tour d'entrée est vide.
"""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

from paddock.socle.config import ROOT
from paddock.socle.db import get_engine

from .calibration import RESULTATS, SEED, Prete, preparer, transversaux
from .course import MIN_ARRETS, NEUTRE, RATIO_LENT, Course
from .modele import estimer, tours_normaux
from .moteur import (MIN_REFERENCE, TOURS_REFERENCE, Parametres, Pilote, Transversaux, central, etat_pneu,
                     pertes_aux_stands, places, rejouer, tirer)
from .moteur_v2 import Apriori, ParametresV2, ramener, rejouer_v2, tirer_v2

HORIZONS = (3, 10)
VERDICT = 10                 # tours : horizon du critère de réussite
TIRAGES = 1001
MIN_AUTRES = 3               # arrêts des autres pilotes qu'il faut au repère 2
BOOTSTRAP = 10_000
COUVERTURE, MARGE_PLACES = (0.75, 0.85), 0.1
PREVISIONS = ("moteur", "repere1", "repere2")
AGES = [-1, 15, 20, 26, 99]
AGES_NOMS = ["15 et moins", "16 à 20", "21 à 26", "27 et plus"]
UNDERCUTS = {2025: "validation_attempts.csv", 2026: "validation_2026_parametres_2025_tentatives.csv"}


def vider(course: Course, coupes: dict[str, int]) -> Course:
    """Copie de la course où ces pilotes n'ont plus rien fait après leur coupe ; seul leur plan de pneus reste."""
    vides = {"T": np.nan, "duree": np.nan, "age": np.nan, "etat": "", "gomme": None, "propre": False, "stands": False}
    copies, propres = {nom: getattr(course, nom).copy() for nom in vides}, course.propres
    for d, coupe in coupes.items():
        for nom, vide in vides.items():
            copies[nom][coupe + 1:, course.col(d)] = vide
        propres = propres[(propres["driver"] != d) | (propres["lap_number"] <= coupe)]
    return replace(course, propres=propres, **copies)


def gains_des_autres(course: Course, sauf: str, horizon: int) -> list[float]:
    """Rythme brut après l'arrêt (tours +2 à +horizon) moins rythme avant, pour chaque arrêt vert des autres pilotes."""
    normal, gains = tours_normaux(course), []
    for j, d in enumerate(course.pilotes):
        arrets = sorted(course.arrets(d)) if d != sauf and course.plans[d] else []
        for n, suivant in zip(arrets, arrets[1:] + [course.n_tours + 1]):
            if not arret_vert(course, d, n):
                continue
            avant = [k for k in range(2, n) if normal[k, j]]
            avant = [k for k in avant if course.duree[k, j] <= RATIO_LENT * np.median(course.duree[avant, j])]
            avant = avant[-TOURS_REFERENCE:]
            apres = [k for k in range(n + 2, min(n + horizon, suivant - 1, course.n_tours) + 1) if normal[k, j]]
            if len(avant) >= MIN_REFERENCE and apres:
                gains.append(course.duree[apres, j].mean() - course.duree[avant, j].mean())
    return gains


def arret_vert(course: Course, pilote: str, n: int) -> bool:
    """Tours d'entrée et de sortie sous drapeau vert, avec un passage dans la voie des stands."""
    j = course.col(pilote)
    return (1 <= n < course.n_tours and course.etat[n, j] == course.etat[n + 1, j] == "GREEN"
            and bool(course.stands[n:n + 2, j].any()))


def _parametres(p: Prete, trans: Transversaux, course: Course, sans: tuple[str, ...]) -> Parametres:
    mod = estimer(course, sans=sans)
    reprise = "reprise" in (p.raison or "")          # perte du même circuit, une autre saison
    pertes, part = (p.pertes, p.part_entree) if reprise else pertes_aux_stands(course, mod, trans.air, sans=sans)
    if len(pertes) < MIN_ARRETS:
        raise ValueError(f"moins de {MIN_ARRETS} arrêts mesurés sans le pilote")
    return Parametres(mod, pertes, part, trans)


@dataclass
class Version2:
    """Réglage de la version 2 pour une course (calibration_v2.py)."""
    apriori: Apriori
    tau: float
    sigma_file: float
    largeur: float


def parametres_v2(par: Parametres, v2: Version2, course: Course, sans: tuple[str, ...], reprise: bool) -> ParametresV2:
    """Mêmes données que la version 1, avec les gommes ramenées vers les autres courses."""
    mod = ramener(par.modele, course, v2.apriori)
    pertes, part = (par.pertes, par.part_entree) if reprise else pertes_aux_stands(course, mod, par.autres.air, sans=sans)
    return ParametresV2(mod, pertes, part, replace(par.autres, tau=v2.tau), v2.sigma_file, v2.largeur)


def prevoir(p: Prete, trans: Transversaux, pilote: str, tour: int, v2: Version2 | None = None) -> dict:
    """Prévisions à chaque horizon pour l'arrêt du tour d'entrée tour. ValueError : pourquoi le cas n'est pas évaluable.
    v2 ajoute les prévisions de la version 2, avec les mêmes tirages que la version 1 et ceux de la file en plus."""
    course, n_tours = vider(p.course, {pilote: tour - 1}), p.course.n_tours
    par = _parametres(p, trans, course, (pilote,))
    fin = min(tour + max(HORIZONS), n_tours)
    moteur = Pilote(course, pilote, par.modele, trans.air, coupe=tour - 1, fin=fin)
    n_rivaux = len(moteur.rivaux)
    graine = [SEED, course.session_key, course.col(pilote), tour]
    T = rejouer(moteur, par, moteur.plan, tirer(par, n_rivaux, n_tours, TIRAGES, np.random.default_rng(graine)))
    if v2:
        par2 = parametres_v2(par, v2, course, (pilote,), "reprise" in (p.raison or ""))
        moteur2 = Pilote(course, pilote, par2.modele, trans.air, coupe=tour - 1, fin=fin)
        T2 = rejouer_v2(moteur2, par2, moteur2.plan, tirer_v2(par2, n_rivaux, n_tours, TIRAGES, np.random.default_rng(graine)))

    # Repères : le même calcul, sans pneus, sans air sale et sans duels.
    plat = replace(par, modele=replace(par.modele, m=np.zeros_like(par.modele.m)), autres=replace(trans, air=0.0))
    repere = Pilote(course, pilote, plat.modele, 0.0, coupe=tour - 1, fin=fin, attendu=np.zeros_like(course.T))
    base, tir0 = repere.base.copy(), central(plat, n_rivaux, n_tours)
    out = {"tours_reference": repere.n_reference}
    for h in HORIZONS:
        n, gains = tour + h, gains_des_autres(course, pilote, h)
        out[f"autres_arrets_{h}"], out[f"gain_autres_{h}"] = len(gains), float(np.median(gains)) if gains else np.nan
        if n > n_tours:
            continue
        repere.base = base
        lignes = {"moteur": T[:, n], "repere1": rejouer(repere, plat, repere.plan, tir0, duels=False)[:, n]}
        if len(gains) >= MIN_AUTRES:
            repere.base = base + np.where(np.arange(fin + 1) >= tour + 2, np.median(gains), 0.0)
            lignes["repere2"] = rejouer(repere, plat, repere.plan, tir0, duels=False)[:, n]
        for nom, t in lignes.items():
            out[f"temps_{nom}_{h}"] = float(np.median(t))
            out[f"place_{nom}_{h}"] = float(np.median(places(moteur, t, n)))
        out[f"bas_{h}"], out[f"haut_{h}"] = np.percentile(T[:, n], [10, 90])
        if v2:
            out[f"temps_v2_{h}"], out[f"place_v2_{h}"] = float(np.median(T2[:, n])), float(np.median(places(moteur2, T2[:, n], n)))
            out[f"bas_v2_{h}"], out[f"haut_v2_{h}"] = np.percentile(T2[:, n], [10, 90])
    return out


def cas_de_course(p: Prete, trans: Transversaux, v2: Version2 | None = None) -> list[dict]:
    """Un dictionnaire par arrêt sous drapeau vert, évaluable ou non (motif)."""
    c, lignes = p.course, []
    normal = tours_normaux(c)
    for j, d in enumerate(c.pilotes):
        for n in sorted(c.arrets(d)) if c.plans[d] else ():
            if not arret_vert(c, d, n):
                continue
            avant, apres = etat_pneu(c.plans[d], n), etat_pneu(c.plans[d], n + 1)
            r = {"annee": c.annee, "circuit": c.circuit, "niveau": p.niveau, "pilote": d, "tour_entree": n,
                 "gomme_retiree": avant[0], "age_retire": avant[1], "gomme_montee": apres[0], "motif": ""}
            lignes.append(r)
            try:
                r |= prevoir(p, trans, d, n, v2)
            except ValueError as exc:
                r["motif"] = str(exc)
                continue
            utiles = [k for k in range(2, n) if normal[k, j]][-TOURS_REFERENCE:]
            for h in HORIZONS:
                suite = range(n + 1, min(n + h, c.n_tours) + 1)
                r[f"neutralisation_{h}"] = bool(np.isin(c.etat[list(suite), j], [*NEUTRE, "VSC"]).any())
                r[f"autre_arret_{h}"] = any(n < m <= n + h for m in c.arrets(d))
                if v2:
                    r[f"vsc_seule_{h}"] = r[f"neutralisation_{h}"] and not np.isin(c.etat[list(suite), j], NEUTRE).any()
                    r[f"passage_long_{h}"] = any(p == d and n <= m <= n + h for p, m in c.passages_longs)
                courus = [k for k in (*utiles, n, *suite) if np.isfinite(c.T[k, j])]
                r[f"pneus_inconnus_{h}"] = any(c.gomme[k, j] is None for k in courus)
                if n + h <= c.n_tours and np.isfinite(c.T[n + h, j]):
                    rivaux = np.delete(c.T[n + h], j)
                    r[f"temps_reel_{h}"] = float(c.T[n + h, j])
                    r[f"place_reelle_{h}"] = 1 + int((rivaux[np.isfinite(rivaux)] < c.T[n + h, j]).sum())
    return lignes


def undercuts_de_course(p: Prete, trans: Transversaux, tentatives: pd.DataFrame) -> list[dict]:
    """Probabilité que l'attaquant soit devant à la fin du tour de sortie du rival, les deux pilotes étant en prévision."""
    lignes = []
    for t in tentatives.itertuples():
        a, r, n, fin = t.attacker, t.rival, int(t.stop_lap), int(t.rival_stop_lap) + 1
        ligne = {"annee": p.course.annee, "circuit": p.course.circuit, "attaquant": a, "rival": r, "tour_entree": n,
                 "tour_rival": fin - 1, "neutralisee": bool(t.neutralised), "reussie": bool(t.success),
                 "p_simulateur": t.p_sim, "p_moteur": np.nan, "motif": ""}
        lignes.append(ligne)
        try:
            if p.niveau == "indisponible":
                raise ValueError(p.raison)
            if n not in p.course.arrets(a) or fin - 1 not in p.course.arrets(r):
                raise ValueError("l'arrêt ne correspond à aucun changement de pneus")
            course = vider(p.course, {a: n - 1, r: n - 1})
            par = _parametres(p, trans, course, (a, r))
            rng, T = np.random.default_rng([SEED, course.session_key, course.col(a), n]), []
            for d in (a, r):
                pilote = Pilote(course, d, par.modele, trans.air, coupe=n - 1, fin=fin)
                tir = tirer(par, len(pilote.rivaux), course.n_tours, TIRAGES, rng)
                if T:                # mêmes pneus et même difficulté à dépasser pour les deux voitures
                    tir.m, tir.duel = commun
                commun = tir.m, tir.duel
                T.append(rejouer(pilote, par, pilote.plan, tir)[:, fin])
            ligne["p_moteur"] = float((T[0] < T[1]).mean())
        except ValueError as exc:
            ligne["motif"] = str(exc)
    return lignes


class Bootstrap:
    """Courses entières tirées avec remise : les cas d'une même course partagent pentes, météo et safety cars."""

    def __init__(self, courses: pd.Series):
        numero, noms = pd.factorize(courses)
        rng = np.random.default_rng(SEED)
        fois = np.zeros((BOOTSTRAP, len(noms)))
        np.add.at(fois, (np.arange(BOOTSTRAP)[:, None], rng.integers(0, len(noms), (BOOTSTRAP, len(noms)))), 1)
        self.poids = fois[:, numero]

    def _ic(self, valeur, tirees) -> tuple[float, float, float]:
        return float(valeur), *map(float, np.nanpercentile(tirees, [2.5, 97.5]))

    def moyenne(self, x) -> tuple[float, float, float]:
        x = np.asarray(x, float)
        return self._ic(x.mean(), self.poids @ x / self.poids.sum(axis=1))

    def mediane(self, x) -> tuple[float, float, float]:
        x = np.asarray(x, float)
        ordre = np.argsort(x)
        cumul = self.poids[:, ordre].cumsum(axis=1)
        return self._ic(np.median(x), x[ordre][(cumul >= cumul[:, [-1]] / 2).argmax(axis=1)])

    def pente(self, x, y) -> tuple[float, float, float]:
        """Moindres carrés avec constante."""
        x, y = np.asarray(x, float), np.asarray(y, float)

        def pente(w):
            n = w.sum(axis=1)
            mx, my = w @ x / n, w @ y / n
            with np.errstate(invalid="ignore", divide="ignore"):
                return (w @ (x * y) / n - mx * my) / (w @ (x * x) / n - mx * mx)
        return self._ic(pente(np.ones((1, len(x))))[0], pente(self.poids))

    def auc(self, y, prob) -> tuple[float, float, float]:
        y, prob = np.asarray(y, bool), np.asarray(prob, float)
        gagne = (prob[y][:, None] > prob[~y]) + 0.5 * (prob[y][:, None] == prob[~y])
        pos, neg = self.poids[:, y], self.poids[:, ~y]
        with np.errstate(invalid="ignore"):
            return self._ic(gagne.mean(), ((pos @ gagne) * neg).sum(axis=1) / (pos.sum(axis=1) * neg.sum(axis=1)))


def _a_l_horizon(cas: pd.DataFrame, h: int) -> pd.DataFrame:
    """Cas évalués à l'horizon h, avec les erreurs (prévu moins réel) de chaque prévision."""
    d = cas[(cas["motif"].fillna("") == "") & cas[f"temps_reel_{h}"].notna()].copy()
    d["course"] = d["circuit"] + " " + d["annee"].astype(str)
    for nom in PREVISIONS:
        d[f"e_{nom}"] = d[f"temps_{nom}_{h}"] - d[f"temps_reel_{h}"]
        d[f"p_{nom}"] = d[f"place_{nom}_{h}"] - d[f"place_reelle_{h}"]
    d["dedans"] = d[f"temps_reel_{h}"].between(d[f"bas_{h}"], d[f"haut_{h}"]).astype(float)
    d["largeur"] = d[f"haut_{h}"] - d[f"bas_{h}"]
    d["annonce"], d["observe"] = d[f"temps_repere1_{h}"] - d[f"temps_moteur_{h}"], d["e_repere1"]
    return d


def ecart_absolu(d: pd.DataFrame, repere: str, unite: str = "e") -> tuple[int, float, float, float]:
    """Nombre de cas, puis différence moyenne d'erreur absolue, moteur moins repère, et son intervalle à 95 %."""
    d = d.dropna(subset=[f"{unite}_{repere}"])
    if d.empty:
        return 0, np.nan, np.nan, np.nan
    return len(d), *Bootstrap(d["course"]).moyenne(d[f"{unite}_moteur"].abs() - d[f"{unite}_{repere}"].abs())


def verdict(cas: pd.DataFrame) -> pd.DataFrame:
    """Les quatre conditions du protocole, à 10 tours."""
    d = _a_l_horizon(cas, VERDICT)
    c1, c3, c4 = ecart_absolu(d, "repere1"), ecart_absolu(d, "repere1", "p"), ecart_absolu(d, "repere2")
    c2 = (len(d), *Bootstrap(d["course"]).moyenne(d["dedans"]))
    oui = {True: "remplie", False: "non remplie"}
    apport = "apport démontré" if c4[3] < 0 else "aucun gain affiché" if c4[2] > 0 else "apport non démontré"
    return pd.DataFrame(
        [("C1", "erreur absolue en secondes, moteur moins repère 1", *c1, oui[c1[3] < 0]),
         ("C2", "part des temps réels dans l'intervalle à 80 %", *c2, oui[COUVERTURE[0] <= c2[1] <= COUVERTURE[1]]),
         ("C3", "erreur absolue en places, moteur moins repère 1", *c3, oui[c3[3] <= MARGE_PLACES]),
         ("C4", "erreur absolue en secondes, moteur moins repère 2", *c4, apport)],
        columns=["condition", "mesure", "cas", "valeur", "bas_95", "haut_95", "resultat"])


def resumer(cas: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Tous les tableaux publiés, à partir du seul fichier cas par cas."""
    mesures, tranches, dosage = [], [], []
    for h in HORIZONS:
        d = _a_l_horizon(cas, h)
        for nom in PREVISIONS:
            g = d.dropna(subset=[f"e_{nom}"])
            if g.empty:
                continue
            b = Bootstrap(g["course"])
            for unite, col in (("secondes", f"e_{nom}"), ("places", f"p_{nom}")):
                for mesure, v in (("erreur absolue médiane", b.mediane(g[col].abs())),
                                  ("erreur absolue moyenne", b.moyenne(g[col].abs())), ("biais médian", b.mediane(g[col]))):
                    mesures.append((h, nom, unite, mesure, len(g), *v))
        b = Bootstrap(d["course"])
        mesures += [(h, "moteur", "part", "couverture de l'intervalle à 80 %", len(d), *b.moyenne(d["dedans"])),
                    (h, "moteur", "secondes", "largeur médiane de l'intervalle", len(d), *b.mediane(d["largeur"]))]
        for repere, unite, nom in (("repere1", "e", "secondes"), ("repere2", "e", "secondes"), ("repere1", "p", "places"),
                                   ("repere2", "p", "places")):
            mesures.append((h, f"moteur moins {repere}", nom, "différence moyenne d'erreur absolue",
                            *ecart_absolu(d, repere, unite)))
    d = _a_l_horizon(cas, VERDICT)
    for nom, col in (("niveau", "niveau"), ("saison", "annee"), ("neutralisation", f"neutralisation_{VERDICT}"),
                     ("autre arrêt", f"autre_arret_{VERDICT}"), ("pneus inconnus", f"pneus_inconnus_{VERDICT}")):
        for valeur, g in d.groupby(col):
            valeur = {True: "avec", False: "sans"}.get(valeur, valeur)
            for mesure, v in (("moteur moins repère 1, secondes", ecart_absolu(g, "repere1")),
                              ("moteur moins repère 2, secondes", ecart_absolu(g, "repere2")),
                              ("moteur moins repère 1, places", ecart_absolu(g, "repere1", "p")),
                              ("couverture", (len(g), *Bootstrap(g["course"]).moyenne(g["dedans"])))):
                tranches.append((nom, valeur, mesure, *v))
    d["tranche"] = pd.cut(d["age_retire"], AGES, labels=AGES_NOMS)
    for nom, g in (("tous", d), *d.groupby("tranche", observed=True)):
        b = Bootstrap(g["course"])
        dosage.append((nom, len(g), g["annonce"].mean(), g["observe"].mean(), *b.pente(g["annonce"], g["observe"]),
                       *b.moyenne(g["annonce"] - g["observe"])))
    ic = ["bas_95", "haut_95"]
    return {"validation_verdict": verdict(cas),
            "validation_mesures": pd.DataFrame(mesures, columns=["horizon", "prevision", "unite", "mesure", "cas", "valeur", *ic]),
            "validation_tranches": pd.DataFrame(tranches, columns=["decoupe", "tranche", "mesure", "cas", "valeur", *ic]),
            "validation_dosage": pd.DataFrame(dosage, columns=[
                "age_retire", "cas", "gain_annonce_s", "gain_observe_s", "pente", *ic, "annonce_moins_observe_s",
                "ecart_bas_95", "ecart_haut_95"])}


def resumer_undercuts(u: pd.DataFrame, taux: dict[int, float]) -> pd.DataFrame:
    """Brier et aire sous la courbe du moteur, du simulateur et du taux de l'autre saison, sur les mêmes tentatives."""
    lignes = []
    u = u[u["p_moteur"].notna()].assign(p_taux=lambda x: x["annee"].map(taux), course=lambda x: x["circuit"] + x["annee"].astype(str))
    for nom, g in (("sans neutralisation", u[~u["neutralisee"]]), ("avec neutralisation", u[u["neutralisee"]])):
        if g.empty:
            continue
        b, y = Bootstrap(g["course"]), g["reussie"].astype(float)
        brier = {k: (g[f"p_{k}"] - y) ** 2 for k in ("moteur", "simulateur", "taux")}
        lignes += [(nom, f"brier {k}", len(g), *b.moyenne(v)) for k, v in brier.items()]
        lignes += [(nom, f"brier moteur moins {k}", len(g), *b.moyenne(brier["moteur"] - brier[k])) for k in ("simulateur", "taux")]
        lignes += [(nom, "réussites observées", len(g), *b.moyenne(y)), (nom, "réussites annoncées par le moteur", len(g), *b.moyenne(g["p_moteur"]))]
        if 0 < y.sum() < len(y):
            lignes += [(nom, f"aire sous la courbe, {k}", len(g), *b.auc(y, g[f"p_{k}"])) for k in ("moteur", "simulateur")]
    return pd.DataFrame(lignes, columns=["perimetre", "mesure", "tentatives", "valeur", "bas_95", "haut_95"])


def tentatives_publiees(dossier=ROOT / "docs" / "undercut" / "results") -> tuple[pd.DataFrame, dict[int, float]]:
    """Tentatives déjà évaluées par le simulateur, et taux de réussite de l'autre saison."""
    tables = {}
    for annee, nom in UNDERCUTS.items():
        t = pd.read_csv(dossier / nom)
        tables[annee] = (t[t["variante"] == "A_dans_la_saison"] if "variante" in t else t).assign(annee=annee)
    a, b = UNDERCUTS
    toutes = pd.concat(tables.values(), ignore_index=True)
    return toutes[toutes["p_sim"].notna()], {a: float(tables[b]["success"].mean()), b: float(tables[a]["success"].mean())}


def _course(args) -> tuple[list[dict], list[dict]]:
    ligne, tentatives = args
    p, trans = preparer(get_engine(), int(ligne["session_key"]), ligne["air"]), transversaux(pd.Series(ligne))
    return ([] if p.niveau == "indisponible" else cas_de_course(p, trans)), undercuts_de_course(p, trans, tentatives)


def valider(sortie=RESULTATS) -> dict[str, pd.DataFrame]:
    """Lance la validation et écrit ses résultats, tels quels."""
    par = pd.read_csv(RESULTATS / "parametres.csv")
    tentatives, taux = tentatives_publiees()
    travaux = [(r, tentatives[(tentatives["annee"] == r["annee"]) & (tentatives["circuit"] == r["circuit"])])
               for r in par.to_dict("records")]
    with ProcessPoolExecutor() as pool:
        lus = list(pool.map(_course, travaux))
    cas, u = (pd.DataFrame([x for paire in lus for x in paire[i]]) for i in (0, 1))
    tables = {"validation_cas": cas, **resumer(cas), "validation_undercuts": u,
              "validation_undercuts_resume": resumer_undercuts(u, taux)}
    for nom, t in tables.items():
        t.to_csv(sortie / f"{nom}.csv", index=False, float_format="%.10g" if nom == "validation_cas" else "%.4g")
    return tables

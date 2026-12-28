"""Fichiers du site : une course par fichier, un index et la page Fiabilité.

    python -m paddock exporter       # toutes les courses de la base depuis 2025, dans site/public/

Un fichier de course suffit à rejouer la course sans la base : heures de passage, état de la piste, pneus, gommes ramenées,
pertes aux stands et réglages de la version 2. lire() en refait les objets du moteur Python ; site/src/moteur en est le
portage. Le format est décrit par site/schemas/course.json.

site/publication.json choisit les courses publiées : "toutes", ou une liste de noms de fichier, ["2025-suzuka", "2026-austin"].
"sauf" en retire, même d'une saison à venir. Les autres ne sont pas exportées, et leurs fichiers sont retirés de
site/public/donnees/. Une course publiée mais absente de la base, ajoutée par actualiser.py, garde son fichier.
"""
import json
import math
import re
import subprocess
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from itertools import groupby
from pathlib import Path

import numpy as np
import pandas as pd

from paddock.socle.config import ROOT
from paddock.socle.db import get_engine, read_sql
from paddock.tableau.data import circuit_trace

from .calibration import RESULTATS, SAISONS_REGLAGE, preparer
from .calibration_v2 import parametrer, reglages
from .classement import classer, controler_course
from .confirmation import resume
from .course import Course
from .modele import Modele
from .moteur import Transversaux
from .moteur_v2 import ParametresV2
from .validation import COUVERTURE, MARGE_PLACES, VERDICT
from .validation_v2 import MARGE_VERSION_S, SAISONS_TEST, comparer

SITE = ROOT / "site" / "public"
PUBLICATION = ROOT / "site" / "publication.json"
PEU_DE_PILOTES = 3           # à partir de là, la page Courses dit pourquoi si peu de pilotes sont modifiables
EN_GOMME = {"S": "tendre", "M": "médium", "H": "dur", "I": "intermédiaire", "W": "pluie"}
GOMMES = {"SOFT": "S", "MEDIUM": "M", "HARD": "H", "INTERMEDIATE": "I", "WET": "W"}
ETATS = {"": ".", "GREEN": "G", "YELLOW": "Y", "VSC": "V", "SC": "S", "RED": "R"}
# OpenF1 place Kuala Lumpur à Bahreïn : le nom vient donc du circuit, pas du pays.
NOMS = {"Melbourne": "Australie", "Shanghai": "Chine", "Suzuka": "Japon", "Sakhir": "Bahreïn", "Jeddah": "Arabie saoudite",
        "Miami": "Miami", "Imola": "Émilie-Romagne", "Monte Carlo": "Monaco", "Catalunya": "Barcelone", "Montreal": "Canada",
        "Spielberg": "Autriche", "Silverstone": "Grande-Bretagne", "Spa-Francorchamps": "Belgique", "Hungaroring": "Hongrie",
        "Zandvoort": "Pays-Bas", "Monza": "Italie", "Madring": "Espagne", "Baku": "Azerbaïdjan", "Kuala Lumpur": "Malaisie",
        "Singapore": "Singapour", "Austin": "États-Unis", "Mexico City": "Mexique", "Interlagos": "Brésil",
        "Las Vegas": "Las Vegas", "Lusail": "Qatar", "Yas Marina Circuit": "Abou Dhabi",
        "Algarve International Circuit": "Portugal", "Istanbul": "Turquie"}

# Raisons du moteur, dites aux visiteurs sans vocabulaire de statistique.
EN_CLAIR = {"l'usure d'une gomme au moins n'est pas significative": "l'usure d'une gomme au moins est mal mesurée",
            "une gomme semble rajeunir (pente négative)": "une gomme semble rajeunir en roulant",
            "l'usure des pneus n'est pas estimable": "l'usure des pneus n'a pas pu être mesurée"}
SANS_USURE = "l'usure d'une de ses gommes n'a pas pu être mesurée"


def nom_de_fichier(annee: int, circuit: str) -> str:
    return f"{annee}-{re.sub(r'[^a-z0-9]+', '-', circuit.lower())}"


def _relais(course: Course, j: int, n: int) -> list:
    """Pneus relevés tour par tour, réunis tant que la gomme est la même et que l'âge se suit ; null : pneus inconnus."""
    tours = [(k, GOMMES.get(course.gomme[k, j]), None if np.isnan(course.age[k, j]) else int(course.age[k, j])) for k in range(1, n + 1)]
    out = []
    for _, g in groupby(tours, key=lambda t: (t[1], None if t[2] is None else t[2] - t[0])):
        out.append(list(next(g)))
    return out


def _pilote(course: Course, mod: Modele | None, d: str, identite: pd.Series, calculee: dict, causes: dict) -> dict:
    j = course.col(d)
    vus = np.flatnonzero(course.etat[:, j] != "")
    n = int(vus.max(initial=0))
    raison = course.raisons.get(d)
    if raison is None and mod is not None and any(p[1] not in mod.gommes for p in course.plans[d]):
        raison = SANS_USURE
    officielle = course.places.get(d)
    return {
        "code": d, "nom": identite["full_name"], "ecurie": identite["team"], "couleur": identite["team_colour"],
        "place": officielle, "classe": d in course.classes,
        "ecart_classement": {"calculee": calculee[d], "cause": causes.get(d) or None} if calculee.get(d, officielle) != officielle else None,
        "modifiable": mod is not None and raison is None, "raison": raison,
        "niveau": None if mod is None else mod.niveaux.get(d),
        "passages": [None if np.isnan(t) else round(float(t), 3) for t in course.T[1:n + 1, j]],
        "etat_piste": "".join(ETATS[e] for e in course.etat[1:n + 1, j]),
        "stands": "".join("01"[int(x)] for x in course.stands[1:n + 1, j]),
        "propres": "".join("01"[int(x)] for x in course.propre[1:n + 1, j]),
        "plan": [[int(debut), GOMMES.get(g), int(age)] for debut, g, age in course.plans[d]],
        "pneus": _relais(course, j, n),
        "penalites": [list(p) for p in course.penalites.get(d, ())]}


def en_json(engine, session_key: int) -> dict:
    s = read_sql(engine, "SELECT year, circuit, date_start FROM sessions WHERE session_key = :k", k=session_key).iloc[0]
    communs, _ = reglages(session_key, s["circuit"])
    p = preparer(engine, session_key, communs["air"])
    c, rejouable = p.course, p.niveau != "indisponible"
    par = parametrer(p) if rejouable else None
    mod = par.modele if par else None
    identites = read_sql(engine, "SELECT acronym, full_name, team, team_colour FROM drivers WHERE session_key = :k",
                         k=session_key).set_index("acronym")
    classement = classer(c)
    calculee = classement.set_index("pilote")["calculee"].to_dict()
    if "tau" in communs:         # course du réglage : ses écarts sont contrôlés et versionnés
        lus = pd.read_csv(RESULTATS / "classements.csv", keep_default_na=False)
        lus = lus[(lus["annee"] == c.annee) & (lus["circuit"] == c.circuit)]
    else:
        lus = controler_course(session_key)[1]
    causes = dict(zip(lus["pilote"], lus["cause"])) if len(lus) else {}
    out = {
        "version": 1,
        "course": {"saison": c.annee, "circuit": c.circuit, "nom": NOMS.get(c.circuit, c.circuit), "tours": c.n_tours,
                   "date": s["date_start"][:10], "trains_min": 3 if (c.circuit, c.annee) == ("Monte Carlo", 2025) else 2},
        "confiance": {"niveau": p.niveau, "raison": EN_CLAIR.get(p.raison, p.raison)},
        "modele": None, "stands": None, "saison": None,
        "liberations": list(c.liberations),
        "pilotes": [_pilote(c, mod, d, identites.loc[d], calculee, causes)
                    for d in sorted(c.pilotes, key=lambda d: (c.places.get(d, 99), d))],
        "trace": [[round(x), round(y), None if pd.isna(v) else round(v)]
                  for x, y, v in circuit_trace(engine, session_key)[["x", "y", "speed_kmh"]].itertuples(index=False)],
        "source": "OpenF1"}
    if par:
        i, a = np.ix_(mod.estimes, mod.estimes), par.autres
        out |= {
            "modele": {"gommes": [GOMMES[g] for g in mod.gommes], "moyenne": mod.m.tolist(), "estimes": mod.estimes,
                       "covariance": mod.covariance[i].tolist(),
                       "age_max": {GOMMES[g]: int(np.nanmax(c.age[c.gomme == g])) for g in mod.gommes},
                       "tau": a.tau, "sigma_file": par.sigma_file, "largeur": par.largeur},
            "stands": {"pertes": par.pertes.tolist(), "part_entree": par.part_entree},
            "saison": {"air_sale": a.air, "ratio_sc": a.ratio_sc, "ratio_vsc": a.ratio_vsc,
                       "depassement": {"moyenne": a.duel.tolist(), "covariance": a.duel_cov.tolist()}}}
    return out


def lire(f: dict) -> tuple[Course, ParametresV2 | None]:
    """Le contraire de en_json : de quoi rejouer la course avec le moteur Python, sans la base."""
    gommes, etats = {v: k for k, v in GOMMES.items()}, {v: k for k, v in ETATS.items()}
    pilotes = sorted(f["pilotes"], key=lambda p: p["code"])
    n, forme = f["course"]["tours"], (f["course"]["tours"] + 1, len(pilotes))
    T, age = np.full(forme, np.nan), np.full(forme, np.nan)
    etat, gomme = np.full(forme, "", object), np.full(forme, None, object)
    stands, propre = np.zeros(forme, bool), np.zeros(forme, bool)
    for j, p in enumerate(pilotes):
        fin = len(p["passages"])
        T[1:fin + 1, j] = [np.nan if t is None else t for t in p["passages"]]
        etat[1:fin + 1, j] = [etats[e] for e in p["etat_piste"]]
        stands[1:fin + 1, j], propre[1:fin + 1, j] = ([x == "1" for x in p[cle]] for cle in ("stands", "propres"))
        for (debut, g, a), suivant in zip(p["pneus"], [r[0] for r in p["pneus"][1:]] + [fin + 1]):
            gomme[debut:suivant, j] = gommes.get(g)
            age[debut:suivant, j] = np.nan if a is None else a + np.arange(suivant - debut)
    duree = np.full(forme, np.nan)
    duree[2:] = np.diff(T[1:], axis=0)
    c = Course(
        0, f["course"]["circuit"], f["course"]["saison"], n, [p["code"] for p in pilotes], T, duree, etat, gomme, age, propre, stands,
        plans={p["code"]: [(d, gommes.get(g), a) for d, g, a in p["plan"]] for p in pilotes},
        raisons={p["code"]: p["raison"] for p in pilotes if p["raison"]}, classes={p["code"] for p in pilotes if p["classe"]},
        propres=pd.DataFrame(), liberations=tuple(f["liberations"]),
        penalites={p["code"]: tuple(map(tuple, p["penalites"])) for p in pilotes if p["penalites"]},
        places={p["code"]: p["place"] for p in pilotes if p["place"]})
    if f["modele"] is None:
        return c, None
    m, s, a = f["modele"], f["stands"], f["saison"]
    V = np.zeros((len(m["moyenne"]),) * 2)
    V[np.ix_(m["estimes"], m["estimes"])] = m["covariance"]
    mod = Modele([gommes[g] for g in m["gommes"]], np.array(m["moyenne"]), V, m["estimes"], 0.0,
                 {p["code"]: p["niveau"] for p in pilotes if p["niveau"] is not None}, np.array([]))
    duel = a["depassement"]
    return c, ParametresV2(mod, np.array(s["pertes"]), s["part_entree"],
                           Transversaux(a["air_sale"], a["ratio_sc"], a["ratio_vsc"], m["tau"], np.array(duel["moyenne"]),
                                        np.array(duel["covariance"])), m["sigma_file"], m["largeur"])


def _table(nom: str, **choix) -> list[dict]:
    """Lignes d'un CSV du module, telles quelles ; les cases vides deviennent null."""
    t = pd.read_csv(RESULTATS / f"{nom}.csv")
    for colonne, valeur in choix.items():
        t = t[t[colonne] == valeur].drop(columns=colonne)
    return json.loads(t.to_json(orient="records", force_ascii=False))


def _derniere_saison(version: int) -> list[dict]:
    """Couverture sur les seules voitures du nouveau règlement, avec et sans neutralisation après l'arrêt."""
    cas = pd.read_csv(RESULTATS / "v2_reglage_cas.csv")
    s = comparer(cas[cas["annee"] == max(SAISONS_REGLAGE)])["situations"]
    s = s[(s["version"] == version) & s["situation"].isin(["tous", "sans neutralisation", "avec neutralisation"])]
    return json.loads(s[["situation", "cas", "couverture", "bas_95", "haut_95"]].round(4).to_json(orient="records", force_ascii=False))


def fiabilite() -> dict:
    """La page Fiabilité : tout vient des CSV versionnés, l'affichage suit les règles de docs/rejeu/protocole_v2.md."""
    choix = _table("v2_validation_choix", horizon=10)[0]
    version = int(choix["version_du_site"].split()[-1])
    conditions = {c["condition"]: c for c in _table("v2_validation_verdict", version=version)}
    dosage = {d["perimetre"]: d for d in _table("v2_validation_dosage", version=version)}["sans passage long"]
    remplie = {k: c["resultat"] in ("remplie", "apport démontré") for k, c in conditions.items()}
    cas = pd.read_csv(RESULTATS / "v2_validation_cas.csv").dropna(subset=["temps_reel_10"])
    cas["erreur_s"] = (cas["temps_v2_10"] - cas["temps_reel_10"]).round(1)
    pires = cas.loc[cas["erreur_s"].abs().sort_values(ascending=False, kind="stable").index[:10],
                    ["annee", "circuit", "pilote", "tour_entree", "erreur_s"]]
    # Ce qui s'est passé dans chacun de ces cas a été cherché à la main dans les messages et les passages aux stands.
    pires = pires.merge(pd.read_csv(RESULTATS / "v2_validation_pires_causes.csv"), how="left", validate="one_to_one")
    pires["course"] = pires["circuit"].map(NOMS)
    courses = _table("v2_validation_courses", version=version)
    for c in courses:
        circuit, annee = c["course"].rsplit(" ", 1)
        c |= {"nom": NOMS[circuit], "annee": int(annee)}
    return {
        "version": 1,
        "regles": {"horizon": VERDICT, "intervalle": 0.8, "couverture": list(COUVERTURE), "marge_places": MARGE_PLACES,
                   "marge_version_s": MARGE_VERSION_S},
        "version_1": {"saisons": list(SAISONS_REGLAGE), "conditions": _table("validation_verdict")},
        "affichage": {"moteur": version, "gain_en_secondes": remplie["C1"] and conditions["C4"]["bas_95"] <= 0, "place": remplie["C3"],
                      "intervalle": 0.8 if remplie["C2"] else conditions["C2"]["valeur"],
                      "couverture_mesuree": conditions["C2"]["valeur"], "apport_du_modele": conditions["C4"]["resultat"],
                      "gains_exageres": dosage["haut_95"] < 1},
        "validation": {"saisons": list(SAISONS_TEST), "conditions": {v: _table("v2_validation_verdict", version=v) for v in (1, 2)},
                       "choix": choix, "mesures": _table("v2_validation_mesures", version=version),
                       "situations": _table("v2_validation_situations", version=version),
                       "dosage": _table("v2_validation_dosage", version=version),
                       "sans_spa_2023": _table("v2_validation_sans_spa_conditions", version=version),
                       "courses": courses,
                       "pires_cas": json.loads(pires.to_json(orient="records", force_ascii=False))},
        "reglage": {"saisons": list(SAISONS_REGLAGE), "conditions": _table("v2_reglage_verdict", version=version),
                    "situations": _table("v2_reglage_situations", version=version),
                    "derniere_saison": _derniere_saison(version)},
        "confirmation": resume()}


def ecrire(chemin: Path, contenu: dict) -> int:
    texte = json.dumps(contenu, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    chemin.write_text(texte + "\n")
    return len(texte.encode())


def proche(a, b) -> bool:
    """Même contenu. Le dernier chiffre d'une régression change d'un processeur à l'autre : ce n'est pas une correction."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(proche(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(proche, a, b))
    if isinstance(a, float) or isinstance(b, float):
        return isinstance(a, (int, float)) and isinstance(b, (int, float)) and math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-12)
    return a == b


def publiable(nom: str, publication: dict) -> bool:
    choix = publication["courses"]
    return (choix == "toutes" or nom in choix) and nom not in publication.get("sauf", [])


def publiees(noms: list[str], publication: dict) -> list[str]:
    """Les courses à publier, dans l'ordre de noms ; un nom mal écrit est une erreur, sinon la course resterait en ligne."""
    choix = publication["courses"]
    if inconnues := sorted({*publication.get("sauf", []), *(choix if choix != "toutes" else [])} - set(noms)):
        raise ValueError(f"site/publication.json : course inconnue, {', '.join(inconnues)}")
    return [n for n in noms if publiable(n, publication)]


def expliquer(f: dict) -> str | None:
    """Pourquoi si peu de pilotes sont modifiables dans une course rejouable ; None s'il y en a assez."""
    if f["modele"] is None or sum(p["modifiable"] for p in f["pilotes"]) > PEU_DE_PILOTES:
        return None
    raison, n = Counter(p["raison"] for p in f["pilotes"] if p["raison"]).most_common(1)[0]
    if raison != SANS_USURE:
        return f"{n} pilotes : {raison}"
    vues = {t[1] for p in f["pilotes"] if p["raison"] == SANS_USURE for t in p["plan"]}
    gommes = " ou ".join(EN_GOMME[g] for g in EN_GOMME if g in vues - set(f["modele"]["gommes"]))
    return f"{n} pilotes ont roulé en {gommes}, une gomme dont l'usure n'a pas pu être mesurée"


def ligne_index(f: dict) -> dict:
    c = f["course"]
    return {"fichier": nom_de_fichier(c["saison"], c["circuit"]), **{k: c[k] for k in ("saison", "circuit", "nom", "date", "tours")},
            **f["confiance"], "modifiables": sum(p["modifiable"] for p in f["pilotes"]), "explication": expliquer(f)}


def ecrire_index(dossier: Path, courses: list[dict], commit: str, jour: date) -> None:
    """genere_le : la page Courses l'affiche comme date de dernière mise à jour."""
    courses = sorted(courses, key=lambda c: c["date"])
    ecrire(dossier / "index.json", {"version": 1, "genere_le": jour.isoformat(), "commit": commit, "courses": courses})


def _exporter(args) -> tuple[dict, int]:
    session_key, sortie = args
    f = json.loads(json.dumps(en_json(get_engine(), session_key)))
    ligne = ligne_index(f)
    chemin = sortie / "donnees" / f"{ligne['fichier']}.json"
    if chemin.exists() and proche(json.loads(chemin.read_text()), f):       # écrit par GitHub, il diffère au dernier chiffre
        return ligne, chemin.stat().st_size
    return ligne, ecrire(chemin, f)


def exporter(sortie: Path = SITE) -> pd.DataFrame:
    dossier = sortie / "donnees"
    dossier.mkdir(parents=True, exist_ok=True)
    s = read_sql(get_engine(), "SELECT session_key, year, circuit FROM sessions WHERE year >= :a ORDER BY date_start", a=min(SAISONS_REGLAGE))
    s.index = [nom_de_fichier(*x) for x in zip(s["year"], s["circuit"])]
    index = dossier / "index.json"
    deja = {c["fichier"]: c for c in json.loads(index.read_text())["courses"]} if index.exists() else {}
    ailleurs = [n for n in deja if n not in s.index and (dossier / f"{n}.json").exists()]
    choisies = publiees([*s.index, *ailleurs], json.loads(PUBLICATION.read_text()))
    for f in dossier.glob("*.json"):
        if f.stem not in choisies:
            f.unlink()
    with ProcessPoolExecutor() as pool:
        lus = list(pool.map(_exporter, [(int(k), sortie) for n, k in s["session_key"].items() if n in choisies]))
    commit = subprocess.run(["git", "log", "-1", "--format=%h", "--", "src/paddock"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    ecrire_index(dossier, [ligne for ligne, _ in lus] + [deja[n] for n in ailleurs if n in choisies], commit, date.today())
    ecrire(sortie / "fiabilite.json", fiabilite())
    return pd.DataFrame([ligne | {"octets": octets} for ligne, octets in lus])


def main() -> None:
    t = exporter()
    print(t.drop(columns=["raison", "nom", "explication"]).to_string(index=False))
    print(f"{len(t)} courses, {t['octets'].sum() / 1000:.0f} Ko en tout, la plus lourde {t['octets'].max() / 1000:.1f} Ko")
    if sans := sorted(set(t["circuit"]) - set(NOMS)):
        print("Circuits sans nom français, à ajouter à NOMS :", ", ".join(sans))


if __name__ == "__main__":
    main()

"""Versions 1 et 2 sur les mêmes arrêts et avec les mêmes repères, selon docs/rejeu/protocole_v2.md.

Le même code sert deux fois : sur 2025 et 2026, où il montre l'effet du réglage (chaque course réglée sans elle, mais la
forme des changements choisie en les regardant), puis sur 2023 et 2024, où il jugera la version 2.
"""
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from paddock.socle.db import get_engine, read_sql

from .calibration import RESULTATS, preparer, transversaux
from .calibration_v2 import NIVEAUX, lire_v2
from .moteur_v2 import PARAMETRES
from .validation import HORIZONS, VERDICT, Bootstrap, _a_l_horizon, cas_de_course, resumer

SAISONS_TEST = (2023, 2024)
MARGE_VERSION_S = 0.1        # la version 2 est choisie si elle ne fait pas pire que la 1 de plus de cette marge
COLONNES = {"temps_moteur": "temps_v2", "place_moteur": "place_v2", "bas": "bas_v2", "haut": "haut_v2"}


def vue(cas: pd.DataFrame, version: int) -> pd.DataFrame:
    """Les cas tels que les lit validation.py, avec les prévisions de la version voulue."""
    if version == 1:
        return cas
    return cas.assign(**{f"{a}_{h}": cas[f"{b}_{h}"] for a, b in COLONNES.items() for h in HORIZONS})


def choix(cas: pd.DataFrame) -> pd.DataFrame:
    """Erreur absolue moyenne en secondes, version 2 moins version 1 ; la décision se prend à 10 tours."""
    lignes = []
    for h in HORIZONS:
        a, b = _a_l_horizon(vue(cas, 1), h), _a_l_horizon(vue(cas, 2), h)
        v = Bootstrap(a["course"]).moyenne(b["e_moteur"].abs() - a["e_moteur"].abs())
        decision = "" if h != VERDICT else "version 2" if v[2] <= MARGE_VERSION_S else "version 1"
        lignes.append((h, len(a), *v, decision))
    return pd.DataFrame(lignes, columns=["horizon", "cas", "v2_moins_v1_s", "bas_95", "haut_95", "version_du_site"])


def _dosage(d: pd.DataFrame) -> tuple:
    b = Bootstrap(d["course"])
    return len(d), d["annonce"].mean(), d["observe"].mean(), *b.pente(d["annonce"], d["observe"])


def comparer(cas: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Tous les tableaux du protocole de la version 2, à partir du fichier cas par cas."""
    tables: dict[str, list] = {"verdict": [], "mesures": [], "dosage": [], "situations": []}
    for version in (1, 2):
        r = resumer(vue(cas, version))
        for nom in ("verdict", "mesures"):
            tables[nom].append(r[f"validation_{nom}"].assign(version=version))
        d = _a_l_horizon(vue(cas, version), VERDICT)
        long, neutre = (d[f"{c}_{VERDICT}"].astype(bool) for c in ("passage_long", "neutralisation"))
        vsc = d[f"vsc_seule_{VERDICT}"].astype(bool)
        ages = r["validation_dosage"].rename(columns={"age_retire": "perimetre"})[
            ["perimetre", "cas", "gain_annonce_s", "gain_observe_s", "pente", "bas_95", "haut_95"]]
        sans = pd.DataFrame([("sans passage long", *_dosage(d[~long]))], columns=ages.columns)
        tables["dosage"].append(pd.concat([ages, sans]).assign(version=version))
        solide = d["niveau"] == "solide"
        for nom, g in (("tous", d), ("solide", d[solide]), ("fragile", d[~solide]), ("sans neutralisation", d[~neutre]),
                       ("avec neutralisation", d[neutre]), ("dont VSC seule", d[vsc]),
                       ("dont safety car ou drapeau rouge", d[neutre & ~vsc]), ("sans les VSC seules", d[~vsc]), ("solide, sans neutralisation", d[solide & ~neutre]),
                       ("solide, avec neutralisation", d[solide & neutre]), ("fragile, sans neutralisation", d[~solide & ~neutre]),
                       ("fragile, avec neutralisation", d[~solide & neutre])):
            if len(g):
                b = Bootstrap(g["course"])
                tables["situations"].append(pd.DataFrame([(version, nom, len(g), *b.moyenne(g["dedans"]), g["largeur"].median(),
                                                           *b.moyenne(g["e_moteur"].abs()))], columns=[
                    "version", "situation", "cas", "couverture", "bas_95", "haut_95", "largeur_mediane_s", "erreur_moyenne_s",
                    "erreur_bas_95", "erreur_haut_95"]))
    return {nom: pd.concat(t, ignore_index=True) for nom, t in tables.items()} | {"choix": choix(cas)}


def _course(args) -> list[dict]:
    ligne, reglage = args
    p = preparer(get_engine(), int(ligne["session_key"]), ligne["air"])
    if p.niveau == "indisponible":
        return []
    return cas_de_course(p, transversaux(pd.Series(ligne | {"tau": ligne.get("tau", ligne.get(f"tau_{p.niveau}"))})),
                         lire_v2(pd.Series(reglage), p.niveau))


def evaluer(lignes: list[tuple[dict, dict]]) -> pd.DataFrame:
    """Un cas par arrêt. lignes : paramètres de la version 1 et réglage de la version 2 de chaque course."""
    with ProcessPoolExecutor() as pool:
        return pd.DataFrame([x for cas in pool.map(_course, lignes) for x in cas])


def lignes_figees(sessions: pd.DataFrame, communs: pd.DataFrame, reglage: dict) -> list[tuple[dict, dict]]:
    """Paramètres de chaque course de 2023 et 2024 : ceux de son circuit, ou d'un circuit inconnu ; un seul réglage v2."""
    par_circuit = communs.set_index("circuit")
    return [(par_circuit.loc[r.circuit if r.circuit in par_circuit.index else "inconnu"].to_dict()
             | {"session_key": int(r.session_key), "circuit": r.circuit, "annee": int(r.year)}, reglage)
            for r in sessions.itertuples()]


def valider_v2(sortie=RESULTATS) -> dict[str, pd.DataFrame]:
    """La validation de la version 2, sur la base à part de 2023 et 2024 (DATABASE_URL). À lancer une seule fois."""
    sessions = read_sql(get_engine(), "SELECT session_key, circuit, year FROM sessions ORDER BY date_start")
    if set(sessions["year"]) != set(SAISONS_TEST):
        raise ValueError(f"base attendue : les saisons {SAISONS_TEST}, seules ; trouvé {sorted(set(sessions['year']))}")
    communs = pd.read_csv(RESULTATS / "parametres_2023_2024.csv")
    reglage = pd.read_csv(RESULTATS / "parametres_v2.csv").set_index("circuit").loc["toutes"].to_dict()
    cas = evaluer(lignes_figees(sessions, communs, reglage))
    tables = {"cas": cas, **comparer(cas)}
    for nom, t in tables.items():
        t.to_csv(sortie / f"v2_validation_{nom}.csv", index=False, float_format="%.10g" if nom == "cas" else "%.4g")
    return tables


def _etape(ligne: dict, reglage: dict, rang: int) -> dict:
    """Réglage limité aux premiers changements : 1 la file, 2 l'incertitude en plus, 3 les gommes ramenées en plus."""
    if rang < 3:             # une dispersion immense entre courses laisse les gommes telles que mesurées
        reglage = reglage | {f"dispersion_{n}": 1e3 for n in PARAMETRES} | {f"tau_{n}": ligne["tau"] for n in NIVEAUX}
    if rang < 2:
        reglage = reglage | {f"{nom}_{n}": v for nom, v in (("sigma_file", 0.0), ("largeur", 1.0)) for n in NIVEAUX}
    return reglage


def etapes(cas_par_etape: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Ce qu'apporte chaque changement à 10 tours, ajouté aux précédents ; première ligne : version 1."""
    lignes, base = [], None
    for nom, cas in cas_par_etape.items():
        d = _a_l_horizon(vue(cas, 1 if base is None else 2), VERDICT)
        b, neutre = Bootstrap(d["course"]), d[f"neutralisation_{VERDICT}"].astype(bool)
        base = d["e_moteur"].abs() if base is None else base
        g = d[~d[f"passage_long_{VERDICT}"].astype(bool)]
        lignes.append((nom, len(d), d["e_moteur"].abs().mean(), *b.moyenne(d["e_moteur"].abs() - base),
                       *b.moyenne(d["dedans"]), d["dedans"][neutre].mean(),
                       d["dedans"][(d["niveau"] == "fragile") & ~neutre].mean(),
                       *Bootstrap(g["course"]).pente(g["annonce"], g["observe"])))
    return pd.DataFrame(lignes, columns=[
        "etape", "cas", "erreur_moyenne_s", "moins_v1_s", "moins_v1_bas_95", "moins_v1_haut_95", "couverture", "couverture_bas_95",
        "couverture_haut_95", "couverture_avec_neutralisation", "couverture_fragile_sans_neutralisation",
        "dosage_sans_passage_long", "dosage_bas_95", "dosage_haut_95"])


def effet_du_reglage(sortie=RESULTATS) -> dict[str, pd.DataFrame]:
    """2025 et 2026, chaque course réglée sans elle. Ce n'est pas une validation."""
    v1, v2 = (pd.read_csv(RESULTATS / f"{nom}.csv") for nom in ("parametres", "parametres_v2"))
    reglages, courses = v2.set_index("session_key").to_dict("index"), v1.to_dict("records")
    file, incertitude, cas = (evaluer([(r, _etape(r, reglages[r["session_key"]], rang)) for r in courses]) for rang in (1, 2, 3))
    tables = {"cas": cas, **comparer(cas), "etapes": etapes({
        "version 1": cas, "1. file avec tours de retard": file, "2. et incertitude": incertitude, "3. et gommes ramenées": cas})}
    for nom, t in tables.items():
        t.to_csv(sortie / f"v2_reglage_{nom}.csv", index=False, float_format="%.10g" if nom == "cas" else "%.4g")
    return tables

"""Confirmation du moteur figé sur les courses de 2027, selon docs/rejeu/protocole_2027.md. Rien n'est réglé ici.

confirmation_2027_cas.csv : un cas par arrêt, ajouté course par course par actualiser.py.
confirmation_2027.csv : les quatre conditions sur tous les cas, sans verdict.
confirmation_2027_verdict.csv : écrit une seule fois, quand les courses closes atteignent MIN_CAS cas.
"""
import json
from pathlib import Path

import pandas as pd

from .calibration import RESULTATS, Prete, transversaux
from .calibration_v2 import lire_v2, reglages
from .validation import VERDICT, _a_l_horizon, cas_de_course, verdict
from .validation_v2 import vue

SAISON = 2027
MIN_CAS, MIN_COURSES = 400, 5
CAS, CUMUL, FINAL = (f"confirmation_{SAISON}{x}.csv" for x in ("_cas", "", "_verdict"))


def evaluer(p: Prete) -> pd.DataFrame:
    """Un cas par arrêt sous drapeau vert, prévu avec les paramètres figés ; vide si la course n'est pas rejouable."""
    if p.niveau == "indisponible":
        return pd.DataFrame()
    communs, reglage = reglages(p.course.session_key, p.course.circuit)
    return pd.DataFrame(cas_de_course(p, transversaux(communs, p.niveau), lire_v2(reglage, p.niveau)))


def lire_cas(dossier: Path = RESULTATS) -> pd.DataFrame:
    chemin = dossier / CAS
    return pd.read_csv(chemin) if chemin.exists() else pd.DataFrame(columns=["annee", "circuit"])


def ajouter(cas: pd.DataFrame, annee: int, circuit: str, dossier: Path = RESULTATS) -> None:
    """Remplace les cas de cette course, puis refait les chiffres cumulés."""
    avant = lire_cas(dossier)
    morceaux = [x for x in (avant[(avant["annee"] != annee) | (avant["circuit"] != circuit)], cas) if len(x)]
    if not morceaux:
        return
    pd.concat(morceaux, ignore_index=True).to_csv(dossier / CAS, index=False, float_format="%.10g")
    tous = _a_dix_tours(lire_cas(dossier))
    if tous["course"].nunique() >= MIN_COURSES:
        verdict(tous).drop(columns="resultat").to_csv(dossier / CUMUL, index=False, float_format="%.4g")
    else:
        (dossier / CUMUL).unlink(missing_ok=True)


def _a_dix_tours(cas: pd.DataFrame) -> pd.DataFrame:
    """Les cas qui comptent, avec les prévisions de la version 2."""
    return _a_l_horizon(vue(cas, 2), VERDICT) if len(cas) else cas.assign(course=None)


def rendre_verdict(closes: set[tuple[int, str]], dossier: Path = RESULTATS) -> bool:
    """Le verdict, une seule fois, sur les courses closes : (annee, circuit). Vrai s'il vient d'être rendu."""
    if (dossier / FINAL).exists():
        return False
    cas = lire_cas(dossier)
    d = _a_dix_tours(cas[[c in closes for c in zip(cas["annee"], cas["circuit"])]])
    if len(d) < MIN_CAS:
        return False
    verdict(d).assign(courses=d["course"].nunique()).to_csv(dossier / FINAL, index=False, float_format="%.4g")
    return True


def resume(dossier: Path = RESULTATS) -> dict:
    """Ce qu'en dit la page Fiabilité."""
    def table(nom):
        return json.loads(pd.read_csv(dossier / nom).to_json(orient="records", force_ascii=False)) if (dossier / nom).exists() else []
    d = _a_dix_tours(lire_cas(dossier))
    return {"saison": SAISON, "cas_minimum": MIN_CAS, "courses_minimum": MIN_COURSES, "cas": len(d), "courses": int(d["course"].nunique()),
            "cumul": table(CUMUL), "verdict": table(FINAL)}

"""Tendance de course 2025 contre 2026 : retrouve un écart connu, et ignore les courses mouillées."""
import runpy

import numpy as np
import pandas as pd
import pytest

from paddock.socle.config import ROOT

script = runpy.run_path(str(ROOT / "scripts" / "comparer_tendance_saisons.py"))


def _course(annee, circuit, tendance, total=50):
    """10 pilotes, un arrêt décalé, pente de 0,05 s par tour d'âge et tendance donnée par numéro de tour."""
    rng = np.random.default_rng(0)
    lignes = []
    for d in range(10):
        arret = 18 + d
        for n in range(2, total + 1):
            age = n - 1 if n <= arret else n - arret - 1
            lignes.append({"year": annee, "circuit": circuit, "total_laps": total, "driver": f"P{d}", "lap_number": n,
                           "compound": "MEDIUM" if n <= arret else "HARD", "tyre_age": age,
                           "stint_id": f"P{d}-{int(n > arret)}",
                           "fuel_corr_s": 90 + 0.05 * age + tendance * n + rng.normal(0, 0.02)})
    return pd.DataFrame(lignes)


def test_ecart_de_tendance_retrouve_sur_les_courses_seches():
    tours = pd.concat([_course(2025, "Sec", -0.06), _course(2026, "Sec", -0.04),
                       _course(2025, "Pluie", -0.06), _course(2026, "Pluie", 0.9)])
    t = script["tendances"](tours, mouillees={(2026, "Pluie")}, avant=2025, apres=2026)
    assert t["circuit"].tolist() == ["Sec"]
    assert t["ecart_s"].item() == pytest.approx(0.02 * 50, abs=0.05)

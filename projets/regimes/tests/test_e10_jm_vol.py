"""Tests d'E10, sur données simulées uniquement : jamais sur la période de test (protocole non validé)."""
from types import SimpleNamespace

import pandas as pd
import pytest

from experiences.audit_signaux import marche_simule
from experiences.e09_replication import charger_marche, verdict_h9
from experiences.e10_jm_vol import (BH, GARDEES, NOUVEAUX, PROTOCOLE, evaluer, positions, protocole_valide,
                                    verdict_global)
from experiences.marches import MARCHES, RESERVES

FIN_SIMULE = "2010-04-30"


@pytest.fixture(scope="module")
def marche() -> pd.DataFrame:
    return marche_simule(graine=3)


def test_extraction_seulement_les_variantes_du_protocole(marche):
    r = marche["ret"].loc["2008-01-01":FIN_SIMULE]
    assert list(positions(marche, FIN_SIMULE, r)) == [BH, *GARDEES]


def test_evaluation_complete_sur_marche_simule(marche):
    metr, ecarts, _ = evaluer("SIM", marche, FIN_SIMULE)
    assert {l["variante"] for l in metr} == {BH, *GARDEES}
    assert len(ecarts) == 2 * 3 and all(l["groupe"] == "déjà vu" for l in ecarts)   # 2 comparaisons × 3 coûts
    assert all(l["dd_ic_bas"] <= l["ecart_dd"] <= l["dd_ic_haut"] for l in ecarts)


def test_regle_de_h9_cas_limites():
    l = lambda dd, sh: SimpleNamespace(dd_ic_bas=dd, sh_ic_bas_20=sh)
    assert verdict_h9(l(0.001, -0.5)) == "non réfutée"       # IC du drawdown entièrement > 0
    assert verdict_h9(l(0.0, -0.1)) == "réfutée"             # IC qui touche zéro : pas significatif
    assert verdict_h9(l(-0.05, 0.02)) == "non concluant"     # drawdown non significatif, Sharpe significatif
    assert verdict_h9(l(-0.05, 0.0)) == "réfutée"


def test_decision_sur_3_marches():
    assert verdict_global(["non réfutée", "non réfutée", "réfutée"]) == "non réfutée"
    assert verdict_global(["réfutée", "réfutée", "non réfutée"]) == "réfutée"
    assert verdict_global(["non réfutée", "réfutée", "non concluant"]) == "non concluant"


def test_cac_toujours_reserve_et_nouveaux_marches_declares():
    assert "CAC" in RESERVES and not RESERVES & set(NOUVEAUX)
    assert set(NOUVEAUX) <= set(MARCHES)
    with pytest.raises(ValueError):
        charger_marche("CAC")


def test_verrou_de_validation():
    assert not protocole_valide("Statut : en attente de la validation finale de Victor.")
    assert protocole_valide("Statut : validé par Victor le 20/12/2026.")
    assert PROTOCOLE.exists()

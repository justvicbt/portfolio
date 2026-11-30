"""Chaque page se charge sans erreur (AppTest), sur la base de test et sur la vraie base si elle existe."""
import pytest
from streamlit.testing.v1 import AppTest

from paddock.socle.db import chemin_base
from paddock.tableau.config import ROOT

APP = ROOT / "src" / "paddock" / "tableau" / "app.py"
PAGES = ["vue_ensemble", "rythme_pneus", "meteo_piste", "duel", "strategie", "qualite"]


def run_page(page: str, year: int | None = None, sk: int | None = None) -> AppTest:
    at = AppTest.from_file(str(APP), default_timeout=120)
    at.run()
    if page != PAGES[0]:
        at.switch_page(f"pages/{page}.py")
        at.run()
    if sk is not None:
        at.sidebar.selectbox("saison").set_value(year)
        at.run()
        at.sidebar.selectbox("course").set_value(sk)
        at.run()
    return at


@pytest.mark.parametrize("page", PAGES)
def test_page_loads_on_synthetic_db(page, synthetic_db, monkeypatch):
    monkeypatch.setenv("TABLEAU_DB", str(synthetic_db))
    at = run_page(page)
    assert not at.exception, at.exception
    assert at.title


@pytest.mark.skipif(not chemin_base().exists(), reason="base Paddock absente (lancer python -m paddock charger)")
@pytest.mark.parametrize("page", PAGES)
def test_page_loads_on_real_db_for_every_race(page, monkeypatch):
    monkeypatch.delenv("TABLEAU_DB", raising=False)
    from paddock.tableau import data
    from paddock.tableau.config import get_engine
    sessions = data.sessions(get_engine())
    for r in sessions.itertuples():
        at = run_page(page, r.year, r.session_key)
        assert not at.exception, (r.year, r.circuit, at.exception)
        assert at.sidebar.selectbox("course").value == r.session_key

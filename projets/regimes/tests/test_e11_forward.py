"""Tests d'E11 (forward test), sur données simulées uniquement : rien n'est téléchargé."""
import numpy as np
import pandas as pd
import pytest

from experiences.audit_signaux import marche_simule
from experiences.e03_placebo import rendements
from experiences.e04_reference import appliquer, poids_vol
from experiences.e11_forward import (CIBLE, COUT, PROTOCOLE, SEANCES, controler, limite_en_direct,
                                     nouvelles_lignes, poids_forward, portefeuille, protocole_valide)
from outils.anticipation import verifier_anticipation

VIDE = pd.DataFrame(columns=["date", "close", "poids", "calcule_le", "limite", "en_direct", "version", "brut",
                             "empreinte"])


@pytest.fixture(scope="module")
def marche() -> pd.DataFrame:
    return marche_simule(graine=11, n=600)


def test_poids_sans_anticipation_toutes_les_dates(marche):
    r = verifier_anticipation(lambda d: poids_forward(d["close"]), marche, chauffe=30, max_dates=600)
    assert not r.fuite and not r.erreurs, str(r)


def test_du_test_poids_normalise_sur_toute_la_serie_signale(marche):
    def fautif(d):                               # cible = médiane de TOUTE la série, futur compris
        ret = d["close"].pct_change().dropna()
        vol = np.sqrt(ret.pow(2).ewm(span=20).mean() * 252)
        return (vol.median() / vol).clip(upper=1.0)
    assert verifier_anticipation(fautif, marche, chauffe=30).fuite


def test_poids_identique_a_e04(marche):
    ret = marche["close"].pct_change().dropna()
    pd.testing.assert_series_equal(poids_forward(marche["close"]), poids_vol(ret, CIBLE))


def test_limite_en_direct_a_16h_new_york():
    vendredi = pd.Timestamp("2026-12-18")
    limite = limite_en_direct(vendredi)
    assert limite == pd.Timestamp("2026-12-21 16:00", tz="America/New_York")     # lundi suivant
    assert limite == pd.Timestamp("2026-12-21 22:00", tz="Europe/Paris")


def test_journal_sans_doublon_et_seance_rattrapee(marche):
    close, poids = marche["close"], poids_forward(marche["close"])
    d0, d1, d2 = poids.index[-3:]
    matin = lambda d: limite_en_direct(d) - pd.Timedelta(hours=10)
    j = nouvelles_lignes(VIDE, close.loc[:d0], poids.loc[:d0], matin(d0), "v", "b0", "e0", debut=d0)
    assert list(j["date"]) == [d0] and j["en_direct"].all()
    assert nouvelles_lignes(j, close.loc[:d0], poids.loc[:d0], matin(d0), "v", "b0", "e0").empty  # même jour
    tard = limite_en_direct(d1) + pd.Timedelta(hours=1)          # d1 oublié, rattrapé avec d2
    j2 = nouvelles_lignes(j, close, poids, tard, "v", "b2", "e2")
    assert list(j2["date"]) == [d1, d2] and list(j2["en_direct"]) == [False, True]


def test_journal_limite_a_40_seances(marche):
    close, poids = marche["close"], poids_forward(marche["close"])
    debut = poids.index[-60]
    j = nouvelles_lignes(VIDE, close, poids, pd.Timestamp.now(tz="Europe/Paris"), "v", "b", "e", debut=debut)
    assert len(j) == SEANCES


def test_ecart_explique_par_une_revision_et_test_du_test(marche):
    close, poids = marche["close"], poids_forward(marche["close"])
    d = poids.index[-5]
    j = nouvelles_lignes(VIDE, close, poids, pd.Timestamp.now(tz="Europe/Paris"), "v", "brut0", "e", debut=d)
    assert (controler(j, poids, close, {"brut0": close})["statut"] == "ok").all()
    revise = close.copy()
    revise.iloc[-10] *= 1.01                                     # Yahoo corrige une clôture passée
    statut = controler(j, poids_forward(revise), revise, {"brut0": close})["statut"]
    assert statut.str.startswith("expliqué").all()
    faux = j.copy()
    faux.loc[0, "poids"] += 0.01                                 # poids faux à données égales
    assert controler(faux, poids, close, {"brut0": close})["statut"].iloc[0] == "non expliqué"
    assert controler(j, poids_forward(revise), revise, {})["statut"].iloc[0] == "non expliqué"  # brut perdu


def test_portefeuille_comme_le_backtest(marche):
    close = marche["close"]
    poids = poids_forward(close)
    debut = poids.index[-50]
    pf = portefeuille(poids, close, debut)
    ret = close.pct_change().dropna().loc[debut:]
    w = poids.where(poids.index >= debut, 0.0)
    attendu = rendements(appliquer(w, ret), ret.values, COUT)[0]
    np.testing.assert_allclose(pf["net"].values, attendu)
    assert pf["position"].iloc[:2].eq(0).all() and pf["position"].iloc[2] == pytest.approx(poids.loc[debut])
    assert pf["drawdown"].max() <= 0


def test_verrou_de_validation():
    assert not protocole_valide("**Statut : en attente de la validation finale de Victor.")
    assert protocole_valide("**Statut : validé par Victor le 21/12/2026.")
    assert PROTOCOLE.exists()

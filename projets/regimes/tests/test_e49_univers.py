"""Tests de la règle d'univers d'E49, sur séries inventées : défauts, ancienneté, remplaçants, verrou, rapport sans rendement."""
import numpy as np
import pandas as pd
import pytest
import requests

from experiences import e49_univers as u


def serie(debut="1990-01-02", fin="2007-12-31", graine=0):
    j = pd.bdate_range(debut, fin)
    return pd.Series(100 * np.exp(np.cumsum(np.random.default_rng(graine).normal(0, 0.01, len(j)))), index=j)


def test_serie_saine_gardee_et_crise_non_annulee_aussi():
    p = serie()
    assert u.controler("AEX", p)["raison"] == ""
    p.iloc[3000:] *= 0.7                                                   # krach de 30 % qui ne s'annule pas : gardé
    f = u.controler("AEX", p)
    assert f["raison"] == "" and f["debut_retenu"] == p.index[0].date() and f["sauts annulés"] == 0


@pytest.mark.parametrize("genre, casser, decalage", [
    ("prix non positifs", lambda p, i: p.where(np.arange(len(p)) != i, 0.0), 1),
    ("sauts annulés", lambda p, i: p.where(np.arange(len(p)) != i, p * 1.3), 1),
    ("clôtures identiques", lambda p, i: p.where((np.arange(len(p)) <= i - 5) | (np.arange(len(p)) > i), p.iloc[i - 5]), 1),
    ("changements d'unité", lambda p, i: p.where(np.arange(len(p)) < i, p / 10), 0),
    ("trous", lambda p, i: p.drop(p.index[i - 15:i]), 0)])
def test_defaut_localise_la_serie_repart_apres(genre, casser, decalage):
    p = serie()
    f = u.controler("AEX", casser(p, 1000))
    assert f[genre] >= 1 and f["raison"] == "" and f["debut_retenu"] == p.index[1000 + decalage].date()
    f = u.controler("AEX", casser(p, 3000))                                # défaut en 2001 : moins de 10 ans après
    assert f["raison"] == "moins de 10 ans de données avant 2008 après le dernier défaut"


def test_anciennete_et_controles_d_ensemble():
    assert u.controler("AEX", serie("1997-12-31"))["raison"] == ""
    assert u.controler("AEX", serie("1998-01-01"))["raison"] == "moins de 10 ans de données avant 2008"
    assert u.controler("AEX", pd.Series(dtype=float))["raison"].startswith("aucune donnée")
    p = serie()
    assert "séances en 2003" in u.controler("AEX", p[~((p.index.year == 2003) & (p.index.dayofweek == 4))])["raison"]
    q = p.copy(); q.iloc[1::20] = q.iloc[0::20].to_numpy()[:len(q.iloc[1::20])]
    assert "variations nulles" in u.controler("AEX", q)["raison"]
    assert "en double" in u.controler("AEX", pd.concat([p, p.iloc[:6]]).sort_index())["raison"]
    assert u.controler("BOVESPA", p)["debut_retenu"] == pd.Timestamp("1994-07-01").date()


def test_remplacants_dans_l_ordre_et_seulement_si_besoin():
    lus = []
    def lire(code, absents=()):
        lus.append(code)
        return pd.Series(dtype=float) if code in absents else serie()
    f, s = u.choisir(lire)
    assert list(s) == list(u.PRINCIPALE) and lus == list(u.PRINCIPALE) and [x["raison"] for x in f[8:]] == ["remplaçant non consulté"] * 4
    lus.clear()
    _, s = u.choisir(lambda c: lire(c, ("OMXS30", "STI")))
    assert len(s) == 8 and "SENSEX" in s and "STI" in lus and "JKSE" not in lus


def test_verrou(monkeypatch, tmp_path):
    appels = []
    monkeypatch.setattr(u, "obtenir", lambda url, **k: appels.append(url) or {"chart": {"result": None}})
    monkeypatch.setattr(u, "PROTOCOLE", tmp_path / "p.md")
    u.PROTOCOLE.write_text("- **Statut : en attente de la validation de Victor.**\nAttendu : « - **Statut : validé par Victor le 01/01/2027.** »")
    with pytest.raises(ValueError, match="Refus"):
        u.telecharger("AEX", "2008-01-01")
    assert not appels and u.telecharger("AEX").empty
    assert appels[0].endswith("period1=631152000&period2=1199145600&interval=1d")      # coupé au 01/01/2008 à 0 h UTC
    u.PROTOCOLE.write_text("- **Statut : validé par Victor le 01/01/2027.**\n")
    u.telecharger("AEX", "2008-01-01")
    assert len(appels) == 2


@pytest.mark.parametrize("code, vide", [(404, True), (400, True), (401, False), (429, False)])
def test_erreur_reseau_n_est_pas_une_exclusion(monkeypatch, code, vide):
    rep = requests.Response(); rep.status_code = code
    def refuse(*a, **k):
        raise requests.HTTPError(response=rep)
    monkeypatch.setattr(u, "obtenir", refuse)
    if vide:
        assert u.telecharger("AEX").empty
    else:
        with pytest.raises(requests.HTTPError):
            u.telecharger("AEX")


def test_rapport_sans_rendement_et_arret_sous_six(monkeypatch, tmp_path):
    monkeypatch.setattr(u, "DOSSIER", tmp_path / "d"); monkeypatch.setattr(u, "RAPPORT", tmp_path / "r.md")
    monkeypatch.setattr(u, "choisir", lambda vrai=u.choisir: vrai(lambda c: serie() if c in ("AEX", "IBEX", "IPC") else pd.Series(dtype=float)))
    with pytest.raises(SystemExit, match="moins de 6"):
        u.main()
    t = pd.read_csv(tmp_path / "r.csv")
    assert set(t.columns) == {"code", "symbole", "statut", "raison", "premiere_date", "debut_retenu", "derniere_date", "seances", "doublons", "trous", "changements d'unité",
                              "prix non positifs", "clôtures identiques", "sauts annulés", "seances_min_par_an", "part_variations_nulles", "samedis", "sha256_16"}
    assert (t.statut == "exclu").sum() == 9 and "3 indices retenus" in (tmp_path / "r.md").read_text()

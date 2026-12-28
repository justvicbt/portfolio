"""Calibration du dépassement et de tau sur des données tirées de paramètres connus."""
import numpy as np
import pandas as pd
import pytest
from scipy.special import expit

from paddock.rejeu.calibration import RESULTATS, ajuster, duels, tau_pour_couvrir, transversaux
from paddock.rejeu.calibration_v2 import reglages

from .fabrique import course, modele

VRAI = {"constante": 0.5, "saison": 0.4, "avantage": 1.8, "avantage_2026": -0.8, "ecart": -4.0, "duree": -0.7}


@pytest.fixture(scope="module")
def table():
    rng = np.random.default_rng(5)
    effets = {f"C{i}": e for i, e in enumerate(rng.normal(0, 0.7, 15))} | {"Dur": -2.5}
    lignes = []
    for c, u in effets.items():
        for annee in (2025, 2026):
            s, n = annee == 2026, 500
            a, g, d = rng.normal(0.3, 0.8, n), rng.uniform(0.1, 1, n), rng.integers(1, 9, n)
            z = (VRAI["constante"] + VRAI["saison"] * s + u + (VRAI["avantage"] + VRAI["avantage_2026"] * s) * a
                 + VRAI["ecart"] * g + VRAI["duree"] * np.log(d))
            lignes.append(pd.DataFrame({"circuit": c, "annee": annee, "avantage": a, "ecart": g, "duree": d,
                                        "passe": rng.random(n) < expit(z)}))
    return pd.concat(lignes, ignore_index=True), effets


def test_les_coefficients_sont_retrouves(table):
    t, _ = table
    aj = ajuster(t)
    se = np.sqrt(np.diag(aj.cov))[:6]
    assert (np.abs(aj.beta[1:6] - list(VRAI.values())[1:]) < 3 * se[1:]).all()
    assert 0.4 < aj.sigma_circuit < 1.4


def test_un_circuit_difficile_se_voit_depuis_son_autre_saison(table):
    """Course absente : son circuit garde l'effet de l'autre saison, un circuit inconnu revient à la moyenne."""
    t, effets = table
    aj = ajuster(t[~((t["circuit"] == "Dur") & (t["annee"] == 2026))])
    dur, cov_dur = aj.pour("Dur", 2026)
    inconnu, cov_inconnu = aj.pour("Jamais vu", 2026)
    assert effets["Dur"] < dur[0] - inconnu[0] < 0       # ramené vers la moyenne, sans l'atteindre
    assert cov_inconnu[0, 0] > cov_dur[0, 0]
    assert dur[1] == pytest.approx(VRAI["avantage"] + VRAI["avantage_2026"], abs=0.3)


def test_duels_reperes_avec_leur_duree():
    """BBB suit AAA à 0,8 s, même rythme, sans jamais passer."""
    c = course(ecart_grille=0.8, arrets=[30] * 6)
    d = duels(c, modele())
    d = d[(d["poursuivant"] == "BBB") & (d["tour"] < 30)]
    assert not d["passe"].any() and (d["rival"] == "AAA").all()
    assert d["duree"].tolist() == [n - 1 for n in d["tour"]]


def test_tau_retrouve_l_alea_ajoute():
    rng = np.random.default_rng(0)
    e = pd.DataFrame({"erreur": rng.normal(0, np.hypot(0.2, 0.35), 20_000), "erreur_type": 0.2})
    assert tau_pour_couvrir(e) == pytest.approx(0.35, abs=0.02)


def test_une_course_de_2027_prend_les_parametres_figes_de_son_circuit():
    par = pd.read_csv(RESULTATS / "parametres.csv").set_index("session_key")
    sk = int(par.index[-1])
    propre, v2 = reglages(sk, "Yas Marina Circuit")
    assert propre["air"] == par.loc[sk, "air"] and v2["circuit"] == "Yas Marina Circuit"
    connu, toutes = reglages(92713105, "Sakhir")
    inconnu, _ = reglages(92713185, "Algarve International Circuit")
    assert (connu.name, inconnu.name, toutes.name) == ("Sakhir", "inconnu", "toutes")
    assert inconnu["duel_cov_00"] > connu["duel_cov_00"]
    assert transversaux(connu, "fragile").tau == connu["tau_fragile"] > transversaux(connu, "solide").tau


def test_les_parametres_de_2027_viennent_du_modele_publie_avec_l_effet_de_2026():
    m = pd.read_csv(RESULTATS / "depassement_modele.csv").set_index("parametre")["valeur"]
    figes = pd.read_csv(RESULTATS / "parametres_2027.csv").set_index("circuit").loc["inconnu"]
    attendu = [m["constante"] + m["saison_2026"], m["avantage"] + m["avantage_2026"], m["ecart"], m["duree"]]
    assert figes[["duel_constante", "duel_avantage", "duel_ecart", "duel_duree"]].tolist() == pytest.approx(attendu, rel=1e-4)

"""Tests de la version horodatée de l'outil anti-anticipation (NP-21), sur données simulées."""
import numpy as np
import pandas as pd

from outils.anticipation import instants_cloture, verifier_anticipation, verifier_horodate

TOKYO, LONDRES, NEW_YORK = ("Asia/Tokyo", "15:00"), ("Europe/London", "16:30"), ("America/New_York", "16:00")
FERMETURES = {"ret_jp": TOKYO, "ret_uk": LONDRES, "ret_us": NEW_YORK}


def trois_marches(graine=0, n=300):
    rng = np.random.default_rng(graine)
    us = rng.normal(0, 0.01, n)
    jp = 0.3 * np.r_[0, us[:-1]] + rng.normal(0, 0.01, n)
    uk = 0.3 * np.r_[0, us[:-1]] + 0.2 * jp + rng.normal(0, 0.01, n)
    return pd.DataFrame({"ret_jp": jp, "ret_uk": uk, "ret_us": us}, index=pd.bdate_range("2020-01-06", periods=n))


def test_instants_utc_et_heure_d_ete():
    d = pd.DatetimeIndex(["2024-01-15", "2024-07-15"])
    ny = instants_cloture(d, *NEW_YORK)
    assert pd.Timestamp(ny[0]) == pd.Timestamp("2024-01-15 21:00") and pd.Timestamp(ny[1]) == pd.Timestamp("2024-07-15 20:00")
    assert pd.Timestamp(instants_cloture(d, *TOKYO)[0]) == pd.Timestamp("2024-01-15 06:00")


def test_une_seule_horloge_equivaut_a_la_version_par_dates():
    d = trois_marches()
    for calc, attendu in ((lambda x: x["ret_us"].rolling(5).mean(), False), (lambda x: x["ret_us"].shift(-1), True)):
        a = verifier_anticipation(calc, d, chauffe=50, max_dates=60)
        b = verifier_horodate(calc, d, {}, NEW_YORK, chauffe=50, max_dates=60)
        assert a.fuite == b.fuite == attendu


def test_m3_vu_par_l_horodate_et_rate_par_les_dates():
    d = trois_marches()
    m3 = lambda x: x["ret_us"].rolling(5).mean()                      # décision à Tokyo avec la clôture US du jour
    assert not verifier_anticipation(m3, d, chauffe=50, max_dates=60).fuite
    assert verifier_horodate(m3, d, FERMETURES, TOKYO, chauffe=50, max_dates=60).fuite


def test_pas_de_fausse_alerte_pour_une_cloture_anterieure_le_meme_jour():
    d = trois_marches()
    propre_ny = lambda x: x["ret_jp"].rolling(5).mean()                # New York lit Tokyo du jour : connu
    propre_jp = lambda x: x["ret_us"].shift(1).rolling(5).mean()       # Tokyo lit New York de la veille : connu
    assert not verifier_horodate(propre_ny, d, FERMETURES, NEW_YORK, chauffe=50, max_dates=60).fuite
    assert not verifier_horodate(propre_jp, d, FERMETURES, TOKYO, chauffe=50, max_dates=60).fuite
    assert verifier_horodate(lambda x: x["ret_us"], d, FERMETURES, LONDRES, chauffe=50, max_dates=60).fuite

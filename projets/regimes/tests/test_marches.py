"""Tests du chargement multi-marchés, sur une réponse Yahoo fabriquée (aucun appel réseau)."""
import pandas as pd

from experiences.marches import controle, lire_yahoo


def reponse(timestamps, closes, fuseau="Europe/Paris"):
    return {"chart": {"result": [{"meta": {"exchangeTimezoneName": fuseau}, "timestamp": timestamps,
                                  "indicators": {"quote": [{"close": closes}]}}]}}


def test_lire_yahoo_date_locale_et_nuls():
    # 2024-01-02 08:00 UTC = 09:00 à Paris ; 2024-01-03 23:30 UTC = 2024-01-04 00:30 à Paris
    ts = [int(pd.Timestamp("2024-01-02 08:00", tz="UTC").timestamp()),
          int(pd.Timestamp("2024-01-03 23:30", tz="UTC").timestamp())]
    df = lire_yahoo(reponse(ts, [100.0, None]))
    assert list(df.index.date.astype(str)) == ["2024-01-02", "2024-01-04"]
    assert df["close"].isna().sum() == 1


def test_controle_repere_les_defauts():
    idx = pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-02", "2024-01-03", "2024-01-06",
                          "2024-01-19", "2024-01-22"])
    df = pd.DataFrame({"close": [100, 101, 101, 101, 140, 141, None]}, index=idx)
    c = controle(df, reserve=False)
    assert c["doublons"] == 1 and c["nuls_retires"] == 1
    assert c["jours_de_week_end"] == 1                      # le 6 janvier 2024 est un samedi
    assert c["rendements_nuls"] == 1                         # 101 → 101 (après retrait du doublon)
    assert c["trous_plus_de_5_jours"] == 1                   # du 6 au 19 janvier
    assert c["aberrants_plus_de_20pct"] == 1 and "+38.6%" in c["aberrants_detail"]


def test_marche_reserve_sans_rendement_affiche():
    df = pd.DataFrame({"close": [100.0, 150.0]}, index=pd.to_datetime(["2024-01-01", "2024-01-02"]))
    c = controle(df, reserve=True)
    assert "aberrants_detail" not in c and c["aberrants_plus_de_20pct"] == 1

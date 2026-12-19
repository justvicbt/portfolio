"""Tests d'E09 (chargement des marchés), sur fichiers fabriqués : aucune donnée réelle lue ici.

Les calculs de signaux et de poids sont ceux d'E00, E03 et E04, déjà couverts par leurs tests de
troncature ; le garde-fou Nasdaq-100 (dans e09_replication.main) vérifie qu'ils redonnent E04.
"""
import pandas as pd
import pytest

from experiences.e09_replication import MARCHES, charger_marche
from experiences.marches import RESERVES


def test_charger_marche_retire_les_nuls_et_calcule_les_rendements(tmp_path):
    pd.DataFrame({"date": ["2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"],
                  "close": [100.0, None, 110.0, 99.0]}).to_csv(tmp_path / "SPX.csv", index=False)
    df = charger_marche("SPX", tmp_path)
    assert df.isna().sum().sum() == 0
    assert list(df["ret"].round(4)) == [0.1, -0.1]           # 100 → 110 (le nul est sauté) → 99


def test_marche_reserve_refuse():
    for code in RESERVES:
        with pytest.raises(ValueError):
            charger_marche(code)
    assert not RESERVES & set(MARCHES)

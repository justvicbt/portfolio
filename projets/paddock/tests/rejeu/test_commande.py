"""Du choix de l'utilisateur au plan rejoué."""
import pytest

from paddock.rejeu.__main__ import plan_choisi

REEL = [(1, "MEDIUM", 0), (22, "HARD", 2)]


def test_un_arret_deplace_garde_les_gommes_et_leur_age():
    assert plan_choisi(REEL, [18]) == [(1, "MEDIUM", 0), (19, "HARD", 2)]


def test_un_arret_ajoute_demande_les_gommes():
    with pytest.raises(ValueError, match="--gommes"):
        plan_choisi(REEL, [15, 35])
    assert plan_choisi(REEL, [15, 35], ["MEDIUM", "HARD", "MEDIUM"]) == [
        (1, "MEDIUM", 0), (16, "HARD", 2), (36, "MEDIUM", 0)]
    with pytest.raises(ValueError, match="une gomme de plus"):
        plan_choisi(REEL, [15, 35], ["MEDIUM", "HARD"])

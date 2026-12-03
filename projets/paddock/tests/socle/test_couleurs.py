"""Couleurs des pilotes : écurie, coéquipier distingué, écuries voisines distinguées, repli sans couleur."""
from paddock.socle.couleurs import SERIES, couleurs_pilotes


def test_team_colours_with_teammates_and_close_teams():
    c = couleurs_pilotes(["NOR", "PIA", "VER", "ALB", "XXX"],
                         {"NOR": "F47600", "PIA": "F47600", "VER": "4781D7", "ALB": "#1868DB", "XXX": None})
    assert c["NOR"] == ("#F47600", "solid")
    assert c["PIA"][1] == "dot" and c["PIA"][0] != "#F47600"     # coéquipier : plus foncé, pointillé
    assert c["VER"] == ("#4781D7", "solid")
    assert c["ALB"][1] == "dot"                                   # Williams trop proche de Red Bull
    assert c["XXX"][0] in SERIES or c["XXX"][1] == "dot"          # pas de couleur OpenF1 : palette par défaut

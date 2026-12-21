"""Tests du gel de la réserve 1885–1925 (Schwert) : structure seulement, sur un faux fichier."""
from experiences.reserve_schwert import controle_structure, lignes_de_donnees

FAUX = """DAILY STOCK RETURNS
19140727 0.0010000 0.0009000 0.0001000
19140728 0.0020000 0.0019000 0.0001000
19140729 0.0030000 0.0029000
19140729 0.0030000 0.0029000 0.0001000
19140728 0.0030000 0.002X000 0.0001000
19140730 0.0030000 0.0029000 0.0001000
19141212 0.0030000 0.0029000 0.0001000
19280104 0.0040000 0.0039000 0.0001000
"""


def test_entete_ignoree():
    assert len(lignes_de_donnees(FAUX)) == 8


def test_structure_de_la_periode_reservee_seulement():
    c = controle_structure(lignes_de_donnees(FAUX))
    assert c["jours"] == 7 and str(c["derniere_date"]) == "1914-12-12"
    assert c["jours_apres_1925_dans_le_fichier"] == 1                     # 1928 : ni lu ni compté
    assert c["doublons"] == 2 and c["non_croissantes"] == 2 and c["lignes_sans_3_champs"] == 1
    assert c["champs_non_numeriques"] == 1 and c["samedis"] == 1
    assert c["plus_long_trou_jours"] == 135 and str(c["plus_long_trou_debut"]) == "1914-07-30"

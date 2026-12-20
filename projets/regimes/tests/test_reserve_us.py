"""Tests du gel de la réserve US 1926–1984 : structure seulement, sur un faux fichier."""
from experiences.reserve_us import controle_structure, lignes_de_donnees

FAUX = """This file was created by CMPT_ME_BEQ_RETS using the 202610 CRSP database.

,Mkt-RF,SMB,HML,RF
19260701,    0.10,   -0.25,   -0.27,    0.01
19260702,    0.45,   -0.33,   -0.06,    0.01
19260703,    0.17,    0.30,   -0.39,    0.01
19260706,    0.09,   -0.58,    0.02,    0.01
19260706,    0.09,   -0.58,    0.02,    0.01
19260720,        ,   -0.58,    0.02,    0.01
19850102,   -1.00,    0.10,    0.20,    0.03

Copyright 2026 Eugene F. Fama and Kenneth R. French
"""


def test_entetes_et_copyright_ignores():
    assert len(lignes_de_donnees(FAUX)) == 7


def test_structure_de_la_periode_reservee_seulement():
    c = controle_structure(lignes_de_donnees(FAUX))
    assert c["jours"] == 6 and str(c["derniere_date"]) == "1926-07-20"
    assert c["jours_apres_1984_dans_le_fichier"] == 1
    assert c["samedis"] == 1 and c["doublons"] == 1 and c["non_croissantes"] == 1
    assert c["trous_plus_de_5_jours"] == 1 and c["cellules_vides_ou_manquantes"] == 1

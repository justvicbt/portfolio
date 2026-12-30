import random
from datetime import datetime, timedelta

import duckdb
import pytest

from seuil import charger

ENTETE = (
    "Timestamp,From Bank,Account,To Bank,Account,Amount Received,Receiving Currency,"
    "Amount Paid,Payment Currency,Payment Format,Is Laundering"
)
LISTEE = "2022/09/02 10:00,010,A1,020,B1,100.50,Euro,100.50,Euro,ACH,1"


def bloc(schema, *lignes, detail=""):
    return "\n".join([f"BEGIN LAUNDERING ATTEMPT - {schema}{detail}", *lignes,
                      f"END LAUNDERING ATTEMPT - {schema}"]) + "\n\n"


@pytest.fixture
def ouvrir(tmp_path):
    """Écrit les deux fichiers, les charge et rend la connexion."""
    connexions = []

    def _ouvrir(lignes, patterns=bloc("CYCLE", LISTEE), entete=ENTETE):
        transactions, tentatives = tmp_path / "t.csv", tmp_path / "p.txt"
        transactions.write_text("\n".join([entete, *lignes]) + "\n")
        tentatives.write_text(patterns)
        base = tmp_path / f"essai{len(connexions)}.duckdb"
        charger.charger(transactions, tentatives, base)
        connexions.append(duckdb.connect(base, read_only=True))
        return connexions[-1]

    yield _ouvrir
    for con in connexions:
        con.close()


H96 = timedelta(hours=96)


def ligne_libre(date, de, vers, montant, blanchi=0, mode="ACH"):
    return (f"{date:%Y/%m/%d %H:%M},1,{de},1,{vers},{montant:.2f},US Dollar,"
            f"{montant:.2f},US Dollar,{mode},{blanchi}")


def hasard(graine, n=2200, comptes=60):
    """Paiements au hasard, avec des sommes proches pour créer des passages, douze tentatives,
    et vingt paiements blanchis hors de toute tentative."""
    alea = random.Random(graine)
    paiements = []
    for _ in range(n):
        date = datetime(2022, 9, 1) + timedelta(minutes=alea.randrange(18 * 1440))
        de, vers = (f"C{int(alea.triangular(0, comptes, x))}" for x in (0, comptes))
        montant = alea.choice([300, 1500, 7000, 12000, 60000, 3e6]) * alea.uniform(0.9, 1.1)
        paiements.append((date, de, vers, montant))
    blanchis = alea.sample(range(n), 60)
    groupes = [blanchis[i:40:12] for i in range(12)]
    lignes = [ligne_libre(*p, blanchi=int(i in blanchis)) for i, p in enumerate(paiements)]
    return paiements, groupes, lignes, "".join(
        bloc("FAN-IN" if t % 2 else "CYCLE", *(lignes[i] for i in g)) for t, g in enumerate(groupes))


def alertes_directes(paiements, fenetre):
    """(scénario, compte, valeur, paiements en cause), en suivant les définitions mot à mot."""
    chauffe, debut, fin = map(datetime.fromisoformat, fenetre)
    flux = [(i, *p) for i, p in enumerate(paiements) if p[1] != p[2] and chauffe <= p[0] < fin]
    sorties = []
    for i, t, de, vers, montant in flux:
        if t >= debut:
            sorties.append(("Montant élevé", de, montant, {i}))
            for nom, compte, col, autre in (("Dispersion", de, 2, 3), ("Collecte", vers, 3, 2)):
                vus = [f for f in flux if f[col] == compte and t - H96 <= f[1] <= t]
                sorties.append((nom, compte, len({f[autre] for f in vus}), {f[0] for f in vus}))
            for j, t0, _, vers0, recu in flux:
                if vers0 == de and t0 <= t <= t0 + H96 and 0.95 * recu <= montant <= 1.05 * recu:
                    sorties.append(("Compte de passage", de, recu, {i, j}))
    return sorties


def fabriquer(graine, dossier):
    """(paiements, tentatives, base DuckDB chargée) d'un petit jeu tiré au hasard."""
    paiements, groupes, lignes, patterns = hasard(graine)
    (dossier / "t.csv").write_text("\n".join([ENTETE, *lignes]) + "\n")
    (dossier / "p.txt").write_text(patterns)
    charger.charger(dossier / "t.csv", dossier / "p.txt", dossier / "b.duckdb")
    return paiements, groupes, dossier / "b.duckdb"

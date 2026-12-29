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

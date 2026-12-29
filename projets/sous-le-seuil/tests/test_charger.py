from datetime import datetime

import duckdb
import pytest

from seuil import charger

ENTETE = (
    "Timestamp,From Bank,Account,To Bank,Account,Amount Received,Receiving Currency,"
    "Amount Paid,Payment Currency,Payment Format,Is Laundering"
)
SOI_MEME = "2022/09/01 00:20,010,8000EBD30,010,8000EBD30,3697.34,US Dollar,3697.34,US Dollar,Reinvestment,0"
SANS_ZERO = "2022/09/05 08:00,10,8000EBD30,03208,8000F4580,0.01,Euro,0.02,Yuan,Cheque,0"
LISTEE = "2022/09/02 10:00,010,A1,020,B1,100.50,Euro,100.50,Euro,ACH,1"
LISTEE_QUEUE = "2022/09/11 00:00,020,B1,030,C1,99.00,Euro,99.00,Euro,ACH,1"
ISOLEE = "2022/09/10 23:59,010,A1,040,D1,50.00,Bitcoin,50.00,Bitcoin,Cheque,1"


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


def rapport(con, attendus=()):
    return charger.controler(con, [], attendus)


def comptes_actifs(con):
    return con.execute(dict((nom, sql) for nom, sql, _ in charger.ATTENDUS)
                       ["Comptes actifs (banque sans zéros, numéro), toutes les lignes"]).fetchone()[0]


# Point 1 : en-tête, sens des deux colonnes Account, dates

def test_colonnes_et_date(ouvrir):
    con = ouvrir([SANS_ZERO, LISTEE])
    assert con.execute("SELECT * FROM transactions WHERE id = 1").fetchone() == (
        1, datetime(2022, 9, 5, 8, 0), "10", "8000EBD30", "3208", "8000F4580",
        0.01, "Euro", 0.02, "Yuan", "Cheque")


@pytest.mark.parametrize("entete", [
    ENTETE.replace("Amount Paid", "Paid"),
    ENTETE.replace("From Bank,Account,To Bank", "To Bank,Account,From Bank"),
])
def test_autre_entete_refuse(ouvrir, entete):
    with pytest.raises(ValueError, match="en-tête inattendu"):
        ouvrir([LISTEE], entete=entete)


@pytest.mark.parametrize("date", ["05/09/2022 08:00", "2022-09-05 08:00", "2022/13/05 08:00"])
def test_autre_format_de_date_refuse(ouvrir, date):
    with pytest.raises(duckdb.Error):
        ouvrir([LISTEE, SANS_ZERO.replace("2022/09/05 08:00", date)])


# Point 2 : une seule écriture par numéro de banque

def test_zeros_de_tete_des_banques(ouvrir):
    con = ouvrir([SOI_MEME, SANS_ZERO, LISTEE, LISTEE.replace(",020,", ",000,")])
    banques = con.execute("SELECT DISTINCT banque_de FROM transactions "
                          "UNION SELECT DISTINCT banque_vers FROM transactions ORDER BY 1").fetchall()
    assert banques == [("0",), ("10",), ("20",), ("3208",)]
    # 010 et 10 : une banque ; 8000EBD30 y figure sous les deux écritures, A1 sous une seule.
    texte, _ = rapport(con)
    assert "ramenées à une seule écriture : 1. Comptes que cela aurait comptés en double : 1." in texte


def test_zeros_de_tete_des_comptes_gardes(ouvrir):
    con = ouvrir([LISTEE, LISTEE.replace(",A1,", ",0A1,")])
    assert con.execute("SELECT DISTINCT compte_de FROM transactions ORDER BY 1").fetchall() == [
        ("0A1",), ("A1",)]


# Point 3 : la clé d'un compte est (banque, numéro)

def test_meme_numero_dans_deux_banques(ouvrir):
    con = ouvrir([LISTEE, LISTEE.replace(",020,B1,", ",020,A1,")])
    assert comptes_actifs(con) == 3
    texte, _ = rapport(con)
    assert "vers lui-même : 0," in texte


# Point 4 : blocs de Patterns

def test_blocs_avec_et_sans_detail(ouvrir):
    con = ouvrir([LISTEE, LISTEE_QUEUE, ISOLEE],
                 bloc("FAN-OUT", LISTEE, LISTEE_QUEUE, detail=":  Max 16-degree Fan-Out") + "\n"
                 + bloc("GATHER-SCATTER", ISOLEE))
    assert con.execute("SELECT * FROM tentatives ORDER BY 1").fetchall() == [
        (1, "FAN-OUT", "Max 16-degree Fan-Out"), (2, "GATHER-SCATTER", "")]
    assert con.execute("SELECT tentative FROM blanchiment ORDER BY id").fetchall() == [(1,), (1,), (2,)]


@pytest.mark.parametrize("patterns", [
    bloc("CYCLE", LISTEE).split("END")[0],
    bloc("CYCLE", LISTEE).replace("END LAUNDERING ATTEMPT - CYCLE", "END LAUNDERING ATTEMPT - STACK"),
    bloc("CYCLE", LISTEE).split("END")[0] + bloc("STACK", LISTEE),
    LISTEE + "\n" + bloc("CYCLE", LISTEE),
    bloc("CYCLE", LISTEE.removesuffix(",1")),
    "",
])
def test_patterns_mal_forme_refuse(ouvrir, patterns):
    with pytest.raises(ValueError, match="p.txt"):
        ouvrir([LISTEE], patterns)


# Point 5 : rattachement sur tous les champs

CHAMPS = ["2022/09/02 10:01", "011", "A2", "021", "B2", "100.51", "Yuan", "100.51", "Yuan", "Cheque", "0"]


@pytest.mark.parametrize("position", range(11))
def test_un_seul_champ_different_ne_rattache_pas(ouvrir, position):
    champs = LISTEE.split(",")
    champs[position] = CHAMPS[position]
    modifiee = ",".join(champs)
    con = ouvrir([LISTEE], bloc("CYCLE", LISTEE_QUEUE, modifiee))
    assert con.execute("SELECT count(ligne) FROM blanchiment").fetchone() == (0,)
    texte, _ = rapport(con)
    assert "Lignes non rattachées : 2." in texte
    assert f"| 3 | 1 | - | `{modifiee}` |" in texte


def test_rattachement_malgre_les_zeros_de_tete(ouvrir):
    con = ouvrir([LISTEE], bloc("CYCLE", LISTEE.replace(",010,", ",0010,")))
    assert con.execute("SELECT ligne, tentative FROM blanchiment").fetchall() == [(2, 1)]


def test_transactions_identiques(ouvrir):
    con = ouvrir([LISTEE, SOI_MEME, LISTEE, LISTEE, LISTEE_QUEUE],
                 bloc("CYCLE", LISTEE, LISTEE_QUEUE) + bloc("STACK", LISTEE))
    # Chaque ligne de Patterns prend une transaction différente ; la troisième reste hors tentative.
    assert con.execute("SELECT id, tentative FROM blanchiment ORDER BY id").fetchall() == [
        (1, 1), (3, 2), (4, None), (5, 1)]
    texte, _ = rapport(con)
    assert "Lignes non rattachées : aucune." in texte
    assert "plusieurs transactions identiques : 2." in texte
    assert f"| 2 | 1 | 3 | `{LISTEE}` |" in texte
    assert f"| 7 | 2 | 3 | `{LISTEE}` |" in texte


def test_deux_lignes_pour_une_seule_transaction(ouvrir):
    con = ouvrir([LISTEE], bloc("CYCLE", LISTEE, LISTEE))
    texte, _ = rapport(con)
    assert "Lignes non rattachées : 1." in texte
    assert f"| 3 | 1 | - | `{LISTEE}` |" in texte


# Contrôle et chargement

def test_mesures(ouvrir):
    con = ouvrir([SOI_MEME, LISTEE, SANS_ZERO, LISTEE, ISOLEE, LISTEE, LISTEE_QUEUE],
                 bloc("CYCLE", LISTEE, LISTEE_QUEUE) + bloc("STACK", LISTEE))
    assert {nom: con.execute(sql).fetchone()[0] for nom, sql, _ in charger.ATTENDUS} == {
        "Transactions": 7,
        "dont blanchiment": 5,
        "dont hors de toute tentative listée": 2,
        "Tentatives listées": 2,
        "Comptes actifs (banque sans zéros, numéro), toutes les lignes": 6,
        "Lignes après le 10 septembre": 1,
        "dont blanchiment, après le 10 septembre": 1,
        "Schémas différents": 2,
        "Devises": 4,
        "Transactions de tentatives hors ACH": 0,
        "Blanchiment par Wire ou Reinvestment": 0,
        "Lignes de Patterns": 3,
        "dont rattachées à une transaction": 3,
    }
    texte, _ = rapport(con)
    assert "la fin de la période utile : 1. Entièrement après : 0." in texte
    assert "soit 14,3 % des lignes" in texte


def test_etiquette_hors_de_la_table_transactions(ouvrir):
    colonnes = {c[0] for c in ouvrir([LISTEE]).execute("DESCRIBE transactions").fetchall()}
    assert colonnes == {
        "id", "horodatage", "banque_de", "compte_de", "banque_vers", "compte_vers",
        "montant_recu", "devise_recue", "montant_paye", "devise_payee", "mode",
    }


def test_ecart_signale(ouvrir):
    compte = "SELECT count(*) FROM transactions"
    texte, ecarts = rapport(ouvrir([LISTEE]), [("Bon", compte, 1), ("Faux", compte, 2)])
    assert ecarts == 1
    assert "| Bon | 1 | 1 | conforme |" in texte
    assert "| Faux | 2 | 1 | **écart** |" in texte


def test_ecart_explique_garde_la_valeur_attendue(ouvrir):
    nom = "Transactions de tentatives hors ACH"
    con = ouvrir([LISTEE])
    texte, inexpliques = rapport(con, [(nom, "SELECT 1", 0)])
    assert inexpliques == 0
    assert f"| {nom} | 0 | 1 | **écart** |" in texte
    assert "arrondi de 99,97 %" in texte
    # L'explication ne vaut que pour la valeur constatée.
    texte, inexpliques = rapport(con, [(nom, "SELECT 2", 0)])
    assert inexpliques == 1
    assert "99,97 %" not in texte


def test_echec_ne_remplace_pas_la_base(tmp_path):
    transactions, tentatives, base = tmp_path / "t.csv", tmp_path / "p.txt", tmp_path / "essai.duckdb"
    transactions.write_text(f"{ENTETE}\n{LISTEE}\n")
    tentatives.write_text(bloc("CYCLE", LISTEE))
    charger.charger(transactions, tentatives, base)
    avant = base.read_bytes()
    transactions.write_text(f"{ENTETE}\n{LISTEE}\n2022/09/03 10:00,010,A1,oups\n")
    with pytest.raises(duckdb.Error):
        charger.charger(transactions, tentatives, base)
    assert base.read_bytes() == avant

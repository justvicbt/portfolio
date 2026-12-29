"""Charge HI-Small dans DuckDB et compare le résultat aux valeurs attendues."""

import hashlib
import re
import sys
from pathlib import Path

import duckdb

RACINE = Path(__file__).resolve().parents[2]
BRUT = RACINE / "data" / "brut"
TRANSACTIONS = BRUT / "HI-Small_Trans.csv"
TENTATIVES = BRUT / "HI-Small_Patterns.txt"
BASE = RACINE / "data" / "seuil.duckdb"
CONTROLE = RACINE / "docs" / "donnees" / "controle.md"

ENTETE = (
    "Timestamp,From Bank,Account,To Bank,Account,Amount Received,Receiving Currency,"
    "Amount Paid,Payment Currency,Payment Format,Is Laundering"
)
BORNE = re.compile(r"(BEGIN|END) LAUNDERING ATTEMPT - ([^:]+?)\s*(?::\s*(.*))?")
FIN_PERIODE = "2022-09-11"
QUEUE = f"horodatage >= TIMESTAMP '{FIN_PERIODE}'"

# (mesure, requête, valeur attendue). Les valeurs viennent de projets tiers.
ATTENDUS = [
    ("Transactions", "SELECT count(*) FROM transactions", 5_078_345),
    ("dont blanchiment", "SELECT count(*) FROM blanchiment", 5_177),
    ("dont hors de toute tentative listée",
     "SELECT count(*) FROM blanchiment WHERE tentative IS NULL", 1_968),
    ("Tentatives listées", "SELECT count(*) FROM tentatives", 370),
    ("Comptes actifs (banque sans zéros, numéro), toutes les lignes",
     "SELECT count(*) FROM (SELECT banque_de, compte_de FROM transactions "
     "UNION SELECT banque_vers, compte_vers FROM transactions)", 515_088),
    ("Lignes après le 10 septembre", f"SELECT count(*) FROM transactions WHERE {QUEUE}", 1_108),
    ("dont blanchiment, après le 10 septembre",
     f"SELECT count(*) FROM transactions JOIN blanchiment USING (id) WHERE {QUEUE}", 655),
    ("Schémas différents", "SELECT count(DISTINCT schema) FROM tentatives", 8),
    ("Devises",
     "SELECT count(*) FROM (SELECT devise_payee FROM transactions "
     "UNION SELECT devise_recue FROM transactions)", 15),
    ("Transactions de tentatives hors ACH",
     "SELECT count(*) FROM transactions JOIN blanchiment USING (id) "
     "WHERE tentative IS NOT NULL AND mode <> 'ACH'", 0),
    ("Blanchiment par Wire ou Reinvestment",
     "SELECT count(*) FROM transactions JOIN blanchiment USING (id) "
     "WHERE mode IN ('Wire', 'Reinvestment')", 0),
    ("Lignes de Patterns", "SELECT count(*) FROM lignes_tentatives", 3_209),
    ("dont rattachées à une transaction", "SELECT count(ligne) FROM blanchiment", 3_209),
]

# Écarts compris : (mesure, valeur trouvée) -> explication. La valeur attendue ne bouge pas.
EXPLICATIONS = {
    ("Transactions de tentatives hors ACH", 1):
        "la source annonçait 100 % d'ACH, un arrondi de 99,97 %. Une transaction sur 3 209 passe "
        "en Bitcoin (ligne 3015 de Patterns). Elle est bien dans le fichier d'origine.",
}


def lire_tentatives(chemin):
    tentatives, lignes, ouvert = [], [], None
    for numero, ligne in enumerate(chemin.read_text(encoding="utf-8").splitlines(), 1):
        ligne = ligne.strip()
        if not ligne:
            continue
        borne = BORNE.fullmatch(ligne)
        sens, schema, detail = borne.groups(default="") if borne else ("", "", "")
        if sens == "BEGIN" and ouvert is None:
            tentatives.append((len(tentatives) + 1, schema, detail))
            ouvert = schema
        elif sens == "END" and schema == ouvert:
            ouvert = None
        elif not borne and ouvert and ligne.count(",") == ENTETE.count(","):
            lignes.append((numero, len(tentatives), ligne))
        else:
            raise ValueError(f"{chemin.name}, ligne {numero} : inattendu « {ligne} »")
    if ouvert or not lignes:
        raise ValueError(f"{chemin.name} : fichier vide ou coupé avant la fin d'une tentative")
    return tentatives, lignes


def charger(transactions, tentatives, base):
    with open(transactions, encoding="utf-8-sig") as fichier:
        entete = fichier.readline().strip()
    if entete != ENTETE:
        raise ValueError(f"{transactions.name} : en-tête inattendu « {entete} »")
    liste, lignes = lire_tentatives(tentatives)

    # La base n'est remplacée qu'une fois le chargement terminé.
    provisoire = base.with_suffix(".provisoire")
    provisoire.unlink(missing_ok=True)
    with duckdb.connect(provisoire) as con:
        numeros, schemas, details = map(list, zip(*liste))
        con.execute(
            "CREATE TABLE tentatives AS SELECT unnest($n::INTEGER[]) AS tentative, "
            "unnest($s::VARCHAR[]) AS schema, unnest($d::VARCHAR[]) AS detail",
            {"n": numeros, "s": schemas, "d": details},
        )
        numeros, rattachements, textes = map(list, zip(*lignes))
        con.execute(
            "CREATE TEMP TABLE patterns AS SELECT unnest($l::INTEGER[]) AS ligne, "
            "unnest($n::INTEGER[]) AS tentative, unnest($t::VARCHAR[]) AS texte",
            {"l": numeros, "n": rattachements, "t": textes},
        )
        con.execute("SET VARIABLE fichier = $f", {"f": str(transactions)})
        con.execute((RACINE / "sql" / "charger.sql").read_text(encoding="utf-8"))
    provisoire.replace(base)


def nombre(n):
    return f"{n:,}".replace(",", " ")


def lister(titre, lignes):
    """Lignes de Patterns (numéro, tentative, nombre de transactions identiques, texte)."""
    if not lignes:
        return [f"{titre} : aucune.", ""]
    return [
        f"{titre} : {nombre(len(lignes))}.", "",
        "| Ligne du fichier | Tentative | Transactions identiques | Contenu |", "|---:|---:|---:|---|",
        *(f"| {ligne} | {tentative} | {n} | `{texte}` |" for ligne, tentative, n, texte in lignes), "",
    ]


def controler(con, sources, attendus=ATTENDUS):
    """Renvoie le texte de controle.md et le nombre d'écarts sans explication."""
    mesures = [(nom, attendu, con.execute(sql).fetchone()[0]) for nom, sql, attendu in attendus]
    ecarts = [(nom, mesure) for nom, attendu, mesure in mesures if attendu != mesure]
    expliques = [f"- **{nom} :** {EXPLICATIONS[nom, mesure]}"
                 for nom, mesure in ecarts if (nom, mesure) in EXPLICATIONS]
    inexpliques = len(ecarts) - len(expliques)
    tronquees, entieres = con.execute(
        f"SELECT count(*) FILTER (apres > 0 AND apres < n), count(*) FILTER (apres = n) FROM "
        f"(SELECT count(*) AS n, count(*) FILTER ({QUEUE}) AS apres "
        f"FROM transactions JOIN blanchiment USING (id) WHERE tentative IS NOT NULL GROUP BY tentative)"
    ).fetchone()
    soi_meme, total = con.execute(
        "SELECT count(*) FILTER (banque_de = banque_vers AND compte_de = compte_vers), count(*) "
        "FROM transactions"
    ).fetchone()
    banques, comptes = con.execute(
        "SELECT (SELECT count(*) FROM (SELECT banque FROM ecritures GROUP BY banque "
        "HAVING count(DISTINCT ecriture) > 1)), "
        "(SELECT count(*) FROM (SELECT banque, compte FROM ecritures GROUP BY ALL HAVING count(*) > 1))"
    ).fetchone()
    non_rattachees = con.execute(
        "SELECT ligne, tentative, '-', texte FROM lignes_tentatives "
        "ANTI JOIN blanchiment USING (ligne) ORDER BY ligne"
    ).fetchall()
    ambigues = con.execute(
        "SELECT ligne, l.tentative, identiques, texte FROM lignes_tentatives l "
        "JOIN blanchiment USING (ligne) WHERE identiques > 1 ORDER BY ligne"
    ).fetchall()
    jours = con.execute(
        "SELECT horodatage::DATE AS jour, count(*), count(blanchiment.id) "
        "FROM transactions LEFT JOIN blanchiment USING (id) GROUP BY jour ORDER BY jour"
    ).fetchall()

    if inexpliques:
        verdict = f"**{inexpliques} écart(s) sans explication : on s'arrête là.**"
    elif ecarts:
        verdict = f"Valeurs conformes, sauf {len(ecarts)} écart(s) expliqué(s) sous le tableau."
    else:
        verdict = "Toutes les valeurs sont conformes."
    texte = [
        "# Contrôle des données HI-Small", "",
        "Données **simulées** (AMLworld, IBM). Page générée par `python -m seuil charger`. "
        "Les valeurs attendues viennent de projets tiers.", "",
        verdict, "",
        "| Mesure | Attendu | Trouvé | |", "|---|---:|---:|---|",
        *(f"| {nom} | {nombre(attendu)} | {nombre(mesure)} | "
          f"{'conforme' if attendu == mesure else '**écart**'} |" for nom, attendu, mesure in mesures),
        *(["", "Écarts expliqués, la valeur attendue reste celle de départ :", "", *expliques] if expliques else []),
        "", "## Sans valeur attendue exacte", "",
        f"- Tentatives coupées par la fin de la période utile : {tronquees}. "
        f"Entièrement après : {entieres}.",
        f"- Transferts d'un compte vers lui-même : {nombre(soi_meme)}, "
        f"soit {100 * soi_meme / total:.1f} % des lignes (attendu : environ 12 %).".replace(".", ",", 1),
        f"- Banques écrites avec et sans zéros de tête, ramenées à une seule écriture : {nombre(banques)}. "
        f"Comptes que cela aurait comptés en double : {nombre(comptes)}. "
        "`010` et `0010` désignent la même banque.",
        "", "## Rattachement des lignes de Patterns", "",
        *lister("Lignes non rattachées", non_rattachees),
        *lister("Lignes qui correspondent à plusieurs transactions identiques", ambigues),
        "## Jour par jour", "",
        "| Jour | Transactions | dont blanchiment |", "|---|---:|---:|",
        *(f"| {'lun mar mer jeu ven sam dim'.split()[j.weekday()]} {j:%d/%m} | {nombre(n)} | {nombre(b)} |"
          for j, n, b in jours),
        "", "## Fichiers lus", "", "| Fichier | Octets | SHA-256 |", "|---|---:|---|",
    ]
    for source in sources:
        with open(source, "rb") as fichier:
            empreinte = hashlib.file_digest(fichier, "sha256").hexdigest()
        texte.append(f"| `{source.name}` | {nombre(source.stat().st_size)} | `{empreinte}` |")
    return "\n".join(texte) + "\n", inexpliques


def main():
    absents = [f.name for f in (TRANSACTIONS, TENTATIVES) if not f.exists()]
    if absents:
        print(f"Fichier(s) absent(s) de {BRUT} : {', '.join(absents)}", file=sys.stderr)
        return 2
    charger(TRANSACTIONS, TENTATIVES, BASE)
    with duckdb.connect(BASE, read_only=True) as con:
        texte, ecarts = controler(con, (TRANSACTIONS, TENTATIVES))
    CONTROLE.parent.mkdir(parents=True, exist_ok=True)
    CONTROLE.write_text(texte, encoding="utf-8")
    print(texte)
    return 1 if ecarts else 0

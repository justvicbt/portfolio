"""Phase 1 : à quoi ressemblent les huit schémas. Lit les étiquettes, donc à part des scénarios."""

import string
import sys
from collections import Counter
from datetime import timedelta
from math import cos, pi, sin

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from seuil.charger import BASE, FIN_PERIODE, RACINE, nombre
from seuil.reseaux import relier

DOSSIER = RACINE / "docs" / "schemas"
MODELE = RACINE / "src" / "seuil" / "schemas.md"
VUS = 8

NOMS = {
    "FAN-OUT": "un compte en paie plusieurs",
    "FAN-IN": "plusieurs comptes en paient un seul",
    "SCATTER-GATHER": "l'argent se disperse, puis se rassemble",
    "GATHER-SCATTER": "l'argent se rassemble, puis se disperse",
    "CYCLE": "l'argent revient à son point de départ",
    "BIPARTITE": "un groupe de comptes en paie un autre",
    "STACK": "des paiements en couches successives",
    "RANDOM": "l'argent passe de compte en compte",
}

BLEU, GRIS, BANDE, ENCRE, ENCRE_2 = "#1b64be", "#9c9c9c", "#efefef", "#191919", "#666666"


def preparer(con):
    con.execute("SET VARIABLE fin_periode = $f", {"f": FIN_PERIODE})
    for fichier in ("taux.sql", "mouvements.sql", "schemas.sql"):
        con.execute((RACINE / "sql" / fichier).read_text(encoding="utf-8"))


def contreparties(con, moi, autre, depuis="2022-09-01"):
    """Comptes ayant eu au moins VUS contreparties différentes en 96 heures.

    Renvoie (ordinaires concernés, ordinaires, blanchisseurs concernés, blanchisseurs).
    """
    return con.execute(f"""
        WITH recus AS (
            SELECT banque_{moi} AS banque, compte_{moi} AS compte, horodatage,
                   banque_{autre} || '-' || compte_{autre} AS autre
            FROM transactions
            WHERE horodatage >= $depuis::TIMESTAMP AND horodatage < $fin::TIMESTAMP
              AND (banque_de, compte_de) <> (banque_vers, compte_vers)
        ),
        possibles AS (
            SELECT banque, compte FROM recus GROUP BY ALL HAVING count(DISTINCT autre) >= $vus
        ),
        fenetres AS (
            SELECT banque, compte, count(DISTINCT autre) OVER (
                PARTITION BY banque, compte ORDER BY horodatage
                RANGE BETWEEN INTERVAL 96 HOUR PRECEDING AND CURRENT ROW) AS n
            FROM recus SEMI JOIN possibles USING (banque, compte)
        ),
        concernes AS (SELECT DISTINCT banque, compte, true AS vu FROM fenetres WHERE n >= $vus)
        SELECT count(*) FILTER (ordinaire AND vu), count(*) FILTER (ordinaire),
               count(*) FILTER (NOT ordinaire AND vu), count(*) FILTER (NOT ordinaire)
        FROM population LEFT JOIN concernes USING (banque, compte)
    """, {"depuis": depuis, "fin": FIN_PERIODE, "vus": VUS}).fetchone()


def sans_concentration(con):
    """Tentatives où aucun compte n'a plus d'un payeur ni plus d'un payé."""
    return con.execute("""
        SELECT count(*) FROM (SELECT tentative FROM (
            SELECT tentative, count(DISTINCT vers) AS n FROM mouvements WHERE de <> vers GROUP BY tentative, de
            UNION ALL
            SELECT tentative, count(DISTINCT de) FROM mouvements WHERE de <> vers GROUP BY tentative, vers)
        GROUP BY tentative HAVING max(n) = 1)""").fetchone()[0]


def tentative_mediane(con, schema):
    """La tentative la plus proche des médianes : transactions, puis comptes, puis durée."""
    return con.execute("""
        SELECT tentative FROM mesures,
               (SELECT median(transactions) AS t, median(comptes) AS c, median(jours) AS j
                FROM mesures WHERE schema = $s)
        WHERE schema = $s
        ORDER BY abs(transactions - t), abs(comptes - c), abs(jours - j), tentative LIMIT 1
    """, {"s": schema}).fetchone()[0]


def mouvements_anonymes(con, tentative):
    """(date, payeur, payé, dollars), les comptes nommés A, B, C dans l'ordre d'apparition."""
    lettres = {}
    lignes = con.execute("SELECT horodatage, de, vers, dollars FROM mouvements "
                         "WHERE tentative = $t ORDER BY horodatage, id", {"t": tentative}).fetchall()
    for _, de, vers, _ in lignes:
        for compte in (de, vers):
            # shortcut: 26 comptes au plus, à étendre si une tentative médiane en a davantage
            lettres.setdefault(compte, string.ascii_uppercase[len(lettres)])
    return [(date, lettres[de], lettres[vers], dollars) for date, de, vers, dollars in lignes]


def positions(aretes):
    """Colonnes de gauche à droite dans le sens de l'argent, ou un cercle s'il y a une boucle."""
    comptes = list(dict.fromkeys(c for arete in aretes for c in arete))
    colonne = dict.fromkeys(comptes, 0)
    for _ in comptes:
        suivante = {c: max((colonne[de] + 1 for de, vers in aretes if vers == c), default=0) for c in comptes}
        if suivante == colonne:
            break
        colonne = suivante
    else:
        pas = 2 * pi / len(comptes)
        return {c: (sin(i * pas), cos(i * pas)) for i, c in enumerate(comptes)}

    place, largeur = {}, max(colonne.values()) or 1
    for x in range(largeur + 1):
        rang = {c: [place[de][1] for de, vers in aretes if vers == c] for c in comptes if colonne[c] == x}
        ordre = sorted(rang, key=lambda c: -sum(rang[c]) / len(rang[c]) if rang[c] else 0)
        for i, c in enumerate(ordre):
            place[c] = (2 * x / largeur - 1, (len(ordre) - 1) / 2 - i)
    return place


def arrondi(dollars):
    """Deux chiffres significatifs."""
    valeur = float(f"{dollars:.1e}")
    if valeur >= 1e6:
        return f"{valeur / 1e6:.2g}".replace(".", ",") + " M$"
    return f"{nombre(round(valeur))} $"


def dessiner(schema, lignes, chemin):
    aretes = [(de, vers) for _, de, vers, _ in lignes]
    place = positions(aretes)
    degre = {c: sum(c in arete for arete in aretes) for c in place}
    fig, (reseau, calendrier) = plt.subplots(
        1, 2, figsize=(10.5, 5), width_ratios=(1, 1.15), layout="constrained")
    fig.suptitle(f"{schema} : {NOMS[schema]}", x=0.01, ha="left", fontsize=14,
                 fontweight="bold", color=ENCRE)

    for numero, (de, vers) in enumerate(aretes, 1):
        reseau.annotate("", place[vers], place[de], arrowprops={
            "arrowstyle": "-|>", "color": GRIS, "lw": 1.5, "shrinkA": 11, "shrinkB": 12, "mutation_scale": 13})
        ecart = degre[de] - degre[vers]
        t = 0.5 if abs(ecart) < 2 else 0.67 if ecart > 0 else 0.33
        reseau.text(*(a + t * (b - a) for a, b in zip(place[de], place[vers])), numero, fontsize=8.5,
                    color=ENCRE, ha="center", va="center",
                    bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": "none"})
    for compte, (x, y) in place.items():
        reseau.plot(x, y, "o", ms=20, color=BLEU, mec="white", mew=2, zorder=3)
        reseau.text(x, y, compte, color="white", fontsize=10, fontweight="bold",
                    ha="center", va="center_baseline", zorder=4)
    reseau.margins(0.12, 0.1)
    reseau.set_title("Qui paie qui (numéros : ordre des paiements)", loc="left", fontsize=10, color=ENCRE_2)
    reseau.axis("off")

    dates, rangs = [ligne[0] for ligne in lignes], range(1, len(lignes) + 1)
    debut = dates[0].replace(hour=0, minute=0)
    fin = max(dates[0] + timedelta(days=4), dates[-1])
    calendrier.axvspan(dates[0], dates[0] + timedelta(hours=96), color=BANDE, lw=0, zorder=0)
    calendrier.text(dates[0], 0.35, " 4 jours", fontsize=8.5, color=ENCRE_2, va="center")
    cloture = mdates.datestr2num(FIN_PERIODE)
    if mdates.date2num(debut) < cloture <= mdates.date2num(fin):
        calendrier.axvline(cloture, color=ENCRE_2, lw=1.5, ls=(0, (4, 3)), zorder=1)
        calendrier.text(cloture, len(lignes) + 0.65, " fin de la période utile", fontsize=8.5,
                        color=ENCRE_2, va="center")
    calendrier.plot(dates, rangs, "o", ms=8, color=BLEU, mec="white", mew=1.5, zorder=3)
    calendrier.set_ylim(len(lignes) + 1, 0)
    calendrier.set_yticks(rangs, [f"{n}.  {de} → {vers}" for n, (de, vers) in zip(rangs, aretes)])
    calendrier.set_xlim(debut, fin + timedelta(hours=6))
    calendrier.xaxis.set_major_locator(mdates.DayLocator())
    calendrier.xaxis.set_major_formatter(lambda x, _: f"{mdates.num2date(x).day}")
    calendrier.set_xlabel("Jour de septembre 2022", color=ENCRE_2, fontsize=9)
    calendrier.tick_params(length=0, labelsize=9, labelcolor=ENCRE)
    calendrier.grid(axis="x", color="#e2e2e2", lw=0.8)
    calendrier.set_axisbelow(True)
    calendrier.spines[:].set_visible(False)
    montants = calendrier.secondary_yaxis("right")
    montants.set_yticks(rangs, [arrondi(ligne[3]) for ligne in lignes])
    montants.tick_params(length=0, labelsize=9, labelcolor=ENCRE)
    montants.spines[:].set_visible(False)
    calendrier.set_title("Quand, et combien (en dollars, arrondi)", loc="left", fontsize=10, color=ENCRE_2)

    fig.supxlabel("Tentative simulée du jeu AMLworld (IBM), comptes renommés. Données sous CDLA-Sharing-1.0.",
                  x=0.01, ha="left", fontsize=8.5, color=ENCRE_2)
    fig.savefig(chemin, dpi=160, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def virgule(x, decimales=1):
    return f"{x:.{decimales}f}".replace(".", ",")


def part(k, n, decimales=0):
    return f"{virgule(100 * k / n, decimales)} %"


def valeurs_reseaux(con):
    """Les tentatives reliées par des comptes communs, fin de simulation comprise."""
    reseau = relier(con.execute("SELECT DISTINCT tentative, unnest([de, vers]) FROM mouvements").fetchall())
    tailles = Counter(reseau.values())
    gros, taille = max(tailles.items(), key=lambda x: (x[1], -x[0]))
    petites = {t for t, in con.execute("SELECT tentative FROM mesures WHERE transactions <= 2").fetchall()}
    paires = Counter(con.execute("""
        SELECT least(min(de), min(vers)), greatest(max(de), max(vers))
        FROM mouvements JOIN mesures USING (tentative)
        WHERE transactions = 2 AND comptes = 2 AND de <> vers
        GROUP BY tentative HAVING count(DISTINCT de) = 2""").fetchall())
    return {
        "reseaux": len(tailles), "reseaux_seuls": sum(n == 1 for n in tailles.values()),
        "reseaux_lies": sum(n > 1 for n in tailles.values()),
        "tentatives_liees": sum(n for n in tailles.values() if n > 1),
        "gros_reseau": taille, "gros_petites": sum(reseau[t] == gros for t in petites),
        "petites_reseaux": len({reseau[t] for t in petites}),
        "allers_retours": paires.total(), "paires": len(paires), "paire_max": max(paires.values(), default=0),
        "comptes_frequents": con.execute("""
            SELECT count(*) FROM (SELECT compte FROM (
                SELECT DISTINCT tentative, unnest([de, vers]) AS compte FROM mouvements)
            GROUP BY compte HAVING count(*) >= 15)""").fetchone()[0],
    }


def valeurs(con):
    """Tout ce que la page affiche."""
    v = {"tableau": [], "petites": [], "fenetres": [], "taux": []}

    def quartiles(q, ecrire):
        return f"**{ecrire(q[1])}** ({ecrire(q[0])} à {ecrire(q[2])})"

    cumul = con.execute("""
        SELECT schema, count(*), count(*) FILTER (apres > 0),
               quantile_disc(transactions, [0.25, 0.5, 0.75]), quantile_disc(comptes, [0.25, 0.5, 0.75]),
               quantile_cont(jours, [0.25, 0.5, 0.75]), quantile_cont(dollars, [0.25, 0.5, 0.75]),
               count(*) FILTER (transactions = 1), count(*) FILTER (transactions = 2),
               count(*) FILTER (jours <= 4), count(*) FILTER (jours_calendrier <= 4), median(part_fenetre)
        FROM mesures GROUP BY GROUPING SETS ((schema), ())
    """).fetchall()
    lignes = {ligne[0]: ligne[1:] for ligne in cumul}
    for schema in [s for s in NOMS if s in lignes] + [None]:
        n, tronquees, tx, comptes, jours, dollars, une, deux, h96, calendrier, fenetre = lignes[schema]
        nom = schema or "Ensemble"
        v["tableau"].append(
            f"| {nom} | {n} | {tronquees} | {quartiles(tx, nombre)} | {quartiles(comptes, nombre)} "
            f"| {quartiles(jours, virgule)} | {quartiles(dollars, arrondi)} |")
        v["petites"].append(f"| {nom} | {n} | {une} | {deux} | {part(une + deux, n)} |")
        v["fenetres"].append(f"| {nom} | {n} | {h96} | {part(h96, n)} | {calendrier} | {part(calendrier, n)} "
                             f"| {100 * fenetre:.0f} % |")
    n, tronquees, *_, une, deux, h96, calendrier, _ = lignes[None]
    v |= {"tentatives": n, "tronquees": tronquees, "part_tronquees": f"{100 * tronquees / n:.0f}",
          "une": une, "deux": deux, "une_ou_deux": une + deux, "part_petites": part(une + deux, n),
          "h96": h96, "calendrier": calendrier}
    v["entierement_apres"] = con.execute(
        "SELECT count(*) FROM mesures WHERE apres = transactions").fetchone()[0]
    v["gs"], v["gs_h96"], v["gs_petites"], meilleure = con.execute(
        "SELECT count(*), count(*) FILTER (jours <= 4), count(*) FILTER (jours <= 4 AND transactions <= 2), "
        "median(part_fenetre) FILTER (jours > 4) FROM mesures WHERE schema = 'GATHER-SCATTER'").fetchone()
    v |= {"hors": n - h96, "gs_hors": v["gs"] - v["gs_h96"], "gs_fenetre": f"{100 * (meilleure or 1):.0f}"}
    sans = sans_concentration(con)
    v |= {"sans_concentration": sans, "part_sans": part(sans, n)} | valeurs_reseaux(con)

    for cle, moi, autre in (("payes", "vers", "de"), ("payeurs", "de", "vers")):
        k, n, kb, nb = contreparties(con, moi, autre)
        reste, *_ = contreparties(con, moi, autre, "2022-09-02")
        v |= {f"{cle}_k": nombre(k), f"{cle}_part": part(k, n, 2), f"{cle}_kb": nombre(kb),
              f"{cle}_partb": part(kb, nb, 1), f"{cle}_mille": f"{1000 * k / n:.0f}",
              f"{cle}_faux": part(k, k + kb),
              f"{cle}_sans": nombre(reste), f"{cle}_part_sans": virgule(100 * reste / n, 2),
              "ordinaires": nombre(n), "blanchisseurs": nombre(nb)}

    for devise, dollars, virements in con.execute("SELECT * FROM taux ORDER BY devise").fetchall():
        if virements:
            v["taux"].append(f"| {devise} | {dollars:.6g} | {nombre(virements)} |".replace(".", ","))
    v["sans_taux"] = nombre(con.execute(
        "SELECT count(*) FROM transactions ANTI JOIN taux ON devise = devise_payee").fetchone()[0])
    return {cle: "\n".join(x) if isinstance(x, list) else x for cle, x in v.items()}


def main():
    if not BASE.exists():
        print("Base absente : lancer d'abord python -m seuil charger", file=sys.stderr)
        return 2
    DOSSIER.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(BASE, read_only=True) as con:
        preparer(con)
        figures = []
        for schema, nom in NOMS.items():
            lignes = mouvements_anonymes(con, tentative_mediane(con, schema))
            fichier = f"{schema.lower()}.png"
            dessiner(schema, lignes, DOSSIER / fichier)
            comptes = len({c for ligne in lignes for c in ligne[1:3]})
            figures.append(f"![{schema}, {nom} : {len(lignes)} transactions entre {comptes} comptes]({fichier})")
        page = MODELE.read_text(encoding="utf-8").format_map(
            valeurs(con) | dict(zip((s.lower().replace("-", "_") for s in NOMS), figures)))
    (DOSSIER / "README.md").write_text(page, encoding="utf-8")
    print(f"{DOSSIER.relative_to(RACINE)} : README.md et {len(figures)} figures")
    return 0

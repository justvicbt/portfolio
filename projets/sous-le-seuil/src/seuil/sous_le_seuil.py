"""Phase 4 : relire quelques dossiers juste sous un seuil suffit-il à voir qu'il est mal placé ?"""

import csv
import sys
from math import comb

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from seuil import scenarios
from seuil.charger import BASE, RACINE, nombre
from seuil.scenarios import CRANS, FENETRE_1, FENETRE_2, REGLAGE, SCENARIOS
from seuil.schemas import ENCRE, ENCRE_2

TAILLES = (25, 50, 100, 200, 400)
DURCI = (0, 1, 2, 3)
DOSSIER = RACINE / "docs" / "sous-le-seuil"
RELEVES = DOSSIER / "releves.csv"
MODELE = RACINE / "src" / "seuil" / "sous_le_seuil.md"
BASE_MEDIUM = BASE.with_name("hi-medium.duckdb")
POPULATIONS = {("HI-Small", 1): (BASE, FENETRE_1), ("HI-Medium", 1): (BASE_MEDIUM, FENETRE_1),
               ("HI-Medium", 2): (BASE_MEDIUM, FENETRE_2)}
ENTETE = ["jeu", "fenetre", "scenario", "seuil", "dossiers", "utiles", "dossiers de la zone", "utiles de la zone"]


def noter_utiles(con):
    """Crée scores_utiles : la valeur la plus forte à laquelle un compte reste signalé avec un dossier utile."""
    con.execute("CREATE OR REPLACE TEMP TABLE scores_utiles AS SELECT scenario, compte, max(valeur) AS valeur "
                "FROM participations SEMI JOIN blanchiment USING (id) GROUP BY ALL")


def relever(con, fenetre):
    """[(scénario, seuil, dossiers, utiles, dossiers de la zone, utiles de la zone)].

    Un dossier est utile si une transaction de blanchiment fait partie de celles qui ont déclenché l'alerte.
    La zone va du cran juste en dessous (compris) au seuil (exclu) ; elle est vide au premier cran.
    La dernière ligne est le réglage retenu, tous scénarios réunis.
    """
    scenarios.calculer(con, fenetre)
    noter_utiles(con)

    def compter(table, condition):
        return con.execute(f"SELECT count(DISTINCT compte) FROM {table} WHERE {condition}").fetchone()[0]

    lignes = []
    for s in SCENARIOS:
        for dessous, seuil in zip([None, *CRANS[s]], CRANS[s]):
            ouverts = f"scenario = '{s}' AND valeur >= {seuil}"
            zone = utiles_zone = 0
            if dessous is not None:
                bande = f"scenario = '{s}' AND valeur >= {dessous} AND valeur < {seuil}"
                zone = compter("scores", bande)
                utiles_zone = compter(f"(SELECT compte FROM scores WHERE {bande}) SEMI JOIN "
                                      f"(SELECT compte FROM scores_utiles WHERE scenario = '{s}' "
                                      f"AND valeur >= {dessous}) USING (compte)", "true")
            lignes.append((s, seuil, compter("scores", ouverts), compter("scores_utiles", ouverts), zone, utiles_zone))
    regle = " OR ".join(f"(scenario = '{s}' AND valeur >= {x})" for s, x in REGLAGE.items() if x is not None)
    return [*lignes, ("Réglage retenu", "", compter("scores", regle), compter("scores_utiles", regle), "", "")]


def tirage(n, zone, utiles):
    """[P(k dossiers utiles)] en tirant n dossiers sans remise dans la zone. Loi hypergéométrique, exacte."""
    n = min(n, zone)
    total = comb(zone, n)
    return [comb(utiles, k) * comb(zone - utiles, n - k) / total for k in range(min(n, utiles) + 1)]


def baisser(k, n, dossiers, utiles):
    """La règle : la part utile relue dépasse la moitié de celle des dossiers déjà ouverts."""
    return 2 * k * dossiers > n * utiles


def p_baisser(n, dossiers, utiles, zone, utiles_zone):
    n = min(n, zone)
    return sum(p for k, p in enumerate(tirage(n, zone, utiles_zone)) if baisser(k, n, dossiers, utiles))


def p_au_moins_un(n, zone, utiles_zone):
    """L'ancien critère : trouver au moins un dossier utile."""
    return 1 - tirage(n, zone, utiles_zone)[0]


def ecrire_releves(releves):
    DOSSIER.mkdir(parents=True, exist_ok=True)
    with open(RELEVES, "w", newline="", encoding="utf-8") as fichier:
        sortie = csv.writer(fichier, lineterminator="\n")
        sortie.writerow(ENTETE)
        sortie.writerows([*population, *ligne] for population, lignes in releves.items() for ligne in lignes)


def lire_releves():
    """{(jeu, fenêtre): {(scénario, seuil): (dossiers, utiles, zone, utiles de la zone)}}"""
    releves = {}
    with open(RELEVES, encoding="utf-8") as fichier:
        for jeu, fenetre, scenario, *valeurs in list(csv.reader(fichier))[1:]:
            seuil, *effectifs = (int(x) if x else None for x in valeurs)
            releves.setdefault((jeu, int(fenetre)), {})[scenario, seuil] = tuple(effectifs)
    return releves


def cas(releve):
    """[(scénario, crans de durcissement, seuil, effectifs)] pour les scénarios actifs."""
    lignes = []
    for s, retenu in REGLAGE.items():
        if retenu is not None:
            depart = CRANS[s].index(retenu)
            lignes += [(s, d, CRANS[s][depart + d], releve[s, CRANS[s][depart + d]])
                       for d in DURCI if depart + d < len(CRANS[s])]
    return lignes


def p_juste(n, effectifs):
    """Probabilité de conclure comme si on relisait toute la zone."""
    dossiers, utiles, zone, utiles_zone = effectifs
    p = p_baisser(n, *effectifs)
    return p if baisser(utiles_zone, zone, dossiers, utiles) else 1 - p


def pourcent(p, decimales=0):
    if 0 < p < 0.005 or 0.995 <= p < 1:
        return "< 1 %" if p < 0.5 else "> 99 %"
    return f"{100 * p:.{decimales}f} %".replace(".", ",")


def seuil_en_texte(scenario, seuil):
    return nombre(seuil) + (" $" if scenario in ("Montant élevé", "Compte de passage") else "")


def position(d):
    return "retenu" if d == 0 else f"durci de {d}"


def tableau(releve):
    lignes = [
        "| Scénario | Seuil | Dossiers ouverts | Part utile | Dossiers de la zone | Part utile | Limite de la règle "
        "| En relisant tout | " + " | ".join(f"n = {n}" for n in TAILLES) + " |",
        "|---|---|---:|---:|---:|---:|---:|---|" + "---:|" * len(TAILLES)]
    for s, d, seuil, effectifs in cas(releve):
        dossiers, utiles, zone, utiles_zone = effectifs
        lignes.append(
            f"| {s} | {seuil_en_texte(s, seuil)} ({position(d)}) | {nombre(dossiers)} | {pourcent(utiles / dossiers, 1)} "
            f"| {nombre(zone)} | {pourcent(utiles_zone / zone, 1)} | {pourcent(utiles / dossiers / 2, 1)} "
            f"| {'baisser' if baisser(utiles_zone, zone, dossiers, utiles) else '**garder**'} | "
            + " | ".join(pourcent(p_baisser(n, *effectifs)) + ("*" if n >= zone else "") for n in TAILLES) + " |")
    return "\n".join(lignes)


def desaccords(releves):
    """Cas où la conclusion change d'une population à l'autre : en relisant tout, puis la plus probable à n dossiers."""
    par_cas = [list(x) for x in zip(*(cas(r) for r in releves.values()))]
    entiers = [x for x in par_cas if len({baisser(e[3], e[2], e[0], e[1]) for *_, e in x}) > 1]
    lignes = []
    for x in par_cas:
        s, d, seuil, _ = x[0]
        for n in TAILLES:
            p = [p_baisser(n, *e) for *_, e in x]
            if len({y > 0.5 for y in p}) > 1:
                lignes.append(f"| {s} | {seuil_en_texte(s, seuil)} ({position(d)}) | {n} | {' | '.join(map(pourcent, p))} |")
    return len(entiers), lignes


def dessiner(releve, chemin):
    """Compte de passage : l'ancien critère et la règle, au seuil retenu et aux trois seuils durcis."""
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.6), sharey=True, layout="constrained")
    couleurs = ("#f47230", "#84b9f3", "#257de0", "#0e3d7e")
    marques = ("o", "s", "^", "D")
    lignes = [x for x in cas(releve) if x[0] == "Compte de passage"]
    for ax, titre, calcul in (
            (axes[0], "Ancien critère : trouver au moins un dossier utile", lambda n, e: p_au_moins_un(n, *e[2:])),
            (axes[1], "Règle : dépasser la moitié de la part utile", lambda n, e: p_baisser(n, *e))):
        for (s, d, seuil, e), couleur, marque in zip(lignes, couleurs, marques):
            ax.plot(range(len(TAILLES)), [100 * calcul(n, e) for n in TAILLES], color=couleur, marker=marque, ms=8,
                    mec="white", mew=1.5, lw=2.5 if d == 0 else 2, zorder=4 - d, clip_on=False,
                    label=f"{seuil_en_texte(s, seuil)}, {position(d)}" + ("" if d == 0 else " cran" + "s" * (d > 1)))
        ax.set_title(titre, loc="left", fontsize=11, color=ENCRE, pad=12)
        ax.set_xticks(range(len(TAILLES)), TAILLES)
        ax.set_yticks(range(0, 101, 25), [f"{v} %" for v in range(0, 101, 25)])
        ax.set_ylim(0, 100)
        ax.grid(axis="y", color="#e2e2e2", lw=0.8)
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, labelsize=9.5, labelcolor=ENCRE)
        ax.set_xlabel("Dossiers relus sous le seuil", fontsize=9.5, color=ENCRE_2)
    axes[0].set_ylabel("Probabilité de conclure « baisser »", fontsize=9.5, color=ENCRE_2)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=4, frameon=False,
               fontsize=9.5, title="Compte de passage, HI-Small. Données simulées : AMLworld (IBM).", title_fontsize=9)
    fig.suptitle("L'ancien critère accuse aussi le bon seuil", x=0.01, ha="left", fontsize=14, fontweight="bold", color=ENCRE)
    fig.savefig(chemin, dpi=160, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def rediger(releves):
    small = releves["HI-Small", 1]
    entiers, plus_probables = desaccords(releves)

    def pire(scenario, n, crans=DURCI):
        return min(p_juste(n, e) for r in releves.values() for s, d, _, e in cas(r) if s == scenario and d in crans)

    def etendue(calcul, scenario, d):
        p = [calcul(e) for r in releves.values() for s, x, _, e in cas(r) if s == scenario and x == d]
        bas, haut = (f"{100 * x:.1f}".replace(".", ",") for x in (min(p), max(p)))
        return f"{bas} à {haut} %"

    anciens = "\n".join(
        f"| {s} | {seuil_en_texte(s, seuil)} ({position(d)}) | "
        + " | ".join(pourcent(p_au_moins_un(n, *e[2:])) for n in TAILLES) + " |" for s, d, seuil, e in cas(small))
    return MODELE.read_text(encoding="utf-8").format(
        small=tableau(small), medium_1=tableau(releves["HI-Medium", 1]), medium_2=tableau(releves["HI-Medium", 2]),
        anciens=anciens, entete_n=" | ".join(f"n = {n}" for n in TAILLES),
        entiers=f"{entiers} changent" if entiers else "aucun ne change",
        cas=len(cas(small)), desaccords="\n".join(plus_probables),
        passage_100=pourcent(pire("Compte de passage", 100)), passage_200=pourcent(pire("Compte de passage", 200)),
        passage_400=pourcent(pire("Compte de passage", 400)),
        fausse_alerte=etendue(lambda e: p_baisser(200, *e), "Compte de passage", 0),
        ancien_passage=etendue(lambda e: p_au_moins_un(100, *e[2:]), "Compte de passage", 0),
        ancien_passage_200=etendue(lambda e: p_au_moins_un(200, *e[2:]), "Compte de passage", 0),
        collecte_400=etendue(lambda e: p_baisser(400, *e), "Collecte", 0),
        collecte_zone=etendue(lambda e: e[3] / e[2], "Collecte", 0),
        dispersion_dessus=etendue(lambda e: e[1] / e[0], "Dispersion", 0),
        dispersion_zone=etendue(lambda e: e[3] / e[2], "Dispersion", 0))


def main():
    absentes = sorted({base.name for base, _ in POPULATIONS.values() if not base.exists()})
    if absentes:
        print(f"Base(s) absente(s) : {', '.join(absentes)}", file=sys.stderr)
        return 2
    releves = {}
    for population, (base, fenetre) in POPULATIONS.items():
        with duckdb.connect(base, read_only=True) as con:
            releves[population] = relever(con, fenetre)
    ecrire_releves(releves)
    relus = lire_releves()
    dessiner(relus["HI-Small", 1], DOSSIER / "passage.png")
    (DOSSIER / "README.md").write_text(rediger(relus), encoding="utf-8")
    print(f"{DOSSIER.relative_to(RACINE)} : README.md, passage.png et releves.csv")
    return 0

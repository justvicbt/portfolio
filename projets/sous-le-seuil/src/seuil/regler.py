"""Phase 2 : ce que voient les scénarios, et à quel prix. Seul ce module confronte alertes et étiquettes."""

import csv
import sys
from collections import Counter
from dataclasses import dataclass
from math import sqrt

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from seuil import scenarios, schemas
from seuil.charger import BASE, RACINE, nombre
from seuil.reseaux import relier
from seuil.scenarios import CRANS, FENETRE_1, REGLAGE, SCENARIOS

N_CRANS = 13  # 12 crans, puis « désactivé »
JOURS = 6
TIRAGES = 200
GRAINE = 2022
BUDGETS = (50, 100, 200, 300, 500, 1000, 1500, 2000, 3000, 5000)  # dossiers par jour
BUDGETS_SCHEMAS = (300, 500, 750, 1000, 1500)
TENTATIVES_HI_MEDIUM = 2756  # valeur annoncée par un projet tiers, fichier jamais ouvert

DOSSIER = RACINE / "docs" / "scenarios"
MODELE = RACINE / "src" / "seuil" / "scenarios.md"
ENCRE, ENCRE_2 = schemas.ENCRE, schemas.ENCRE_2
COULEURS = dict(zip(("Compte de passage", "Collecte", "Dispersion", "Montant élevé"),
                    ("#257de0", "#f47230", "#00b894", "#f2a600")))


@dataclass
class Mesures:
    """Un réglage est un quadruplet d'indices : 0 pour le cran 1, 11 pour le cran 12, 12 pour désactivé."""

    dossiers: np.ndarray       # nombre de dossiers, un axe par scénario
    comptes_actifs: int
    scores: dict               # scénario -> valeurs des comptes, décroissantes
    tentatives: list           # (tentative, réseau, schéma, tronquée)
    crans_tentatives: np.ndarray
    reseaux: list
    crans_reseaux: np.ndarray
    valeurs_tentatives: dict   # scénario -> valeur la plus forte par tentative
    valeurs_reseaux: dict      # scénario -> valeur la plus forte par réseau

    def detectes(self, crans):
        """Unités x réglages : vrai si un scénario au moins franchit son seuil."""
        axes = np.indices((N_CRANS,) * 4).reshape(4, -1)
        return np.any(crans[:, :, None] > axes[None], axis=1)


def compter_par_crans(con, table):
    """Nombre de comptes par quadruplet de crans franchis : un axe par scénario, 0 pour aucun cran."""
    colonnes = ", ".join(
        f"max({scenarios.cran(s)}) FILTER (scenario = '{s}') AS c{i}" for i, s in enumerate(SCENARIOS))
    effectifs = np.zeros((N_CRANS,) * 4, dtype=np.int64)
    for *c, n in con.execute(f"SELECT c0, c1, c2, c3, count(*) FROM (SELECT compte, {colonnes} "
                             f"FROM {table} GROUP BY compte) GROUP BY ALL").fetchall():
        effectifs[tuple(x or 0 for x in c)] += n
    return effectifs


def mesurer(con, fenetre=FENETRE_1):
    chauffe, debut, fin = fenetre
    scenarios.calculer(con, fenetre)
    con.execute((RACINE / "sql" / "mouvements.sql").read_text(encoding="utf-8"))

    effectifs = compter_par_crans(con, "scores")
    sous_les_seuils = effectifs
    for axe in range(4):
        sous_les_seuils = sous_les_seuils.cumsum(axis=axe)
    dossiers = effectifs.sum() - sous_les_seuils

    con.execute("CREATE OR REPLACE TEMP TABLE activite AS SELECT compte, count(*) AS valeur FROM "
                "(SELECT unnest([de, vers]) AS compte FROM flux WHERE horodatage >= $d::TIMESTAMP) "
                "GROUP BY compte", {"d": debut})
    scores = {s: con.execute("SELECT valeur FROM scores WHERE scenario = $s ORDER BY valeur DESC",
                             {"s": s}).fetchnumpy()["valeur"].astype(float) for s in SCENARIOS}
    scores["Activité"] = con.execute(
        "SELECT valeur FROM activite ORDER BY valeur DESC").fetchnumpy()["valeur"].astype(float)

    reseau = relier(con.execute("SELECT DISTINCT tentative, unnest([de, vers]) FROM mouvements "
                                "WHERE horodatage >= $c::TIMESTAMP AND horodatage < $f::TIMESTAMP",
                                {"c": chauffe, "f": fin}).fetchall())
    actives = con.execute("""
        SELECT tentative, schema,
               bool_or(horodatage < $c::TIMESTAMP OR horodatage >= $f::TIMESTAMP) AS tronquee
        FROM mouvements GROUP BY ALL
        HAVING bool_or(horodatage >= $d::TIMESTAMP AND horodatage < $f::TIMESTAMP)
        ORDER BY tentative""", {"c": chauffe, "d": debut, "f": fin}).fetchall()
    tentatives = [(t, reseau[t], schema, tronquee) for t, schema, tronquee in actives]
    valeurs = {}
    for t, s, v in con.execute("""
            SELECT tentative, scenario, max(valeur) FROM mouvements JOIN participations USING (id) GROUP BY ALL
            UNION ALL
            SELECT tentative, 'Activité', max(valeur)
            FROM mouvements JOIN activite ON compte IN (de, vers)
            WHERE de <> vers AND horodatage >= $d::TIMESTAMP AND horodatage < $f::TIMESTAMP
            GROUP BY ALL""", {"d": debut, "f": fin}).fetchall():
        valeurs[t, s] = float(v)

    reseaux = sorted({r for _, r, *_ in tentatives})
    rang = {r: i for i, r in enumerate(reseaux)}
    par_tentative = {s: np.array([valeurs.get((t, s), 0.0) for t, *_ in tentatives]) for s in scores}
    par_reseau = {s: np.zeros(len(reseaux)) for s in scores}
    for s in scores:
        np.maximum.at(par_reseau[s], [rang[r] for _, r, *_ in tentatives], par_tentative[s])

    def crans(par_unite):
        return np.array([np.searchsorted(CRANS[s], par_unite[s], side="right") for s in SCENARIOS]).T

    return Mesures(
        dossiers=dossiers,
        comptes_actifs=con.execute("SELECT count(*) FROM activite").fetchone()[0],
        scores=scores,
        tentatives=tentatives,
        crans_tentatives=crans(par_tentative),
        reseaux=reseaux,
        crans_reseaux=crans(par_reseau),
        valeurs_tentatives=par_tentative,
        valeurs_reseaux=par_reseau)


def a_volume_egal(scores, valeurs, n):
    """Part de chaque unité détectée par un scénario seul qui ouvre exactement n dossiers.

    Le seuil est libre. Quand plusieurs comptes sont à égalité sur le seuil, on mélange les deux
    seuils voisins dans la proportion qui donne n dossiers.
    """
    if n <= 0:
        return np.zeros(len(valeurs))
    if n >= len(scores):
        return (valeurs > 0).astype(float)
    seuil = scores[int(np.ceil(n)) - 1]
    strict, large = np.sum(scores > seuil), np.sum(scores >= seuil)
    return (valeurs > seuil) + (valeurs == seuil) * (n - strict) / (large - strict)


def meilleurs(dossiers, detectes, budgets):
    """Pour chaque budget, le réglage qui détecte le plus ; à égalité, celui qui ouvre le moins de dossiers."""
    ordre = np.lexsort((dossiers, -detectes))
    tries = dossiers[ordre]
    return [int(ordre[np.argmax(tries <= b)]) for b in budgets]


def intervalle(k, n, z=1.959964):
    """Intervalle de Wilson à 95 % pour une proportion. L'unité est le réseau, jamais la tentative."""
    p, d = k / n, 1 + z * z / n
    centre, rayon = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (centre - rayon) / d), min(1.0, (centre + rayon) / d)


def indice(crans):
    return int(np.ravel_multi_index(crans, (N_CRANS,) * 4))


def seul(i, j):
    """Le réglage où le scénario i est au cran j et les autres désactivés."""
    return indice(tuple(j if k == i else N_CRANS - 1 for k in range(4)))


def retenu():
    """Le réglage figé, en indices de crans."""
    return tuple(N_CRANS - 1 if REGLAGE[s] is None else CRANS[s].index(REGLAGE[s]) for s in SCENARIOS)


def hors_tentative(con, seuils, fenetre=FENETRE_1):
    """Blanchiment hors tentative dans la fenêtre : vu par chaque scénario, par tous, total, et comptes exclus."""
    planchers = " OR ".join(f"(scenario = '{s}' AND valeur >= {x})" for s, x in seuils.items() if x is not None)
    isolees = ("SELECT id, banque_de || '-' || compte_de AS de FROM transactions JOIN blanchiment USING (id) "
               "WHERE tentative IS NULL AND horodatage >= $d::TIMESTAMP AND horodatage < $f::TIMESTAMP")
    dates = {"d": fenetre[1], "f": fenetre[2]}
    vues = dict(con.execute(f"SELECT coalesce(scenario, 'Tous'), count(DISTINCT id) FROM participations "
                            f"JOIN ({isolees}) USING (id) WHERE {planchers} "
                            "GROUP BY GROUPING SETS ((scenario), ())", dates).fetchall())
    total, exclues = con.execute(f"SELECT count(*), count(*) FILTER (de IN (SELECT compte FROM exclus)) "
                                 f"FROM ({isolees})", dates).fetchone()
    return vues, total, exclues


def surapprentissage(mesures, budgets):
    """Régler sur une moitié des réseaux, mesurer sur l'autre, TIRAGES fois.

    Renvoie, par budget, un tableau tirages x (taux réglé, taux mesuré, écart au repère 1, écart au repère 2).
    """
    dossiers, detectes = mesures.dossiers.ravel(), mesures.detectes(mesures.crans_reseaux).astype(np.float32)
    n, alea, reperes = len(mesures.reseaux), np.random.default_rng(GRAINE), {}

    def repere(volume):
        if volume not in reperes:
            reperes[volume] = {s: a_volume_egal(mesures.scores[s], mesures.valeurs_reseaux[s], volume)
                               for s in mesures.scores}
        return reperes[volume]

    resultats = np.zeros((len(budgets), TIRAGES, 4))
    for tirage in range(TIRAGES):
        ordre = alea.permutation(n)
        a, b = ordre[:n // 2], ordre[n // 2:]
        for i, k in enumerate(meilleurs(dossiers, detectes[a].sum(axis=0), budgets)):
            seuls = repere(int(dossiers[k]))
            choisi = max(SCENARIOS, key=lambda s: seuls[s][a].sum())
            mesure = detectes[b, k].mean()
            resultats[i, tirage] = (detectes[a, k].mean(), mesure, mesure - seuls[choisi][b].mean(),
                                    mesure - seuls["Activité"][b].mean())
    return resultats


def ecart_detectable(ecarts, n):
    """Plus petit écart moyen que n réseaux permettent d'établir 8 fois sur 10, avec un intervalle à 95 %."""
    return (1.959964 + 0.841621) * np.std(ecarts, ddof=1) / sqrt(n)


def frontiere(mesures):
    """Les réglages utiles : aucun autre ne détecte autant de réseaux avec aussi peu de dossiers."""
    dossiers, detectes = mesures.dossiers.ravel(), mesures.detectes(mesures.crans_reseaux).sum(axis=0)
    ordre = np.lexsort((-detectes, dossiers))
    record = np.maximum.accumulate(detectes[ordre])
    return [int(k) for k in ordre[np.flatnonzero(np.diff(record, prepend=0))]]


def dessiner(mesures, chemin):
    n = len(mesures.reseaux)
    dossiers, detectes = mesures.dossiers.ravel(), mesures.detectes(mesures.crans_reseaux).sum(axis=0)
    fig, ax = plt.subplots(figsize=(10.5, 6.2), layout="constrained")

    def nommer(texte, point, **style):
        ax.annotate(texte, point, textcoords="offset points", fontsize=9.5, color=ENCRE, va="center",
                    bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": "none"}, **style)

    for s in ("Activité", *COULEURS):
        fin = dossiers[seul(SCENARIOS.index(s), 0) if s in CRANS else 0]
        x = np.geomspace(60, fin, 400)
        y = [a_volume_egal(mesures.scores[s], mesures.valeurs_reseaux[s], v).sum() / n * 100 for v in x]
        if s in CRANS:
            ax.plot(x / JOURS, y, color=COULEURS[s], lw=2, solid_capstyle="round")
        else:
            ax.plot(x / JOURS, y, color=ENCRE_2, lw=1.5, ls=(0, (4, 3)))
        if s == "Compte de passage":
            i = min(np.searchsorted(x, 230 * JOURS), len(x) - 1)
            nommer(s, (x[i] / JOURS, y[i]), xytext=(-12, 8), ha="right")
        else:
            nommer(s if s in CRANS else "Repère 2 : comptes\nles plus actifs", (x[-1] / JOURS, y[-1]), xytext=(8, 0))
    points = frontiere(mesures)
    x, y = dossiers[points] / JOURS, detectes[points] / n * 100
    ax.step(x, y, where="post", color=ENCRE, lw=2.5)
    nommer("Meilleure combinaison\ndes quatre", (x[-1], y[-1]), xytext=(8, 0), fontweight="bold")

    ax.set_xscale("log")
    ax.set_xlim(10, 90_000)
    ax.set_xticks([10, 100, 1000, 10_000], ["10", "100", "1 000", "10 000"])
    ax.minorticks_off()
    ax.set_ylim(0, 102)
    ax.set_yticks(range(0, 101, 20), [f"{v} %" for v in range(0, 101, 20)])
    ax.grid(color="#e2e2e2", lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, labelsize=9.5, labelcolor=ENCRE)
    ax.set_xlabel("Dossiers ouverts par jour (échelle logarithmique)", fontsize=10, color=ENCRE_2)
    ax.set_title("Plus on ouvre de dossiers, plus on voit de réseaux", loc="left", fontsize=14,
                 fontweight="bold", color=ENCRE, pad=26)
    ax.text(0, 1.02, f"Part des {n} réseaux actifs détectés du 5 au 10 septembre 2022", transform=ax.transAxes,
            fontsize=10, color=ENCRE_2)
    fig.supxlabel("Données simulées : AMLworld, HI-Small (IBM). Réglé et mesuré sur les mêmes réseaux. "
                  "Seuil libre pour un scénario seul, 12 crans pour la combinaison.",
                  x=0.01, ha="left", fontsize=8.5, color=ENCRE_2)
    fig.savefig(chemin, dpi=160, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def en_seuils(k):
    """Les quatre seuils d'un réglage, None quand le scénario est désactivé."""
    crans = np.unravel_index(k, (N_CRANS,) * 4)
    return [CRANS[s][c] if c < N_CRANS - 1 else None for s, c in zip(SCENARIOS, crans)]


def ecrire_csv(chemin, entete, lignes):
    with open(chemin, "w", newline="", encoding="utf-8") as fichier:
        sortie = csv.writer(fichier, lineterminator="\n")
        sortie.writerow(entete)
        sortie.writerows(lignes)


def points(x, signe=True):
    texte = f"{100 * x:+.1f}" if signe else f"{100 * x:.1f}"
    return "0,0" if texte in ("+0.0", "-0.0", "0.0") else texte.replace(".", ",").replace("-", "−")


def valeurs(con, mesures):
    """Tout ce que la page affiche, et les lignes des deux fichiers de résultats."""
    n = len(mesures.reseaux)
    dossiers = mesures.dossiers.ravel()
    vu_reseaux, vu_tentatives = mesures.detectes(mesures.crans_reseaux), mesures.detectes(mesures.crans_tentatives)
    reseaux = vu_reseaux.sum(axis=0)
    tronquees = np.array([t[3] for t in mesures.tentatives])
    completes, coupees = vu_tentatives[~tronquees].sum(axis=0), vu_tentatives[tronquees].sum(axis=0)
    gros, taille = Counter(t[1] for t in mesures.tentatives).most_common(1)[0]
    vu_gros = vu_reseaux[mesures.reseaux.index(gros)]
    hors, hors_total, hors_exclus = hors_tentative(con, {s: CRANS[s][0] for s in SCENARIOS})

    def par_jour(k):
        return nombre(round(dossiers[k] / JOURS))

    def pour_10_000(k):
        return nombre(round(1e4 * dossiers[k] / mesures.comptes_actifs))

    def ecrire(seuil, i):
        return "–" if seuil is None else nombre(seuil) + (" $" if i in (0, 3) else "")

    plafonds = []
    for nom, k, seuil in [(s, seul(i, 0), ecrire(CRANS[s][0], i)) for i, s in enumerate(SCENARIOS)] + [
            ("Les quatre ensemble", 0, "")]:
        bas, haut = intervalle(int(reseaux[k]), n)
        plafonds.append(
            f"| {nom} | {seuil} | {par_jour(k)} | {pour_10_000(k)} | {reseaux[k]} | {100 * reseaux[k] / n:.0f} % "
            f"[{100 * bas:.0f} ; {100 * haut:.0f}] | {completes[k]} | {coupees[k]} "
            f"| {nombre(hors.get(nom if nom in CRANS else 'Tous', 0))} |")

    budgets = [b * JOURS for b in BUDGETS]
    choisis = meilleurs(dossiers, reseaux, budgets)
    moities = surapprentissage(mesures, budgets)
    projection = round(n * TENTATIVES_HI_MEDIUM / con.execute("SELECT count(*) FROM tentatives").fetchone()[0], -1)
    courbe, regles, ecarts = [], [], []
    for budget, k, moitie in zip(BUDGETS, choisis, moities):
        volume = int(dossiers[k])
        seuls = {s: a_volume_egal(mesures.scores[s], mesures.valeurs_reseaux[s], volume) for s in mesures.scores}
        repere_1 = max(SCENARIOS, key=lambda s: seuls[s].sum())
        reglage = en_seuils(k)
        courbe.append(
            f"| {nombre(budget)} | {' | '.join(ecrire(x, i) for i, x in enumerate(reglage))} | {par_jour(k)} "
            f"| {pour_10_000(k)} | **{reseaux[k]}** ({100 * reseaux[k] / n:.0f} %) | {completes[k]} | {coupees[k]} "
            f"| {'oui' if vu_gros[k] else 'non'} |")
        moyenne, (bas, haut) = moitie.mean(axis=0), np.quantile(moitie, [0.025, 0.975], axis=0)
        regles.append(
            f"| {nombre(budget)} | {points(moyenne[0], False)} % | {points(moyenne[1], False)} % "
            f"| {repere_1} ({points(seuls[repere_1].mean(), False)} %) | {points(moyenne[2])} [{points(bas[2])} ; {points(haut[2])}] "
            f"| {points(moyenne[3])} [{points(bas[3])} ; {points(haut[3])}] |")
        d1, d2 = vu_reseaux[:, k] - seuls[repere_1], vu_reseaux[:, k] - seuls["Activité"]
        memes = not d1.any()
        ecarts.append(
            f"| {nombre(budget)} | {points(moyenne[2])} "
            + ("| même réglage | même réglage " if memes else
               f"| {points(ecart_detectable(d1, n), False)} | {points(ecart_detectable(d1, projection), False)} ")
            + f"| {points(moyenne[3])} | {points(ecart_detectable(d2, n), False)} "
              f"| {points(ecart_detectable(d2, projection), False)} |")

    familles = np.array([t[2] for t in mesures.tentatives])
    par_budget = meilleurs(dossiers, reseaux, [b * JOURS for b in BUDGETS_SCHEMAS])

    def vues(schema, k):
        return int(vu_tentatives[familles == schema, k].sum())

    fige, passage = indice(retenu()), seul(3, CRANS["Compte de passage"].index(REGLAGE["Compte de passage"]))
    v = {
        "schemas": [f"| {s} | {np.sum(familles == s)} | {' | '.join(str(vues(s, k)) for k in par_budget)} |"
                    for s in schemas.NOMS]
        + [f"| Ensemble | {len(familles)} | {' | '.join(str(vu_tentatives[:, k].sum()) for k in par_budget)} |"],
        "entete_schemas": " | ".join(nombre(b) for b in BUDGETS_SCHEMAS),
        "fan_in": int(np.sum(familles == "FAN-IN")),
        "fan_in_passage": vues("FAN-IN", passage), "fan_in_fige": vues("FAN-IN", fige),
        "passage_jour": par_jour(passage), "passage_reseaux": int(reseaux[passage]),
        "fige_jour": par_jour(fige), "fige_10_000": pour_10_000(fige), "fige_reseaux": int(reseaux[fige]),
        "plafonds": plafonds, "courbe": courbe, "surapprentissage": regles, "ecarts": ecarts,
        "crans": [f"| {s} | {' · '.join(nombre(c) for c in CRANS[s])} |" for s in SCENARIOS],
        "reseaux": n, "tentatives": len(tronquees), "completes": int((~tronquees).sum()),
        "tronquees": int(tronquees.sum()), "gros": taille, "comptes": nombre(mesures.comptes_actifs),
        "hors": nombre(hors_total), "hors_exclus": hors_exclus, "part_exclus": f"{100 * hors_exclus / hors_total:.0f}",
        "exclus": con.execute("SELECT count(*) FROM exclus").fetchone()[0],
        "exclus_tentatives": con.execute(
            "SELECT count(DISTINCT tentative) FROM mouvements WHERE de IN (SELECT compte FROM exclus) "
            "OR vers IN (SELECT compte FROM exclus)").fetchone()[0],
        "tout_reseaux": int(reseaux[0]), "tout_jour": par_jour(0),
        "tout_part": f"{100 * dossiers[0] / mesures.comptes_actifs:.0f}",
        "projection": nombre(int(projection)), "tirages": TIRAGES,
    }
    reglages = [("combinaison", k) for k in frontiere(mesures)] + [
        (s, seul(i, j)) for i, s in enumerate(SCENARIOS) for j in range(N_CRANS - 1)]
    lignes = [[nom, *("" if x is None else x for x in en_seuils(k)), dossiers[k], round(dossiers[k] / JOURS, 1),
               reseaux[k], completes[k], coupees[k]] for nom, k in reglages]
    return {c: "\n".join(x) if isinstance(x, list) else x for c, x in v.items()}, lignes


def main():
    if not BASE.exists():
        print("Base absente : lancer d'abord python -m seuil charger", file=sys.stderr)
        return 2
    DOSSIER.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(BASE, read_only=True) as con:
        mesures = mesurer(con)
        v, lignes = valeurs(con, mesures)
    dessiner(mesures, DOSSIER / "courbe.png")
    ecrire_csv(DOSSIER / "courbe.csv",
               ["reglage", *(f"seuil {s.lower()}" for s in SCENARIOS), "dossiers", "dossiers par jour",
                "reseaux detectes", "tentatives completes detectees", "tentatives tronquees detectees"], lignes)
    (DOSSIER / "README.md").write_text(MODELE.read_text(encoding="utf-8").format_map(v), encoding="utf-8")
    print(f"{DOSSIER.relative_to(RACINE)} : README.md, courbe.png et courbe.csv")
    return 0

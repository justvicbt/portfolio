"""Phase 5 : le fichier que lit le site, et les valeurs attendues par ses tests."""

import json
import shutil
import sys
from collections import Counter

import duckdb
import numpy as np

from seuil import regler
from seuil.charger import BASE, RACINE
from seuil.dessin import places
from seuil.publies import publies
from seuil.regler import N_CRANS, compter_par_crans, retenu
from seuil.scenarios import CRANS, FENETRE_1, SCENARIOS
from seuil.schemas import DOSSIER as SCHEMAS
from seuil.schemas import NOMS
from seuil.sous_le_seuil import noter_utiles

DONNEES = RACINE / "site" / "public" / "donnees"
PARITE = RACINE / "site" / "tests" / "parite.json"
LICENCE = "LICENCE-CDLA-Sharing-1.0.txt"
KAGGLE = "https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml"


def effectifs(con, table):
    """[m, d, c, p, comptes, m, d, c, p, comptes, ...] : les comptes qui franchissent au moins un cran."""
    tableau = compter_par_crans(con, table)
    tableau[0, 0, 0, 0] = 0
    return [int(x) for crans in np.argwhere(tableau) for x in (*crans, tableau[tuple(crans)])]


def dessiner_reseaux(con, mesures, fenetre):
    """Un dictionnaire par réseau actif, sans numéro de compte, ni banque, ni date, ni montant exact."""
    reseau = {t: r for t, r, *_ in mesures.tentatives}
    continuent = {r for _, r, _, tronquee in mesures.tentatives if tronquee}
    schemas = {}
    for _, r, schema, _ in mesures.tentatives:
        schemas.setdefault(r, Counter())[list(NOMS).index(schema)] += 1
    paiements = {}
    for tentative, *paiement in con.execute(
            "SELECT tentative, de, vers, dollars, horodatage < $mesure::TIMESTAMP FROM mouvements "
            "WHERE horodatage >= $debut::TIMESTAMP AND horodatage < $fin::TIMESTAMP ORDER BY horodatage, id",
            {"debut": fenetre[0], "mesure": fenetre[1], "fin": fenetre[2]}).fetchall():
        if tentative in reseau:
            paiements.setdefault(reseau[tentative], []).append(paiement)

    lignes = []
    for r, crans in zip(mesures.reseaux, mesures.crans_reseaux):
        rangs = {}
        couples = [tuple(rangs.setdefault(c, len(rangs)) for c in (de, vers)) for de, vers, *_ in paiements[r]]
        place = places(couples)
        gros, avant = max(p[2:] for p in paiements[r])
        lignes.append({
            "crans": [int(c) for c in crans],
            "points": [x for c in range(len(rangs)) for x in place[c]],
            "liens": [c for couple in dict.fromkeys(couples) for c in couple],
            "paiements": len(couples),
            "tentatives": schemas[r].total(),
            "schemas": [s for s, _ in sorted(schemas[r].items(), key=lambda x: (-x[1], x[0]))],
            "montant": int(float(f"{sum(p[2] for p in paiements[r]):.1e}")),
            "suite": r in continuent,
            # Il aurait franchi un cran de Montant élevé plus haut si les alertes avaient commencé avant lui.
            "gros_avant": avant and bool(np.searchsorted(CRANS["Montant élevé"], gros, side="right") > crans[0]),
        })
    return sorted(lignes, key=lambda x: -x["tentatives"])


def attendus(con, mesures):
    """Dossiers, dossiers utiles et réseaux vus pour les 28 561 réglages.

    Chaque valeur brute est comparée à chaque seuil : ni crans, ni effectifs groupés, donc rien
    de ce que contient le fichier du site.
    """
    def compter(valeurs, n):
        """valeurs : {scénario: (rangs des unités, valeurs)}."""
        vus = np.zeros((4, N_CRANS, -(-n // 64)), dtype=np.uint64)
        for i, s in enumerate(SCENARIOS):
            for j, seuil in enumerate(CRANS[s]):
                masque = np.zeros(vus.shape[2] * 64, dtype=bool)
                masque[valeurs[s][0][valeurs[s][1] >= seuil]] = True
                vus[i, j] = np.packbits(masque).view(np.uint64)
        total = []
        for m in range(N_CRANS):
            for d in range(N_CRANS):
                deux = vus[0, m] | vus[1, d]
                for c in range(N_CRANS):
                    total += np.bitwise_count(deux | vus[2, c] | vus[3]).sum(axis=1).tolist()
        return total

    def lire(table):
        n = con.execute(f"SELECT count(DISTINCT compte) FROM {table}").fetchone()[0]
        lignes = con.execute(f"SELECT scenario, dense_rank() OVER (ORDER BY compte) - 1 AS rang, valeur FROM {table}").fetchnumpy()
        return compter({s: (lignes["rang"][lignes["scenario"] == s], lignes["valeur"][lignes["scenario"] == s])
                        for s in SCENARIOS}, n)

    n = len(mesures.reseaux)
    return {"dossiers": lire("scores"), "utiles": lire("scores_utiles"),
            "reseaux": compter({s: (np.arange(n), mesures.valeurs_reseaux[s]) for s in SCENARIOS}, n)}


def exporter(con, fenetre=FENETRE_1):
    """(contenu du fichier du site, valeurs attendues par les tests)."""
    mesures = regler.mesurer(con, fenetre)
    noter_utiles(con)
    return {
        "source": "AMLworld, jeu HI-Small, IBM. Du 5 au 10 septembre 2022.",
        "mention": "Données simulées, aucun compte réel.",
        "modification": "Extrait transformé à partir de HI-Small : effectifs regroupés, comptes sans numéro, montants arrondis.",
        "origine": KAGGLE,
        "licence": "CDLA-Sharing-1.0",
        "jours": regler.JOURS,
        "scenarios": [{"nom": s, "crans": CRANS[s]} for s in SCENARIOS],
        "retenu": list(retenu()),
        "schemas": list(NOMS),
        "comptes": effectifs(con, "scores"),
        "utiles": effectifs(con, "scores_utiles"),
        "reseaux": dessiner_reseaux(con, mesures, fenetre),
    }, attendus(con, mesures)


def ecrire(chemin, contenu):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(contenu, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{chemin.relative_to(RACINE)} : {chemin.stat().st_size / 1000:.0f} Ko")


def main():
    ecrire(DONNEES / "mesures.json", publies())
    if not BASE.exists():
        print("Base absente : lancer d'abord python -m seuil charger", file=sys.stderr)
        return 2
    with duckdb.connect(BASE, read_only=True) as con:
        contenu, parite = exporter(con)
    ecrire(DONNEES / "reglages.json", contenu)
    ecrire(PARITE, parite)
    shutil.copyfile(SCHEMAS / LICENCE, DONNEES / LICENCE)
    return 0

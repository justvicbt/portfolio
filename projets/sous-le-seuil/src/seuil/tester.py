"""Phase 3 : le test final, selon docs/protocole.md. Rien ne s'affiche avant la fin du calcul."""

import csv
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime

import duckdb
import numpy as np

from seuil import charger, regler
from seuil.charger import BASE, FIN_PERIODE, FIN_PERIODE_MEDIUM, RACINE, nombre
from seuil.regler import a_volume_egal, hors_tentative, points, retenu
from seuil.reseaux import relier
from seuil.scenarios import FENETRE_1, FENETRE_2, REGLAGE
from seuil.schemas import NOMS

TIRAGES = 2000
GRAINE = 2022
PLANCHER_C1 = 0.436                  # 53,6 % sur la moitié non réglée de HI-Small, moins 10 points
VOLUME_HI_SMALL = 1e4 * 5546 / 378133  # dossiers pour 10 000 comptes actifs, réglage retenu
TOLERANCE_C3 = 0.25

PROTOCOLE = RACINE / "docs" / "protocole.md"
DOSSIER = RACINE / "docs" / "test"
FENETRES = {"HI-Small": (FENETRE_1,), "HI-Medium": (FENETRE_1, FENETRE_2)}
FINS = {"HI-Small": FIN_PERIODE, "HI-Medium": FIN_PERIODE_MEDIUM}


@dataclass
class Unites:
    """Réseaux ou tentatives d'une ou plusieurs fenêtres, avec la part détectée par chaque méthode."""

    fenetre: np.ndarray
    bloc: np.ndarray      # réseau reconstruit sur toute la période : l'unité tirée au sort
    schema: np.ndarray
    tronquee: np.ndarray
    reglage: np.ndarray
    passage: np.ndarray   # Compte de passage seul, au même nombre de dossiers
    actifs: np.ndarray    # comptes les plus actifs, au même nombre de dossiers

    @classmethod
    def reunir(cls, morceaux):
        return cls(*(np.concatenate([getattr(m, c) for m in morceaux]) for c in cls.__annotations__))


def mesurer_fenetre(con, numero, fenetre, blocs):
    """(réseaux, tentatives, chiffres de la fenêtre)."""
    m = regler.mesurer(con, fenetre)
    crans = np.array(retenu())
    dossiers = int(m.dossiers[retenu()])

    def unites(crans_unites, valeurs, blocs_unites, schemas, tronquees):
        return Unites(
            np.full(len(blocs_unites), numero), np.array(blocs_unites), np.array(schemas), np.array(tronquees),
            np.any(crans_unites > crans, axis=1).astype(float),
            a_volume_egal(m.scores["Compte de passage"], valeurs["Compte de passage"], dossiers),
            a_volume_egal(m.scores["Activité"], valeurs["Activité"], dossiers))

    bloc_du_reseau = {r: blocs[t] for t, r, *_ in m.tentatives}
    vides = [""] * len(m.reseaux)
    reseaux = unites(m.crans_reseaux, m.valeurs_reseaux, [bloc_du_reseau[r] for r in m.reseaux],
                     vides, [False] * len(vides))
    tentatives = unites(m.crans_tentatives, m.valeurs_tentatives, [blocs[t] for t, *_ in m.tentatives],
                        [t[2] for t in m.tentatives], [t[3] for t in m.tentatives])
    gros, taille = Counter(t[1] for t in m.tentatives).most_common(1)[0]
    hors, hors_total, hors_exclus = hors_tentative(con, REGLAGE, fenetre)
    return reseaux, tentatives, {
        "dossiers": dossiers, "comptes": m.comptes_actifs, "volume": 1e4 * dossiers / m.comptes_actifs,
        "gros": taille, "gros_vu": bool(reseaux.reglage[m.reseaux.index(gros)]),
        "hors": hors.get("Tous", 0), "hors_total": hors_total, "hors_exclus": hors_exclus,
        "exclus": con.execute("SELECT count(*) FROM exclus").fetchone()[0]}


class Tirages:
    """Bootstrap apparié : on tire des blocs avec remise, les mêmes pour toutes les mesures."""

    def __init__(self, blocs, tirages=TIRAGES, graine=GRAINE):
        self.blocs = np.unique(blocs)
        n = len(self.blocs)
        self.poids = np.random.default_rng(graine).multinomial(n, np.full(n, 1 / n), size=tirages).astype(float)

    def moyenne(self, valeurs, blocs):
        """(moyenne par unité, borne basse, borne haute à 95 %)."""
        rang = np.searchsorted(self.blocs, blocs)
        total = self.poids @ np.bincount(rang, valeurs, len(self.blocs))
        effectif = self.poids @ np.bincount(rang, minlength=len(self.blocs))
        bas, haut = np.quantile(total[effectif > 0] / effectif[effectif > 0], [0.025, 0.975])
        return float(np.mean(valeurs)), float(bas), float(haut)


def conditions(reseaux, tentatives, fenetres, tirages):
    """[(nom, énoncé, résultat, remplie)], dans l'ordre du protocole."""
    fan_in = tentatives.schema == "FAN-IN"
    c1 = tirages.moyenne(reseaux.reglage, reseaux.bloc)
    c2 = tirages.moyenne(reseaux.reglage - reseaux.actifs, reseaux.bloc)
    c4 = tirages.moyenne((tentatives.reglage - tentatives.passage)[fan_in], tentatives.bloc[fan_in])
    bas, haut = (VOLUME_HI_SMALL * (1 + signe * TOLERANCE_C3) for signe in (-1, 1))
    volumes = [f["volume"] for f in fenetres]
    return [
        ("C1, tenue", f"part de réseaux détectés : borne basse au-dessus de {pourcent(PLANCHER_C1)}",
         part(c1), c1[1] > PLANCHER_C1),
        ("C2, utilité", "écart aux comptes les plus actifs, en réseaux : borne basse au-dessus de 0",
         ecart(c2), c2[1] > 0),
        ("C3, volume", f"dossiers pour 10 000 comptes entre {virgule(bas)} et {virgule(haut)}, dans chaque fenêtre",
         " ; ".join(virgule(v) for v in volumes), all(bas <= v <= haut for v in volumes)),
        ("C4, couverture", "écart à Compte de passage seul, en tentatives FAN-IN : borne basse au-dessus de 0",
         ecart(c4), c4[1] > 0),
    ]


def virgule(x):
    return f"{x:,.1f}".replace(",", " ").replace(".", ",")


def pourcent(x):
    return f"{points(x, False)} %"


def part(m):
    return f"{pourcent(m[0])} [{points(m[1], False)} ; {points(m[2], False)}]"


def ecart(m):
    demontre = "" if m[1] > 0 or m[2] < 0 else ", non démontré"
    return f"{points(m[0])} points [{points(m[1])} ; {points(m[2])}]{demontre}"


def rediger(jeu, reseaux, tentatives, fenetres, tirages, version):
    """La page de résultats, verdict compris."""
    definitif = jeu == "HI-Medium"
    verdict = [
        f"| {nom} | {enonce} | {resultat} | {'**remplie**' if ok else '**non remplie**'} |"
        for nom, enonce, resultat, ok in conditions(reseaux, tentatives, fenetres, tirages)]

    def groupe(nom, unites, choix):
        n = int(choix.sum())
        if not n:
            return f"| {nom} | 0 | – | – | – | – |"
        vus = [u[choix].sum() for u in (unites.reglage, unites.passage)]
        return (f"| {nom} | {nombre(n)} | {nombre(int(vus[0]))} | {part(tirages.moyenne(unites.reglage[choix], unites.bloc[choix]))} "
                f"| {virgule(vus[1])} | {ecart(tirages.moyenne((unites.reglage - unites.passage)[choix], unites.bloc[choix]))} |")

    entete = ["| | Nombre | Détectés | Part détectée | Compte de passage seul | Écart |", "|---|---:|---:|---|---:|---|"]
    tous = np.ones(len(reseaux.bloc), bool)
    numeros = range(1, len(fenetres) + 1)
    colonnes = " | ".join(f"Fenêtre {i}" for i in numeros)
    lignes_fenetres = [
        ("Dossiers", lambda f: nombre(f["dossiers"])), ("Dossiers par jour", lambda f: nombre(round(f["dossiers"] / 6))),
        ("Comptes actifs", lambda f: nombre(f["comptes"])),
        ("Dossiers pour 10 000 comptes", lambda f: virgule(f["volume"])),
        ("Comptes exclus", lambda f: nombre(f["exclus"])),
        ("Plus gros réseau (tentatives actives)", lambda f: f"{f['gros']}, {'vu' if f['gros_vu'] else 'manqué'}"),
        ("Blanchiment hors tentative vu", lambda f: f"{nombre(f['hors'])} sur {nombre(f['hors_total'])} "
                                                    f"({pourcent(f['hors'] / max(1, f['hors_total']))})"),
        ("dont parti d'un compte exclu", lambda f: nombre(f["hors_exclus"]))]
    return "\n".join([
        f"# Test final sur {jeu}" if definitif else f"# Répétition du test sur {jeu}", "",
        "Données **simulées** (AMLworld, IBM). Page générée par `python -m seuil tester`, "
        f"code au commit {version}. Règles : [protocole](../protocole.md).", "",
        "Les résultats sont publiés tels quels, échecs compris." if definitif else
        "**Ce n'est pas un résultat.** Le réglage a été choisi sur ces mêmes données. Cette page vérifie seulement "
        "que le code du test redonne les chiffres de la phase 2.", "",
        "## Conditions", "", "Intervalles à 95 %.", "",
        "| | Condition | Mesuré | |", "|---|---|---|---|", *verdict, "",
        "## Sans verdict", "",
        "Compte de passage seul ouvre le même nombre de dossiers que le réglage. Écarts en points.", "",
        "### Réseaux", "", *entete, groupe("Ensemble", reseaux, tous),
        *(groupe(f"Fenêtre {i}", reseaux, reseaux.fenetre == i) for i in numeros if len(fenetres) > 1), "",
        "### Tentatives", "", *entete, groupe("Ensemble", tentatives, np.ones(len(tentatives.bloc), bool)),
        groupe("Complètes", tentatives, ~tentatives.tronquee), groupe("Tronquées", tentatives, tentatives.tronquee),
        *(groupe(s, tentatives, tentatives.schema == s) for s in NOMS), "",
        "### Par fenêtre", "", f"| | {colonnes} |", "|---" * (len(fenetres) + 1) + "|",
        *(f"| {nom} | {' | '.join(lire(f) for f in fenetres)} |" for nom, lire in lignes_fenetres), ""])


def tester(con, jeu, version):
    con.execute((RACINE / "sql" / "taux.sql").read_text(encoding="utf-8"))
    con.execute((RACINE / "sql" / "mouvements.sql").read_text(encoding="utf-8"))
    blocs = relier(con.execute("SELECT DISTINCT tentative, unnest([de, vers]) FROM mouvements "
                               "WHERE horodatage < $f::TIMESTAMP", {"f": FINS[jeu]}).fetchall())
    mesures = [mesurer_fenetre(con, i, f, blocs) for i, f in enumerate(FENETRES[jeu], 1)]
    reseaux, tentatives = (Unites.reunir([m[i] for m in mesures]) for i in (0, 1))
    page = rediger(jeu, reseaux, tentatives, [m[2] for m in mesures], Tirages(reseaux.bloc), version)
    if jeu == "HI-Medium":
        return page, True
    comparaison, identique = comparer(reseaux, tentatives, mesures[0][2])
    return page + "\n" + comparaison, identique


def comparer(reseaux, tentatives, fenetre):
    """Pour la répétition : les chiffres de la phase 2, relus dans courbe.csv, contre ceux du test."""
    seuils = ["" if x is None else str(x) for x in REGLAGE.values()]
    with open(regler.DOSSIER / "courbe.csv", encoding="utf-8") as fichier:
        ligne = next(x for x in csv.reader(fichier) if x[0] == "combinaison" and x[1:5] == seuils)
    trouve = [fenetre["dossiers"], int(reseaux.reglage.sum()),
              *(int(tentatives.reglage[choix].sum()) for choix in (~tentatives.tronquee, tentatives.tronquee))]
    noms = ("Dossiers", "Réseaux détectés", "Tentatives complètes détectées", "Tentatives tronquées détectées")
    attendu = [int(ligne[i]) for i in (5, 7, 8, 9)]
    return "\n".join([
        "## Contre la phase 2", "", "| | Phase 2 | Test | |", "|---|---:|---:|---|",
        *(f"| {n} | {nombre(a)} | {nombre(t)} | {'identique' if a == t else '**différent**'} |"
          for n, a, t in zip(noms, attendu, trouve)), ""]), attendu == trouve


def git(*arguments):
    return subprocess.run(["git", *arguments], cwd=RACINE, capture_output=True, text=True, check=True).stdout.strip()


def verrou():
    """Ce qui interdit d'ouvrir HI-Medium, ou None."""
    if "**Statut : accepté" not in PROTOCOLE.read_text(encoding="utf-8"):
        return "le protocole n'est pas accepté"
    if git("status", "--porcelain", "--", "."):
        return "le code ou le protocole a des changements non commités"
    if (DOSSIER / "README.md").exists():
        return "le test a déjà été lancé, il ne se relance pas"
    return None


def main(jeu):
    base, page = BASE, DOSSIER / "repetition.md"
    if jeu == "HI-Medium":
        refus = verrou()
        if refus:
            print(f"HI-Medium reste fermé : {refus}.", file=sys.stderr)
            return 3
        base, page = BASE.with_name("hi-medium.duckdb"), DOSSIER / "README.md"
        if charger.absents(jeu):
            return 2
        if not base.exists():
            charger.charger(*charger.sources(jeu), base)
        with duckdb.connect(base, read_only=True) as con:
            texte, ecarts = charger.controler(con, charger.sources(jeu), charger.ATTENDUS_MEDIUM, FINS[jeu], jeu,
                                              "tester HI-Medium")
        charger.CONTROLE.with_name("controle_hi_medium.md").write_text(texte, encoding="utf-8")
        if ecarts:
            print("Écart dans le contrôle des données : test arrêté avant tout résultat.", file=sys.stderr)
            return 1
    print(f"{datetime.now():%H:%M} : calcul en cours", flush=True)
    with duckdb.connect(base, read_only=True) as con:
        texte, conforme = tester(con, jeu, git("describe", "--always", "--exclude=*", "--dirty=, avec des changements non commités"))
    DOSSIER.mkdir(parents=True, exist_ok=True)
    page.write_text(texte, encoding="utf-8")
    print(texte)
    return 0 if conforme else 1

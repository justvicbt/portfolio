"""Ajoute au site chaque Grand Prix terminé, et reprend ses corrections pendant 7 jours : python -m paddock actualiser

Chaque course est chargée seule, dans une base et un cache temporaires, puis contrôlée. Si un contrôle échoue, ou si rien n'a changé, rien
n'est écrit. Un contrôle qui échoue ouvre un ticket tout de suite, des données absentes seulement au bout de 3 jours. Les commits
et les tickets sont faits par .github/workflows/paddock-courses.yml, à partir du bilan (--bilan).

--date 2027-03-15T10:00Z : fait comme si on était à cette date, pour une répétition. Les données sont celles d'aujourd'hui.
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
import traceback
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd
from jsonschema import Draft202012Validator

from paddock.charger import charger_course, reprendre_trace
from paddock.socle import openf1
from paddock.socle.cleaning import neutralisation_windows
from paddock.socle.config import ROOT
from paddock.socle.db import create_schema, get_engine, read_sql

from . import confirmation
from .calibration import RESULTATS, SAISONS_REGLAGE, Prete, preparer, transversaux
from .calibration_v2 import lire_v2, reglages
from .classement import controler_course, tours_finis
from .controle import identite, role
from .course import MIN_ARRETS
from .export import NOMS, PUBLICATION, SITE, ecrire, ecrire_index, en_json, ligne_index, nom_de_fichier, publiable
from .moteur import confiance

ATTENTE = pd.Timedelta(hours=6)            # après l'arrivée prévue, avant de regarder
CORRECTIONS = pd.Timedelta(days=7)         # une course publiée est relue pendant ce temps
RECHERCHE = pd.Timedelta(days=30)          # une course absente est cherchée pendant ce temps
PATIENCE = pd.Timedelta(days=3)            # données absentes : avant d'ouvrir un ticket ; pneus manquants : avant de publier telle quelle
MAX_SANS_PNEUS = 3                         # pilotes classés aux pneus inconnus ; au-delà, OpenF1 a sans doute encore des relais à donner
PNEUS_INCONNUS = "pneus inconnus sur une partie de la course"     # la raison que donne course.py
ECART_MAX_S = 1e-3
# Ce qu'OpenF1 doit donner avant tout calcul ; les positions peuvent manquer, le tracé vient alors d'une autre année.
ATTENDUES = {"session_result": "le classement", "drivers": "les pilotes", "laps": "les tours", "stints": "les pneus",
             "pit": "les passages aux stands", "race_control": "les messages de la direction de course", "intervals": "les écarts",
             "weather": "la météo"}
OUVERTURES = {"ouvre une safety car": "SC", "ouvre une VSC": "VSC", "ouvre un drapeau rouge": "RED"}
SANS_EFFET = "THROUGH THE PIT LANE"        # le peloton passe par les stands : la safety car, elle, est déjà ouverte


class Attente(Exception):
    """Il manque des données, OpenF1 peut encore les donner : lesquelles, en français."""


class Refus(Exception):
    """Un contrôle a échoué, il faut regarder : la raison, en français."""


def a_traiter(maintenant: pd.Timestamp, courses: list[dict], presentes: set[str], publication: dict) -> list[dict]:
    """Grands Prix finis depuis 6 h et absents du site, ou publiés et finis depuis moins de 7 jours."""
    out = []
    for s in sorted(courses, key=lambda s: s["date_start"]):
        nom, age = nom_de_fichier(s["year"], s["circuit_short_name"]), maintenant - pd.Timestamp(s["date_end"])
        if s["session_name"] == "Race" and not s.get("is_cancelled") and publiable(nom, publication) \
                and ATTENTE <= age <= (CORRECTIONS if nom in presentes else RECHERCHE):
            out.append(s | {"fichier": nom, "age": age})
    return out


@contextmanager
def cache_temporaire():
    """Rien n'est lu dans data/raw/, qui garderait une réponse périmée, et rien n'y est écrit."""
    avant = openf1.RAW_DIR
    with tempfile.TemporaryDirectory() as dossier:
        openf1.RAW_DIR = Path(dossier)
        try:
            yield
        finally:
            openf1.RAW_DIR = avant


@contextmanager
def base_temporaire():
    """Une base vide, le temps d'une course : la base du projet n'est ni lue ni modifiée."""
    avant = os.environ.get("DATABASE_URL")
    with tempfile.TemporaryDirectory() as dossier:
        os.environ["DATABASE_URL"] = f"sqlite:///{dossier}/course.db"
        try:
            engine = get_engine()
            create_schema(engine)
            yield engine
            engine.dispose()
        finally:
            os.environ.pop("DATABASE_URL")
            if avant is not None:
                os.environ["DATABASE_URL"] = avant


def _lire(nom: str, **params) -> list[dict]:
    try:
        return openf1.get(nom, **params)
    except openf1.requests.HTTPError as exc:
        if exc.response is not None and exc.response.status_code == 404:      # OpenF1 répond parfois 404 au lieu d'une liste vide
            return []
        raise


def charger(engine, annee: int, circuit: str, session_key: int) -> None:
    """Télécharge la course et la range dans la base. Le cache évite de redemander ce qui vient d'être vérifié."""
    if vides := [texte for nom, texte in ATTENDUES.items() if not _lire(nom, session_key=session_key)]:
        raise Attente(f"OpenF1 ne donne pas encore {', '.join(vides)}")
    stats = charger_course(engine, annee, circuit, telemetrie=False)
    if "enrichissement" in stats:
        raise Refus(f"classement ou météo illisibles : {stats['enrichissement']}")


def _precedentes(annee: int, circuit: str):
    """Le même circuit, de la saison précédente à la première du réglage ; une édition annulée est passée."""
    for a in range(annee - 1, min(SAISONS_REGLAGE) - 1, -1):
        yield from (s for s in _lire("sessions", year=a, session_name="Race", circuit_short_name=circuit) if not s.get("is_cancelled"))


def completer(engine, gp: dict) -> Prete:
    """La course prête à rejouer. S'il manque la perte aux stands ou le tracé, charge le même circuit une saison plus tôt."""
    sk, air = gp["session_key"], reglages(gp["session_key"], gp["circuit_short_name"])[0]["air"]
    precedentes = _precedentes(gp["year"], gp["circuit_short_name"])
    while True:
        p = preparer(engine, sk, air)
        sans_perte = p.niveau == "indisponible" and confiance(p.course, p.modele, MIN_ARRETS)[0] != "indisponible"
        trace = bool(read_sql(engine, "SELECT COUNT(*) FROM circuit_trace WHERE session_key = :k", k=sk).iloc[0, 0]) or reprendre_trace(engine, sk)
        autre = next(precedentes, None) if sans_perte or not trace else None
        if autre is None:
            if not trace:
                raise Attente("le tracé du circuit manque, et aucune saison précédente ne le donne")
            return p
        try:
            charger(engine, autre["year"], autre["circuit_short_name"], autre["session_key"])
        except (Attente, Refus):         # une édition incomplète : on remonte d'une saison de plus
            continue


def controler_neutralisations(messages: pd.DataFrame) -> list[str]:
    """Chaque message qui ouvre une safety car, une VSC ou un drapeau rouge tombe dans une fenêtre du même type ; aucun libellé inconnu."""
    m = messages.assign(date=pd.to_datetime(messages["date"], utc=True, format="ISO8601"))
    fenetres, refus = neutralisation_windows(m), []
    for x in m.itertuples():
        r = role(x.category, x.flag, x.message)
        if r in OUVERTURES and not ((fenetres["status"] == OUVERTURES[r]) & (fenetres["start"] <= x.date) & (x.date <= fenetres["end"])).any():
            refus.append(f"« {x.message} » n'a ouvert aucune neutralisation")
        elif r == "ignoré" and x.category == "SafetyCar" and SANS_EFFET not in x.message.upper():
            refus.append(f"message de safety car inconnu : « {x.message} »")
    return refus


def controler_classement(p: Prete, numeros: dict[str, int], officiel: list[dict], ecarts: pd.DataFrame) -> list[str]:
    """Pilotes, tours et places face au classement officiel ; un écart expliqué, une sanction après l'arrivée par exemple, passe."""
    c, refus = p.course, []
    tours = {r["driver_number"]: r["number_of_laps"] or 0 for r in officiel}
    causes = dict(zip(ecarts["pilote"], ecarts["cause"])) if len(ecarts) else {}
    if inconnus := sorted(set(tours) - set(numeros.values())):
        refus.append(f"pilotes classés mais inconnus : {', '.join(map(str, inconnus))}")
    if absents := [d for d, n in numeros.items() if tours.get(n) and d not in c.pilotes]:
        refus.append(f"aucun tour pour {', '.join(absents)}")
    if 1 not in c.places.values():
        refus.append("pas de vainqueur au classement")
    if c.n_tours != max(tours.values(), default=0):
        refus.append(f"{c.n_tours} tours dans les données, {max(tours.values(), default=0)} au classement")
    for d in c.places:
        if d in c.pilotes and tours_finis(c, d) != tours.get(numeros[d]) and not causes.get(d):
            refus.append(f"{d} : {tours_finis(c, d)} tours dans les données, {tours.get(numeros[d])} au classement")
    refus += [f"place de {e.pilote} inexpliquée : {e.officielle}e au classement, {e.calculee}e d'après les heures"
              for e in ecarts.itertuples() if not e.cause] if len(ecarts) else []
    return refus


def controler(engine, p: Prete, f: dict) -> tuple[list[str], str]:
    """Raisons de ne pas publier, et ce qui a été vérifié."""
    sk = p.course.session_key
    schema = Draft202012Validator(json.loads((SITE.parent / "schemas" / "course.json").read_text()))
    refus = [f"format : {'/'.join(map(str, e.path))} {e.message[:200]}" for e in schema.iter_errors(f)]
    messages = read_sql(engine, "SELECT date, category, flag, scope, sector, message FROM race_control WHERE session_key = :k ORDER BY msg_id", k=sk)
    numeros = read_sql(engine, "SELECT acronym, driver_number FROM drivers WHERE session_key = :k", k=sk)
    ecarts = controler_course(sk)[1]
    refus += controler_classement(p, dict(numeros.itertuples(index=False, name=None)), openf1.get("session_result", session_key=sk), ecarts)
    refus += controler_neutralisations(messages)
    pire, n = 0.0, 0
    if p.niveau != "indisponible":
        communs, reglage = reglages(sk, p.course.circuit)
        lus = identite(p, transversaux(communs, p.niveau), lire_v2(reglage, p.niveau))
        pire, n = max((max(x["ecart_v1_s"], x["ecart_v2_s"]) for x in lus), default=0.0), len(lus)
        if not pire < ECART_MAX_S:
            refus.append(f"le vrai plan ne redonne pas la vraie course, écart de {pire:.3f} s")
    vu = f"{len(p.course.pilotes)} pilotes, {p.course.n_tours} tours, places différentes de l'officielle et expliquées : {len(ecarts)}"
    return refus, vu + (f", identité vérifiée sur {n} pilotes, à {pire:.3f} s près".replace(".", ",") if n else "")


def _vitest(*args: str, **env) -> None:
    r = subprocess.run(["npx", "--no-install", "vitest", "run", *args], cwd=SITE.parent, env=os.environ | env, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-6000:], r.stderr[-6000:], file=sys.stderr)
        fautes = list(dict.fromkeys(x.strip() for x in (r.stdout + r.stderr).splitlines() if "FAIL" in x))
        raise Refus(f"tests du site : {' ; '.join(fautes[:3]) or 'échec du lancement'}")


def controler_site(f: dict, nom: str) -> int:
    """Les tests du site avec le nouveau fichier en place, puis la parité TypeScript sur des scénarios de cette course."""
    _vitest()
    if not any(p["modifiable"] for p in f["pilotes"]):
        return 0
    with tempfile.TemporaryDirectory() as dossier:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "ecrire_parite.py"), "--course", nom, "--sortie", dossier], check=True, capture_output=True)
        _vitest("tests/parite.test.ts", "-t", "mêmes heures que Python", PARITE=dossier)
        return len(json.loads((Path(dossier) / "parite.json").read_text()))


def proche(a, b) -> bool:
    """Même contenu. Le dernier chiffre d'une régression change d'un processeur à l'autre : ce n'est pas une correction."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(proche(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(proche, a, b))
    if isinstance(a, float) or isinstance(b, float):
        return isinstance(a, (int, float)) and isinstance(b, (int, float)) and math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-12)
    return a == b


def traiter(gp: dict) -> tuple[dict, str] | None:
    """Charge, contrôle et écrit une course. None si le site a déjà la même. Lève Attente ou Refus sans rien laisser derrière."""
    chemin, index = SITE / "donnees" / f"{gp['fichier']}.json", SITE / "donnees" / "index.json"
    avant = {x: x.read_bytes() if x.exists() else None
             for x in (chemin, index, RESULTATS / confirmation.CAS, RESULTATS / confirmation.CUMUL)}
    with base_temporaire() as engine:
        charger(engine, gp["year"], gp["circuit_short_name"], gp["session_key"])
        p = completer(engine, gp)
        f = json.loads(json.dumps(en_json(engine, gp["session_key"])))
        if avant[chemin] and proche(json.loads(avant[chemin]), f):
            return None
        refus, vu = controler(engine, p, f)
        if refus:
            raise Refus(" ; ".join(refus))
        if (n := sans_pneus(f)) > MAX_SANS_PNEUS:
            if gp["age"] < PATIENCE:
                raise Attente(f"{n} pilotes classés ont des pneus inconnus. Sans correction d'OpenF1, elle sera publiée telle quelle 3 jours après l'arrivée")
            vu += f", {n} pilotes classés aux pneus inconnus après 3 jours d'attente"
        cas = confirmation.evaluer(p) if gp["year"] == confirmation.SAISON else None
    try:
        lu = json.loads(avant[index])
        ecrire(chemin, f)
        ecrire_index(index.parent, [c for c in lu["courses"] if c["fichier"] != gp["fichier"]] + [ligne_index(f)], lu["commit"], gp["jour"])
        scenarios = controler_site(f, gp["fichier"])
        if cas is not None:
            confirmation.ajouter(cas, gp["year"], gp["circuit_short_name"])
    except BaseException:
        for x, contenu in avant.items():
            x.unlink(missing_ok=True) if contenu is None else x.write_bytes(contenu)
        raise
    return f, vu + (f", {scenarios} scénarios identiques en TypeScript" if scenarios else "")


def sans_pneus(f: dict) -> int:
    return sum(p["classe"] and p["raison"] == PNEUS_INCONNUS for p in f["pilotes"])


def ticket(gp: dict, nom: str, raison: str, presente: bool) -> dict:
    fin = (pd.Timestamp(gp["date_end"]) + (CORRECTIONS if presente else RECHERCHE)).strftime("%d/%m/%Y")
    quoi = "Les corrections de cette course sont refusées. La version déjà publiée reste en ligne." if presente \
        else "Cette course n'est pas sur le site."
    return {"titre": f"Paddock : {nom} {gp['year']}, {'corrections refusées' if presente else 'course absente du site'}",
            "corps": f"{quoi}\n\n**Raison au dernier passage** : {raison}\n\nLe programme réessaie deux fois par jour jusqu'au {fin}. "
                     f"Pour lancer un passage tout de suite : onglet Actions, « Paddock, nouvelles courses », « Run workflow ».\n"}


def actualiser(maintenant: pd.Timestamp) -> dict:
    """Un passage complet. Rend le bilan : message de commit (null : rien à publier), tickets à ouvrir, compte rendu."""
    index = json.loads((SITE / "donnees" / "index.json").read_text())
    presentes, publication = {c["fichier"] for c in index["courses"]}, json.loads(PUBLICATION.read_text())
    courses = [s for a in sorted({(maintenant - RECHERCHE).year, maintenant.year}) for s in _lire("sessions", year=a, session_name="Race")]
    travaux = a_traiter(maintenant, courses, presentes, publication)
    lignes, faits, details, tickets = [], [], [], []
    for gp in travaux:
        circuit, presente = gp["circuit_short_name"], gp["fichier"] in presentes
        nom = NOMS.get(circuit, circuit)
        try:
            fait = traiter(gp | {"jour": maintenant.date()})
        except Exception as exc:       # une course illisible n'empêche pas les autres ; la raison va dans le ticket
            connue, absente = isinstance(exc, (Attente, Refus)), isinstance(exc, (Attente, openf1.Indisponible, openf1.requests.RequestException))
            if not connue:
                traceback.print_exc()
            raison = str(exc) if connue else f"{type(exc).__name__} : {str(exc).splitlines()[0] if str(exc) else ''}"
            lignes.append(f"{nom} {gp['year']} : rien n'est publié. {raison}")
            if not absente or gp["age"] >= PATIENCE and not presente:
                tickets.append(ticket(gp, nom, raison, presente))
            continue
        if fait is None:
            lignes.append(f"{nom} {gp['year']} : déjà à jour")
            continue
        f, vu = fait
        faits.append(f"{nom} {gp['year']} {'corrigé' if presente else 'ajouté'}")
        niveau, raison = f["confiance"].values()
        details.append(f"{nom} {gp['year']} : {niveau}{f', {raison}' if raison else ''}. {vu}.")
        if not any(x["modifiable"] for x in f["pilotes"]):
            details.append("Publiée en consultation seule.")
        if circuit not in NOMS:
            details.append(f"Circuit sans nom français, à ajouter à NOMS dans export.py : {circuit}.")
    lu = json.loads((SITE / "donnees" / "index.json").read_text())
    closes = {(c["saison"], c["circuit"]) for c in lu["courses"] if maintenant - pd.Timestamp(c["date"], tz="UTC") > CORRECTIONS + pd.Timedelta(days=1)}
    if confirmation.rendre_verdict(closes):
        faits.append("verdict de la confirmation")
    if faits:
        page = SITE / "fiabilite.json"
        ecrire(page, json.loads(page.read_text()) | {"confirmation": confirmation.resume()})
    message = f"Paddock : {', '.join(faits)}\n\n" + "\n".join(details) + "\n" if faits else None
    return {"message": message, "tickets": tickets, "compte_rendu": [*details, *lignes] or ["Aucun Grand Prix à ajouter ni à relire."]}


def main() -> None:
    a = argparse.ArgumentParser(prog="python -m paddock actualiser", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--date", type=pd.Timestamp, default=pd.Timestamp.now(tz="UTC"))
    a.add_argument("--bilan", type=Path, help="fichier JSON où écrire le message de commit et les tickets")
    o = a.parse_args()
    try:
        with cache_temporaire():
            bilan = actualiser(o.date if o.date.tzinfo else o.date.tz_localize("UTC"))
    except openf1.AccesRefuse as exc:
        if "live" not in str(exc).lower():
            raise
        bilan = {"message": None, "tickets": [], "compte_rendu": ["Séance de F1 en direct : OpenF1 ne répond pas gratuitement. Réessai au prochain passage."]}
    print("\n".join(bilan["compte_rendu"]))
    if o.bilan:
        o.bilan.write_text(json.dumps(bilan, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()

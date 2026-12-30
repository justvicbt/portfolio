"""Phase 5 : les chiffres des pages Fiabilité et Méthode, relus dans docs/. Aucune base n'est ouverte, rien n'est recalculé."""

import re

from seuil.charger import RACINE
from seuil.lire import lire_resultats
from seuil.schemas import NOMS
from seuil.sous_le_seuil import lire_releves

DOCS = RACINE / "docs"


def nombres(texte):
    """« +21,0 points [+15,4 ; +26,3] » donne [21.0, 15.4, 26.3]."""
    return [(float if "," in n else int)(n.replace(" ", "").replace(",", ".").replace("−", "-"))
            for n in re.findall(r"[+−]?(?:\d{1,3}(?: \d{3})+|\d+)(?:,\d+)?", texte)]


def trouver(chemin, motif):
    """Les nombres du seul passage de la page qui suit ce motif."""
    passages = re.findall(motif, (DOCS / chemin).read_text(encoding="utf-8"))
    if len(passages) != 1:
        raise ValueError(f"docs/{chemin} : {len(passages)} passage(s) pour « {motif} », un seul attendu")
    return nombres(passages[0])


def tableaux(chemin):
    return lire_resultats((DOCS / chemin).read_text(encoding="utf-8"))


def conditions(test, lecture):
    lues = {}
    for nom, (condition, mesure, verdict) in ((n, c) for n, c in test.items() if re.match(r"C\d, ", n)):
        if nom == "C3, volume":
            pour, mini, maxi = nombres(condition)
            valeurs = {"pour": pour, "min": mini, "max": maxi, "mesures": nombres(mesure)}
        else:
            valeurs = dict(zip(("seuil", "mesure", "de", "a"), nombres(condition) + nombres(mesure), strict=True))
        lues[nom[:2]] = {**valeurs, "remplie": verdict == "**remplie**", "attendue": lecture[nom][0] == "remplie"}
    return lues


def publies():
    test, lecture = tableaux("test/README.md"), tableaux("test/lecture.md")
    small, medium = tableaux("donnees/controle.md"), tableaux("donnees/controle_hi_medium.md")

    def controle(jeu, mesure):
        return nombres(jeu[mesure][1])[0]

    prevu, perte = trouver("protocole.md", r"donne en moyenne [\d,]+ % à ce budget\. J'accepte d'en perdre \d+ points")
    reseaux, vus, *_, passage, ecart, de, a = trouver("test/README.md", r"### Réseaux\n\n.*\n.*\n(\| Ensemble .*)")
    relus, chances, collecte = trouver("sous-le-seuil/README.md", r"\*\*Relire \d+ dossiers .*\*\*")
    return {
        "mention": "Chiffres mesurés sur des données simulées (AMLworld, IBM), relus dans docs/ par python -m seuil exporter.",
        "niveau": trouver("test/README.md", r"Intervalles à \d+ %")[0],
        "conditions": conditions(test, lecture),
        "prevu": prevu,
        "perte": perte,
        "total": {"reseaux": reseaux, "vus": vus, "passage": int(passage), "ecart": ecart, "de": de, "a": a},
        "completes": dict(zip(("ecart", "de", "a"), nombres(test["Complètes"][4]), strict=True)),
        "schemas": [dict(zip(("schema", "tentatives", "vues", "passage", "ecart", "de", "a", "demontre"),
                             (s, *(nombres(x)[0] for x in cases[:3]), *nombres(cases[4]), "non démontré" not in cases[4]),
                             strict=True))
                    for s, cases in lecture.items() if s in NOMS],
        "banque": {
            "transactions": controle(medium, "Transactions"),
            "fois": round(nombres(lecture["jeu 01/09"][2])[0]),
            "ecart": trouver("test/lecture.md", r"à [\d,]+ % près au plus")[0],
            "exclus": trouver("test/lecture.md", r"même nombre de comptes exclus, \d+, dans")[0],
            "volume": trouver("test/lecture.md", r"n'a bougé que de \S+ % et \S+ % par rapport"),
        },
        "utiles": [list(r["Réglage retenu", None][1::-1]) for r in lire_releves().values()],
        "etude": {"relus": relus, "chances": chances, "collecte": collecte},
        "donnees": {
            "transactions": controle(small, "Transactions"),
            "blanchiment": controle(small, "dont blanchiment"),
            "hors_tentative": controle(small, "dont hors de toute tentative listée"),
            "queue": [controle(small, "dont blanchiment, après le 10 septembre"), controle(small, "Lignes après le 10 septembre")],
            "devises": controle(small, "Devises"),
            "listees": controle(small, "Lignes de Patterns"),
            "hors_ach": controle(small, "Transactions de tentatives hors ACH"),
            "exclus": trouver("scenarios/README.md", r"\d+ comptes ont eu 100 contreparties")[0],
            "parti_des_exclus": trouver("scenarios/README.md", r"mais \d+ des [\d ]+ transactions de blanchiment hors tentative"),
            "test_hors_tentative": [nombres(x)[:2] for x in test["Blanchiment hors tentative vu"]],
        },
    }

"""Cas de référence pour le moteur TypeScript, calculés par le moteur Python à partir des seuls fichiers du site.

    python scripts/ecrire_parite.py       # écrit site/tests/parite.json et site/tests/distributions.json
    python scripts/ecrire_parite.py --course 2027-sakhir --sortie DOSSIER   # parite.json pour une seule course (actualiser.py)

parite.json : des scénarios de chaque situation (safety car, VSC, drapeau rouge, tours de retard, trafic, pénalité déplacée,
arrêt raté gardé ou retiré, déplacé sous neutralisation, tour perdu ou gagné, arrêt déplacé, ajouté ou supprimé), heures attendues au scénario central puis avec 5 tirages fixés.
distributions.json : médiane et intervalle à 80 % du gain sur 1 000 tirages, avec leur variation d'une graine à l'autre.
"""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from paddock.rejeu.calibration import SEED
from paddock.rejeu.export import GOMMES, SITE, lire
from paddock.rejeu.moteur import TRAINS_MAX, Pilote, apparier, arrets_rates, arrivee, etat_pneu, refus, rejouer, suivre_rates
from paddock.rejeu.moteur_v2 import FENETRES_MAX, arriver_v2, central_v2, file, rejouer_v2, tirer_v2

TESTS = SITE.parent / "tests"
PAR_SITUATION = 16
TIRAGES_FIXES, TIRAGES, GRAINES = 5, 1000, 30
SITUATIONS = ("arrêt raté neutralisé", "arrêt raté", "arrêt normal", "tour perdu ou gagné", "drapeau rouge", "tours de retard", "pénalité déplacée", "safety car", "VSC", "arrêt supprimé", "arrêt ajouté", "trafic",
              "arrêt déplacé")
SUZUKA = ("2025-suzuka", "NOR", [(1, "MEDIUM", 0), (18, "HARD", 0)], False)


class TiragesArrondis:
    """Générateur de numpy dont les nombres sont arrondis et gardés, pour que TypeScript parte exactement des mêmes."""

    def __init__(self, graine):
        self.rng, self.lus = np.random.default_rng(graine), []

    def _garder(self, x):
        self.lus.append(x)
        return x

    def standard_normal(self, forme):
        return self._garder(np.round(self.rng.standard_normal(forme), 6))

    def random(self, forme):
        return self._garder(np.round(self.rng.random(forme), 6))

    def choice(self, valeurs, forme):
        return valeurs[self._garder(self.rng.integers(0, len(valeurs), forme))]


def plans_possibles(course, plan, gommes):
    """(nom, plan) : arrêts déplacés, un arrêt ajouté au milieu du plus long relais, un arrêt supprimé."""
    for pas in (-7, -4, -2, 3, 6):
        for i in range(1, len(plan)):
            yield "arrêt déplacé", [(d + pas * (k == i), g, a) for k, (d, g, a) in enumerate(plan)]
    fins = [p[0] for p in plan[1:]] + [course.n_tours + 1]
    i = max(range(len(plan)), key=lambda k: fins[k] - plan[k][0])
    for g in gommes:
        yield "arrêt ajouté", [*plan[:i + 1], ((plan[i][0] + fins[i]) // 2, g, 0), *plan[i + 1:]]
    for i in range(1, len(plan)):
        reste = plan[:i] + plan[i + 1:]
        yield "arrêt supprimé", reste
        for g in gommes:                 # le train gardé change de gomme si le règlement l'impose
            yield "arrêt supprimé", [*reste[:-1], (reste[-1][0], g, 0)]


def situations(p, par, plan, nom, tir, normal) -> list[str]:
    """Ce que traverse le pilote à partir du tour où sa course diverge."""
    entrees = {x[0] - 1 for x in plan[1:]}
    rates = suivre_rates(p, par, plan, normal)
    premier = next((n for n in range(2, p.fin + 1) if etat_pneu(plan, n) != etat_pneu(p.plan, n) or (n in entrees) != (n in p.entrees)
                    or n in rates.refaits), None)
    if premier is None:
        return []
    out, etats = [nom], set(p.etat[premier:p.fin + 1])
    if normal:
        out.append("arrêt normal")
    elif rates.ajouts:
        out.append("arrêt raté")
    if not normal and any(p.etat[e] in ("SC", "RED", "VSC") for e in apparier(sorted(p.entrees), sorted(entrees)).values()
                          if e not in p.entrees) and arrets_rates(p, par):
        out.append("arrêt raté neutralisé")
    out += [texte for texte, e in (("safety car", "SC"), ("VSC", "VSC"), ("drapeau rouge", "RED")) if e in etats]
    if any(f[1] >= premier and np.nanmin(p.TT[f[0]]) <= p.T[f[0] - 1] for f in p.fenetres):
        out.append("tours de retard")
    T, reste = arriver_v2(p, par, plan, tir, rates=rates)
    if arrivee(p, T, reste)[0][0] != p.fin:
        out.append("tour perdu ou gagné")
    if p.penalites:
        purges = [next((e for e in sorted(entrees) if p.etat[e] != "RED" and T[0, e] > h), None) for h, _ in p.penalites]
        if purges != p.course.purges(p.nom):
            out.append("pénalité déplacée")
    elif np.abs(rejouer(p, par, plan, tir, duels=False, file=file, rates=rates) - T)[:, 1:].max() > 2:
        out.append("trafic")
    return out


def candidats(chemin) -> list[tuple]:
    course, par = lire(json.loads(chemin.read_text()))
    out = []
    for d in (sorted(set(course.pilotes) - set(course.raisons)) if par else ()):
        p = Pilote(course, d, par.modele, par.autres.air, penalites=True)
        tir = central_v2(par, len(p.rivaux), course.n_tours)
        essais = [(nom, plan, False) for nom, plan in plans_possibles(course, p.plan, par.modele.gommes)]
        if arrets_rates(p, par):
            essais += [("arrêt refait", p.plan, True)] + [(nom, plan, True) for nom, plan, _ in essais]
            # Le même arrêt, déplacé dans une neutralisation : il y garde son surcoût, sauf sous drapeau rouge.
            essais += [("arrêt déplacé", [(e + 1 if q[0] - 1 == rate else q[0], *q[1:]) for q in p.plan], False)
                       for rate in arrets_rates(p, par) for e in range(2, p.fin) if p.etat[e] in ("SC", "RED", "VSC")]
        for nom, plan, normal in essais:
            if refus(course, plan, par.modele.gommes) is None and (s := situations(p, par, plan, nom, tir, normal)):
                out.append((chemin.stem, d, plan, normal, s))
    return out


def choisir(tous: list[tuple]) -> list[tuple]:
    """Au moins PAR_SITUATION scénarios par situation, en changeant de course puis de pilote autant que possible."""
    rng, choisis = np.random.default_rng(SEED), [c for c in tous if c[:4] == SUZUKA]
    for situation in SITUATIONS:
        reste = [c for c in tous if situation in c[4] and c not in choisis]
        rng.shuffle(reste)
        while reste and sum(situation in c[4] for c in choisis) < PAR_SITUATION:
            vus = [(c[0], c[1]) for c in choisis if situation in c[4]]
            reste.sort(key=lambda c: (sum(c[0] == v[0] for v in vus), (c[0], c[1]) in vus))
            choisis.append(reste.pop(0))
    return choisis


def cas(scenario) -> dict:
    fichier, d, plan, normal, s = scenario
    course, par = lire(json.loads((SITE / "donnees" / f"{fichier}.json").read_text()))
    p = Pilote(course, d, par.modele, par.autres.air, penalites=True)
    n_r = len(p.rivaux)
    fige = TiragesArrondis([SEED, p.fin, course.col(d)])
    # Ordre des nombres dans tirer_v2 : paramètres, pertes, aléas des trains, duels, rivaux, bruit (inutile ici), file.
    tir = tirer_v2(par, n_r, course.n_tours, TIRAGES_FIXES, fige)
    m, pertes, aleas, duel, hasard, _, dans_la_file = fige.lus
    assert pertes.shape[1] == aleas.shape[1] == TRAINS_MAX and dans_la_file.shape[1] == FENETRES_MAX
    rates = suivre_rates(p, par, plan, normal)
    out = {"course": fichier, "pilote": d, "plan": [[x, GOMMES[g], int(a)] for x, g, a in plan], "normal": normal, "situations": s,
           "tirages": [{"m": m[i].tolist(), "pertes": pertes[i].tolist(), "aleas": aleas[i].tolist(), "duel": duel[i].tolist(),
                        "hasard": hasard[i].tolist(), "file": dans_la_file[i].tolist()} for i in range(TIRAGES_FIXES)], "attendus": []}
    for t in (central_v2(par, n_r, course.n_tours), tir):
        T, reste = arriver_v2(p, par, plan, t, rates=rates)
        tours, rangs = arrivee(p, T, reste)
        out["attendus"] += [{"passages": np.round(T[i, 1:], 6).tolist(), "reste": float(reste[i]), "tours": int(tours[i]),
                             "place": int(rangs[i])} for i in range(len(T))]
    return out


def distribution(scenario) -> dict:
    """Gain médian, bornes à 80 %, place moyenne et part des tours changés : moyenne et écart-type d'une graine à l'autre."""
    fichier, d, plan, normal, s = scenario
    course, par = lire(json.loads((SITE / "donnees" / f"{fichier}.json").read_text()))
    p = Pilote(course, d, par.modele, par.autres.air, penalites=True)
    lignes, rates = [], suivre_rates(p, par, plan, normal)
    for graine in range(GRAINES):
        T, reste = arriver_v2(p, par, plan, tirer_v2(par, len(p.rivaux), course.n_tours, TIRAGES, np.random.default_rng([SEED, graine])), rates=rates)
        (tours, rangs), gains = arrivee(p, T, reste), p.T[p.fin] + p.reste - (T[:, -1] + reste)
        memes = tours == p.fin           # au-delà de la moitié de tours changés, TypeScript ne donne pas de secondes : elles ne sont pas comparées
        lignes.append([*np.percentile(gains[memes] if memes.any() else gains, [10, 50, 90]), rangs.mean(), (~memes).mean()])
    a = np.array(lignes)
    return {"course": fichier, "pilote": d, "plan": [[x, GOMMES[g], int(age)] for x, g, age in plan], "normal": normal, "situations": s, "graines": GRAINES,
            "tirages": TIRAGES, **{nom: {"moyenne": float(a[:, k].mean()), "ecart_type": float(a[:, k].std(ddof=1))}
                                   for k, nom in enumerate(("bas", "mediane", "haut", "place", "change"))}}


def ecrire(dossier: Path, nom: str, cas: list[dict]) -> None:
    (dossier / f"{nom}.json").write_text(json.dumps(cas, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n")


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--course")
    a.add_argument("--sortie", type=Path)
    o = a.parse_args()
    if o.course:
        return ecrire(o.sortie, "parite", [cas(c) for c in choisir(candidats(SITE / "donnees" / f"{o.course}.json"))])
    fichiers = sorted(p for p in (SITE / "donnees").glob("*.json") if p.name != "index.json")
    TESTS.mkdir(exist_ok=True)
    with ProcessPoolExecutor() as pool:
        choisis = choisir([c for lot in pool.map(candidats, fichiers) for c in lot])
        parite = list(pool.map(cas, choisis))
        lots = choisis[:1]               # Suzuka, puis pour chaque situation le scénario le plus simple d'une autre course
        for s in SITUATIONS:             # avec peu de courses publiées, une situation peut manquer
            autres = [c for c in choisis if s in c[4] and (c[0], c[1]) not in {x[:2] for x in lots}]
            lots += sorted(autres, key=lambda c: (c[0] in {x[0] for x in lots}, len(c[4])))[:1]
        lois = list(pool.map(distribution, lots))
    for nom, t in (("parite", parite), ("distributions", lois)):
        ecrire(TESTS, nom, t)
    print(f"{len(parite)} scénarios dans {len({c['course'] for c in parite})} courses, {(TESTS / 'parite.json').stat().st_size / 1000:.0f} Ko")
    for s in SITUATIONS:
        ici = [c for c in parite if s in c["situations"]]
        print(f"  {s:20s} {len(ici):3d} scénarios, {len({c['course'] for c in ici})} courses")


if __name__ == "__main__":
    main()

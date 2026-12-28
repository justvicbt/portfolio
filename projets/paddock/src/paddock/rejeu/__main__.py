"""Rejeu d'une course avec d'autres arrêts, rivaux inchangés.

    python -m paddock rejeu --saison 2025 --courses Suzuka --pilote NOR --arrets 18
    python -m paddock rejeu --saison 2025 --courses Suzuka --pilote NOR --arrets 15 35 --gommes MEDIUM HARD HARD
    python -m paddock rejeu calibrer     # paramètres communs et cas de Suzuka, dans docs/rejeu/results/
    python -m paddock rejeu valider      # validation sur les vrais arrêts (docs/rejeu/protocole.md), même dossier
    python -m paddock rejeu figure       # figure de la validation, à partir de ses CSV
    python -m paddock rejeu calibrer-v2  # version 2 : réglage sur 2025 et 2026, effet, paramètres figés
    python -m paddock rejeu figer        # seulement les paramètres figés, pour 2023 et 2024 puis pour 2027
    python -m paddock rejeu controler    # contrôle des données de 2023 et 2024, base à part, sans aucune prévision
    python -m paddock rejeu classer      # pénalités en temps et classement recalculé, saisons de la base
    python -m paddock rejeu valider-v2   # versions 1 et 2 sur 2023 et 2024, base à part, une seule fois (protocole_v2.md)

--version 1 : le premier moteur, dont les intervalles sont trop étroits. Par défaut, la version 2 (docs/rejeu/README.md).
--arret-normal : retire le temps perdu à un arrêt raté. Sinon, il suit l'arrêt quand on le déplace.
--arrets : le dernier tour de chaque train. Sans --gommes, les gommes de la vraie course, dans le même ordre.
"""
import argparse
import sys

import numpy as np
import pandas as pd

from paddock.socle.db import get_engine, read_sql

from .calibration import RESULTATS, SEED, Prete, calibrer, preparer
from .calibration_v2 import parametrer, reglages
from .moteur import Parametres, Pilote, arrets_rates, arrivee, central, places, refus, rejouer, suivre_rates, tirer
from .moteur_v2 import ParametresV2, arriver_v2, central_v2, tirer_v2

TIRAGES = 1000
SUZUKA = (2025, "Suzuka", "NOR", (15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25))


def ouvrir(saison: int, circuit: str, resultats=RESULTATS, version: int = 1) -> tuple[Prete, Parametres]:
    """Course prête et ses paramètres ; ValueError si elle n'est pas rejouable."""
    engine = get_engine()
    sk = read_sql(engine, "SELECT session_key FROM sessions WHERE year = :y AND circuit = :c", y=saison, c=circuit)
    if sk.empty:
        raise ValueError(f"{circuit} {saison} n'est pas dans la base")
    p = preparer(engine, int(sk.iloc[0, 0]), reglages(int(sk.iloc[0, 0]), circuit, resultats)[0]["air"])
    if p.niveau == "indisponible":
        raise ValueError(f"{p.course.nom} n'est pas rejouable : {p.raison}")
    return p, parametrer(p, resultats, version)


def plan_choisi(reel, arrets: list[int], gommes: list[str] | None = None) -> list[tuple[int, str, int]]:
    """Un train garde l'âge de départ du vrai train de même rang et de même gomme ; sinon il est neuf."""
    if gommes is None and len(arrets) != len(reel) - 1:
        raise ValueError(f"le pilote s'est arrêté {len(reel) - 1} fois : donner --gommes pour changer ce nombre")
    gommes = gommes or [p[1] for p in reel]
    if len(gommes) != len(arrets) + 1:
        raise ValueError("il faut une gomme de plus que d'arrêts")
    ages = [reel[i][2] if i < len(reel) and reel[i][1] == g else 0 for i, g in enumerate(gommes)]
    return list(zip([1] + [a + 1 for a in arrets], gommes, ages))


def scenario(pilote: Pilote, par: Parametres, plan, tirages: int = TIRAGES, normal: bool = False) -> dict:
    """Gain (s) et place à l'arrivée : scénario central, puis tirages. En version 2, pénalités en temps et arrêts ratés
    compris ; le gain ne porte alors que sur les tirages où il court le même nombre de tours que dans la vraie course."""
    n_r, n_t = len(pilote.rivaux), pilote.course.n_tours
    v2, reel = isinstance(par, ParametresV2), pilote.T[pilote.fin] + pilote.reste
    rates = suivre_rates(pilote, par, plan, normal) if v2 else None
    au_centre, au_hasard = (central_v2, tirer_v2) if v2 else (central, tirer)

    def finir(tir):
        if not v2:
            T = rejouer(pilote, par, plan, tir)
            return T[:, -1], places(pilote, T[:, -1]), np.full(len(T), pilote.fin)
        T, reste = arriver_v2(pilote, par, plan, tir, rates=rates)
        return T[:, -1] + reste, *arrivee(pilote, T, reste)[::-1]
    centre, place, _ = finir(au_centre(par, n_r, n_t))
    fins, rangs, tours = finir(au_hasard(par, n_r, n_t, tirages, np.random.default_rng(SEED)))
    memes = tours == pilote.fin
    fins = fins[memes] if memes.any() else np.array([np.nan])
    bas, haut = np.percentile(reel - fins, [10, 90])
    return {"arrets": " ".join(str(p[0] - 1) for p in plan[1:]), "gain_central_s": float(reel - centre[0]),
            "place_centrale": int(place[0]), "gain_median_s": float(np.median(reel - fins)),
            "gain_bas_80": float(bas), "gain_haut_80": float(haut),
            **{f"part_place_{r}": float((rangs == r).mean()) for r in (1, 2, 3)},
            "part_place_4_ou_plus": float((rangs >= 4).mean()), "part_tour_perdu": float((tours < pilote.fin).mean()),
            "part_tour_gagne": float((tours > pilote.fin).mean())}


def reference(resultats=RESULTATS, version: int = 1) -> pd.DataFrame:
    """Le cas de référence : Norris à Suzuka 2025, arrêt déplacé."""
    saison, circuit, nom, tours = SUZUKA
    p, par = ouvrir(saison, circuit, resultats, version)
    pilote = Pilote(p.course, nom, par.modele, par.autres.air, penalites=version == 2)
    return pd.DataFrame([scenario(pilote, par, plan_choisi(pilote.plan, [n])) for n in tours]).drop(columns=["part_tour_perdu", "part_tour_gagne"])


def main() -> None:
    if sys.argv[1:2] == ["calibrer"]:
        calibrer()
        t = reference()
        t.to_csv(RESULTATS / "suzuka_2025_NOR.csv", index=False, float_format="%.4g")
        print(t.round(2).to_string(index=False))
        return
    if sys.argv[1:2] == ["valider"]:
        from .validation import valider
        print(valider()["validation_verdict"].round(3).to_string(index=False))
        return
    if sys.argv[1:2] == ["calibrer-v2"]:
        from .calibration_v2 import calibrer_v2, figer
        from .validation_v2 import effet_du_reglage
        calibrer_v2()
        figer()
        t = effet_du_reglage()
        reference(version=2).to_csv(RESULTATS / "suzuka_2025_NOR_v2.csv", index=False, float_format="%.4g")
        for nom in ("etapes", "verdict", "choix", "dosage", "situations"):
            print(t[nom].round(3).to_string(index=False), "\n")
        return
    if sys.argv[1:2] == ["figer"]:
        from .calibration_v2 import figer
        for nom, t in figer().items():
            print(f"{nom}.csv : {len(t)} lignes")
        return
    if sys.argv[1:2] == ["controler"]:
        from .controle import controler
        for nom, t in controler().items():
            t.to_csv(RESULTATS / f"controle_2023_2024_{nom}.csv", index=False, float_format="%.6g")
            print(f"{nom} : {len(t)} lignes")
        return
    if sys.argv[1:2] == ["classer"]:
        from .classement import controler_classements
        for t in controler_classements():
            print(t.to_string(index=False), "\n")
        return
    if sys.argv[1:2] == ["valider-v2"]:
        from .validation_v2 import valider_v2
        t = valider_v2()
        for nom in ("verdict", "choix", "dosage", "situations"):
            print(t[nom].round(3).to_string(index=False), "\n")
        return
    if sys.argv[1:2] == ["figure"]:
        from .figures import figure_validation
        return figure_validation()
    a = argparse.ArgumentParser(prog="python -m paddock rejeu", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--saison", type=int, required=True)
    a.add_argument("--courses", required=True, metavar="CIRCUIT")
    a.add_argument("--pilote", required=True)
    a.add_argument("--arrets", type=int, nargs="+", required=True)
    a.add_argument("--gommes", nargs="+")
    a.add_argument("--arret-normal", action="store_true")
    a.add_argument("--version", type=int, choices=(1, 2), default=2)
    o = a.parse_args()
    try:
        p, par = ouvrir(o.saison, o.courses, version=o.version)
        if o.pilote not in p.course.pilotes:
            raise ValueError(f"{o.pilote} n'a pas couru à {p.course.nom}")
        if o.pilote in p.course.raisons:
            raise ValueError(f"{o.pilote} n'est pas modifiable : {p.course.raisons[o.pilote]}")
        pilote = Pilote(p.course, o.pilote, par.modele, par.autres.air, penalites=o.version == 2)
        plan = plan_choisi(pilote.plan, o.arrets, o.gommes)
        if raison := refus(p.course, plan, p.modele.gommes):
            raise ValueError(f"plan refusé : {raison}")
    except ValueError as exc:
        sys.exit(str(exc))
    r = scenario(pilote, par, plan, normal=o.arret_normal)
    place = places(pilote, pilote.T[[pilote.fin]], reste=pilote.reste)[0]
    officielle = p.course.places.get(o.pilote)
    print(f"{p.course.nom}, {o.pilote} (confiance : {p.niveau}{f', {p.raison}' if p.raison else ''})")
    print(f"Réel : {' - '.join(f'{g} (tour {d}, âge {n})' for d, g, n in pilote.plan)}, {place}e "
          + ("en piste, avant pénalités" if o.version == 1 else "pénalités comprises"))
    if o.version == 2 and officielle != place:
        print(f"Classement officiel : {officielle}e, voir docs/rejeu/results/classements.csv")
    for (_, s), e in zip(pilote.penalites, p.course.purges(o.pilote)):
        print(f"Pénalité de {s:.0f} s, " + (f"purgée à l'arrêt du tour {e}" if e else "ajoutée au temps final"))
    if o.version == 2:
        disparus = suivre_rates(pilote, par, plan).disparus
        for e, s in arrets_rates(pilote, par).items():
            print(f"Arrêt raté au tour {e} ({s:.1f} s de plus que la normale) : " + (
                "surcoût retiré" if o.arret_normal else "arrêt supprimé, le surcoût disparaît" if e in disparus else "le surcoût suit l'arrêt"))
    print(f"Si les autres n'avaient rien changé, arrêt au tour {r['arrets'].replace(' ', ' puis ')} :")
    for part, texte in ((r["part_tour_perdu"], "un tour de retard de plus"), (r["part_tour_gagne"], "un tour de retard de moins")):
        if part:
            print(f"  finit avec {texte} dans {part:.0%} des simulations")
    if r["part_tour_perdu"] + r["part_tour_gagne"] <= 0.5:
        print(f"  gain entre {r['gain_bas_80']:+.1f} et {r['gain_haut_80']:+.1f} s (80 % des simulations"
              f"{' au même nombre de tours' if r['part_tour_perdu'] + r['part_tour_gagne'] else ''}), scénario central {r['gain_central_s']:+.1f} s")
    print("  place : " + ", ".join(f"{k}e {r[f'part_place_{k}']:.0%}" for k in (1, 2, 3))
          + f", 4e ou plus {r['part_place_4_ou_plus']:.0%}")


if __name__ == "__main__":
    main()

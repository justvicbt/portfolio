"""Contrôle des pénalités en temps et du classement recalculé, saisons de la base : deux tableaux dans docs/rejeu/results/.

    python -m paddock rejeu classer

penalites.csv : chaque pénalité, l'arrêt où elle est purgée et ce qu'en dit la durée d'immobilisation.
classements.csv : les pilotes dont la place recalculée n'est pas la place officielle, qui reste celle du site.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from paddock.socle import openf1
from paddock.socle.db import get_engine, read_sql

from .calibration import RESULTATS
from .course import Course, charger

TOLERANCE_S = 0.5            # entre l'écart officiel au vainqueur et le nôtre


def tours_finis(course: Course, pilote: str) -> int:
    return int(np.flatnonzero(np.isfinite(course.T[:, course.col(pilote)])).max(initial=0))


def classer(course: Course) -> pd.DataFrame:
    """Pilotes au classement officiel : le plus de tours, puis le temps final pénalités non purgées comprises."""
    t = pd.DataFrame([(d, course.places[d], tours_finis(course, d)) for d in course.places if d in course.pilotes],
                     columns=["pilote", "officielle", "tours"]).query("tours > 0")
    t["temps"] = [course.T[n, course.col(d)] + course.reste(d) for d, n in zip(t["pilote"], t["tours"])]
    t["calculee"] = t.sort_values(["tours", "temps"], ascending=[False, True]).assign(r=range(1, len(t) + 1))["r"]
    t["rang_officiel"] = t["officielle"].rank().astype(int)      # sans les abandons classés, que la place officielle compte
    return t.sort_values("officielle").reset_index(drop=True)


def causes(t: pd.DataFrame, officiel: dict[str, dict], messages: pd.Series, abandons: dict[str, int] | None = None) -> pd.Series:
    """Pourquoi chaque place recalculée diffère de l'officielle, d'après les écarts officiels ; vide si on ne sait pas.

    Une sanction prise après l'arrivée n'est pas dans les messages : elle se lit dans l'écart officiel au vainqueur.
    abandons : place officielle des pilotes qui ont abandonné, mais assez roulé pour être classés."""
    t = t.set_index("pilote")
    gap = pd.Series({d: officiel.get(d, {}).get("gap_to_leader") for d in t.index}, dtype=object)
    connus = gap.map(lambda g: isinstance(g, (int, float))) & (t["tours"] == t["tours"].max())
    # Origine commune : la plupart des pilotes n'ont pas de sanction, la médiane des décalages est donc le vrai décalage.
    ecart = gap[connus].astype(float) - t["temps"][connus]
    ecart -= ecart.median()
    propres = {}
    for d in t.index:
        en_moins = t["tours"][d] - (officiel.get(d, {}).get("number_of_laps") or t["tours"][d])
        enquete = messages[messages.str.contains(rf"\({d}\).*INVESTIGATED AFTER THE RACE", na=False)]
        motif = enquete.iloc[-1].split(" - ")[-1].split(" (")[0].lower() if len(enquete) else ""
        s = 5 * round(ecart[d] / 5) if d in ecart else 0
        if en_moins > 0:
            propres[d] = f"{en_moins} tour de moins au classement officiel" + (f", après enquête ({motif})" if motif else "")
        elif s and abs(ecart[d] - s) < TOLERANCE_S:
            propres[d] = f"{s} s ajoutées après l'arrivée" if s > 0 else f"pénalité de {-s} s annulée après l'arrivée"
        elif d not in ecart and motif:
            propres[d] = f"sanction probable après enquête ({motif}), sans écart officiel pour la chiffrer"
    out = {}
    for d in t.index[t["calculee"] != t["rang_officiel"]]:
        inverses = [x for x in t.index if (t["calculee"][x] < t["calculee"][d]) != (t["rang_officiel"][x] < t["rang_officiel"][d])]
        if d in propres:
            out[d] = propres[d]
        elif all(x in propres for x in inverses):
            out[d] = "décalé par " + ", ".join(inverses)
        elif len(inverses) == 1 and {d, inverses[0]} <= set(ecart.index):
            (a, b), x = sorted((d, inverses[0]), key=t["officielle"].get), inverses[0]
            nous, eux = abs(t["temps"][d] - t["temps"][x]), gap[b] - gap[a]
            if max(nous, eux) < TOLERANCE_S:
                out[d] = f"{nous:.3f} s entre {a} et {b} dans nos heures, {eux:.3f} s à l'officiel".replace(".", ",")
    for d in t.index[(t["calculee"] == t["rang_officiel"]) & (t["calculee"] != t["officielle"])]:
        devant = [x for x, place in (abandons or {}).items() if place < t["officielle"][d]]
        if devant:
            out[d] = f"{', '.join(devant)} : abandon, mais classé devant"
    return pd.Series(out, dtype=object)


def _officiel(session_key: int) -> dict[int, dict]:
    try:
        return {r["driver_number"]: r for r in openf1.get("session_result", session_key=session_key)}
    except (openf1.requests.RequestException, RuntimeError):
        return {}


def controler_course(session_key: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Pénalités, et pilotes dont la place recalculée n'est pas l'officielle ; cause vide si on ne sait pas l'expliquer."""
    engine = get_engine()
    c = charger(engine, session_key)
    ici = {"annee": c.annee, "circuit": c.circuit}
    messages = read_sql(engine, "SELECT message FROM race_control WHERE session_key = :k ORDER BY msg_id", k=session_key)["message"]
    numeros = read_sql(engine, "SELECT acronym, driver_number FROM drivers WHERE session_key = :k",
                       k=session_key).set_index("acronym")["driver_number"]
    p = read_sql(engine, "SELECT d.acronym AS pilote, p.lap_number AS tour, p.stop_duration_s AS arret, p.lane_duration_s AS voie "
                         "FROM pit_stops p JOIN drivers d USING (session_key, driver_number) WHERE session_key = :k", k=session_key)
    passages, medianes = p.set_index(["pilote", "tour"]), p[["arret", "voie"]].median()

    penalites = []
    for d in sorted(c.penalites):
        en_tout = {e: sum(s for (_, s), x in zip(c.penalites[d], c.purges(d)) if x == e) for e in c.purges(d)}
        for (heure, s), e in zip(c.penalites[d], c.purges(d)):
            r = {**ici, "pilote": d, "secondes": s, "heure_sanction_s": heure, "tour_purge": e, "raison_ecarte": c.raisons.get(d, "")}
            if e is not None:
                lu = passages.loc[(d, e)] if (d, e) in passages.index else pd.Series({"arret": np.nan, "voie": np.nan})
                r |= {"fin_du_tour_purge_s": c.T[e, c.col(d)], "arret_s": lu["arret"], "arret_median_s": medianes["arret"],
                      "voie_s": lu["voie"], "voie_mediane_s": medianes["voie"]}
                # Immobilisation si OpenF1 la donne, sinon temps en plus dans la voie des stands.
                r["confirmee"] = bool(lu["arret"] >= en_tout[e] if pd.notna(lu["arret"]) else lu["voie"] - medianes["voie"] >= 0.8 * en_tout[e])
            penalites.append(r)

    t = classer(c)
    faux = t[t["calculee"] != t["officielle"]]
    if faux.empty:
        return pd.DataFrame(penalites), pd.DataFrame()
    officiel = _officiel(session_key)
    abandons = read_sql(engine, "SELECT d.acronym, r.position FROM results r JOIN drivers d USING (session_key, driver_number) "
                                "WHERE session_key = :k AND r.status <> 'FINISHED' AND r.position IS NOT NULL", k=session_key)
    pourquoi = causes(t, {d: officiel.get(int(n), {}) for d, n in numeros.items()}, messages, dict(abandons.to_numpy()))
    faux = faux.assign(cause=faux["pilote"].map(pourquoi).fillna(""), **ici)
    return pd.DataFrame(penalites), faux[["annee", "circuit", "pilote", "officielle", "rang_officiel", "calculee", "cause"]]


def controler_classements(sortie=RESULTATS) -> tuple[pd.DataFrame, pd.DataFrame]:
    sessions = read_sql(get_engine(), "SELECT session_key FROM sessions ORDER BY date_start")["session_key"]
    with ProcessPoolExecutor() as pool:
        lus = list(pool.map(controler_course, map(int, sessions)))
    penalites, classements = (pd.concat([x[i] for x in lus if len(x[i])], ignore_index=True) for i in (0, 1))
    penalites["tour_purge"] = penalites["tour_purge"].astype("Int64")
    penalites.to_csv(sortie / "penalites.csv", index=False, float_format="%.6g")
    classements.to_csv(sortie / "classements.csv", index=False)
    return penalites, classements

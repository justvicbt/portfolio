"""Une course prête à rejouer : heures de passage, plans de pneus, fenêtres neutralisées, pilotes modifiables."""
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from paddock.socle.config import FuelModel
from paddock.socle.db import read_sql
from paddock.strategie.degradation import load_clean_laps
from paddock.tableau.data import race_laps

NEUTRE = ("SC", "RED")       # la place dans la file compte, les écarts d'avant sont effacés
TOURS_RELANCE = 5            # tours examinés après un drapeau rouge
RATIO_RELANCE = 1.2
RATIO_LENT = 1.07            # au-delà, un tour n'est plus représentatif (même seuil que le socle)
MIN_ARRETS = 5
PART_PLUIE = 0.05
LIBERATION = r"LAPPED CARS? .*OVERTAKE"
PENALITE = r"(\d+) SECOND TIME PENALTY FOR CAR \d+ \((\w+)\)"
RATIO_REPARATION = 2         # fois la durée médiane dans la voie des stands
STATUTS = {"DNF": "abandon", "DSQ": "disqualifié", "DNS": "n'a pas pris le départ"}


@dataclass
class Course:
    """Tableaux indexés [tour, pilote], ligne 0 vide : la ligne n est la fin du tour n."""
    session_key: int
    circuit: str
    annee: int
    n_tours: int
    pilotes: list[str]
    T: np.ndarray                # heure de passage à la fin du tour, en secondes depuis le départ
    duree: np.ndarray
    etat: np.ndarray             # état de la piste ; un nouveau départ après drapeau rouge compte comme RED
    gomme: np.ndarray            # None si OpenF1 ne donne pas les vrais pneus
    age: np.ndarray
    propre: np.ndarray           # tour propre au sens du socle
    stands: np.ndarray           # passage dans la voie des stands pendant le tour, ou sortie
    plans: dict[str, list[tuple[int, str, int]]]   # (premier tour, gomme, âge au premier tour)
    raisons: dict[str, str]      # pilote non modifiable : pourquoi
    classes: set[str]            # pilotes à l'arrivée, ni abandon ni disqualification
    propres: pd.DataFrame = field(repr=False)      # tours propres, sans correction de carburant
    pluie: float = 0.0
    liberations: tuple[float, ...] = ()   # messages autorisant les retardataires à reprendre leur tour, en secondes
    passages_longs: frozenset = frozenset()   # (pilote, tour) : passage aux stands de plus de 2 fois la durée médiane
    penalites: dict[str, tuple[tuple[float, float], ...]] = field(default_factory=dict)   # (heure de la sanction, secondes)
    places: dict[str, int] = field(default_factory=dict)      # classement officiel des pilotes à l'arrivée

    @property
    def nom(self) -> str:
        return f"{self.circuit} {self.annee}"

    def col(self, pilote: str) -> int:
        return self.pilotes.index(pilote)

    def arrets(self, pilote: str) -> set[int]:
        """Tours d'entrée aux stands : le dernier tour de chaque train."""
        return {p[0] - 1 for p in self.plans[pilote][1:]}

    def purges(self, pilote: str) -> list[int | None]:
        """Tour d'entrée où chaque pénalité est purgée : le premier changement de pneus fini après la sanction. None : elle
        s'ajoute au temps final. On compare les heures : le tour de la sanction est celui du premier, pas celui du pilote.
        Un changement sous drapeau rouge ne purge rien, la voiture est déjà arrêtée."""
        j = self.col(pilote)
        libres = [e for e in sorted(self.arrets(pilote)) if self.etat[e, j] != "RED"]
        return [next((e for e in libres if self.T[e, j] > heure), None) for heure, _ in self.penalites.get(pilote, ())]

    def reste(self, pilote: str) -> float:
        """Pénalités jamais purgées, en secondes."""
        return float(sum(s for (_, s), e in zip(self.penalites.get(pilote, ()), self.purges(pilote)) if e is None))


def fin_relance(laps: pd.DataFrame) -> int | None:
    """Dernier tour de la fenêtre d'un drapeau rouge : le nouveau départ se reconnaît à la lenteur du plateau."""
    rouge = laps.loc[laps["track_status"] == "RED", "lap_number"]
    if rouge.empty:
        return None
    fin, ref = int(rouge.max()), laps.loc[laps["is_clean"] == 1, "lap_time_s"].median()
    mediane = laps.groupby("lap_number")["lap_time_s"].median()
    lents = [n for n in range(fin + 1, fin + TOURS_RELANCE + 1) if mediane.get(n, 0) > RATIO_RELANCE * ref]
    return max(lents, default=fin)


def decalage(laps: pd.DataFrame, debuts: set) -> int:
    """1 si OpenF1 fait commencer le nouveau train au tour d'entrée (Monaco, Montréal, Melbourne), sinon 0."""
    passages = set(map(tuple, laps.loc[laps["is_pit_in_lap"] == 1, ["driver", "lap_number"]].to_numpy()))
    apres = sum((d, n) in passages and (d, n - 1) not in passages for d, n in debuts)
    avant = sum((d, n - 1) in passages and (d, n) not in passages for d, n in debuts)
    return int(apres > avant)


def _plan(g: pd.DataFrame, dec: int) -> list[tuple[int, str, int]]:
    """Trains successifs ; avec un décalage, le premier tour du train est encore couru sur l'ancien."""
    plan = []
    for _, r in g.groupby("stint_number", sort=True):
        r = r.iloc[0]
        d = dec if plan else 0
        plan.append((int(r["lap_number"]) + d, r["compound"], int(r["tyre_age"]) + d))
    return plan


def _raison(g: pd.DataFrame, plan, dec: int, statut: str, n_tours: int) -> str | None:
    """Pourquoi ce pilote n'est pas modifiable, ou None."""
    if statut != "FINISHED":
        return STATUTS[statut]
    if g["lap_end"].isna().any() or list(g["lap_number"]) != list(range(1, len(g) + 1)):
        return "des tours manquent dans les données"
    if g["compound"].isna().any() or g["stint_number"].isna().any():
        return "pneus inconnus sur une partie de la course"
    if len(g) < n_tours / 2:
        return "moins de la moitié de la course"
    etat = dict(zip(g["lap_number"], g["track_status"]))
    passages = set(g.loc[g["is_pit_in_lap"] == 1, "lap_number"])
    entrees = {p[0] - 1 for p in plan[1:]}
    if any(n not in passages and etat[n] != "RED" and etat.get(n + 1) != "RED" for n in entrees):
        return "un changement de pneus sans passage aux stands"
    if any(n not in entrees and etat[n] not in NEUTRE for n in passages if n < len(g)):
        return "un passage aux stands sans changement de pneus"
    return None


def _reparations(passages: pd.DataFrame) -> set[str]:
    """Pilotes restés bien trop longtemps dans la voie des stands : déplacer l'arrêt effacerait la réparation."""
    p = passages[passages["etat"] != "RED"]
    return set(p.loc[p["duree"] > RATIO_REPARATION * p["duree"].median(), "driver"])


def _passages_longs(passages: pd.DataFrame, laps: pd.DataFrame) -> frozenset:
    """Passages de plus de 2 fois la durée médiane dans la voie des stands, hors drapeau rouge.

    OpenF1 en oublie (Stroll, Melbourne 2026 : un tour de 1 168 s sans passage). Un tour en course libre qui dépasse
    d'autant le tour propre médian compte donc aussi."""
    p = passages[passages["etat"] != "RED"]
    seuil = RATIO_REPARATION * p["duree"].median()
    libres = laps[laps["track_status"].isin(["GREEN", "YELLOW"]) & (laps["lap_number"] > 1)]
    lents = libres[libres["lap_time_s"] > laps.loc[laps["is_clean"] == 1, "lap_time_s"].median() + seuil]
    return frozenset(map(tuple, p.loc[p["duree"] > seuil, ["driver", "lap_number"]].to_numpy())
                     ) | frozenset(map(tuple, lents[["driver", "lap_number"]].to_numpy()))


def _liberations(messages: pd.DataFrame, t0: pd.Timestamp) -> tuple[float, ...]:
    """Heures des messages « LAPPED CARS MAY NOW OVERTAKE THE SAFETY CAR », en secondes depuis le départ."""
    m = messages[messages["message"].str.upper().str.contains(LIBERATION, regex=True, na=False)]
    return tuple((pd.to_datetime(m["date"], utc=True, format="ISO8601") - t0).dt.total_seconds())


def _penalites(messages: pd.DataFrame, t0: pd.Timestamp) -> tuple[dict, dict]:
    """Pénalités en temps annoncées, puis purgées, par pilote : (heure en secondes depuis le départ, secondes)."""
    m = messages["message"].str.extract(PENALITE).set_axis(["secondes", "pilote"], axis=1).assign(
        heure=(pd.to_datetime(messages["date"], utc=True, format="ISO8601") - t0).dt.total_seconds(),
        purgee=messages["message"].str.contains("PENALTY SERVED", na=False)).dropna()
    return tuple({d: tuple(zip(g["heure"], g["secondes"].astype(float))) for d, g in m[m["purgee"] == p].groupby("pilote")}
                 for p in (False, True))


def _purgees_sans_arret(course: Course, purgees: dict) -> dict[str, tuple]:
    """Pilotes dont une pénalité est annoncée purgée sans qu'aucun changement de pneus ne le permette : elle est déjà dans
    leurs temps, mais on ne sait pas la déplacer. Rend ce qui leur reste de pénalités."""
    out = {}
    for d, p in course.penalites.items():
        sans = [q for q, e in zip(p, course.purges(d)) if e is None]
        en_trop = len(purgees.get(d, ())) - (len(p) - len(sans))
        if en_trop > 0:
            out[d] = tuple(q for q in p if q not in sans[:en_trop])
    return out


def charger(engine, session_key: int) -> Course:
    sk = int(session_key)
    s = read_sql(engine, "SELECT circuit, year, total_laps FROM sessions WHERE session_key = :k", k=sk).iloc[0]
    n_tours = int(s["total_laps"])
    laps = race_laps(engine, sk).sort_values(["driver", "lap_number"])
    laps = laps[laps["lap_number"] <= n_tours].copy()
    fin = fin_relance(laps)
    if fin is not None:
        debut = laps.loc[laps["track_status"] == "RED", "lap_number"].max()
        laps.loc[laps["lap_number"].between(debut, fin), "track_status"] = "RED"
    res = read_sql(engine, "SELECT d.acronym AS driver, r.status, r.position FROM results r JOIN drivers d "
                           "USING (session_key, driver_number) WHERE session_key = :k", k=sk).set_index("driver")
    debuts = set(laps[laps["stint_number"] > 1].groupby(["driver", "stint_number"])["lap_number"].min()
                 .reset_index(level=1, drop=True).items())
    dec = decalage(laps, debuts)

    pilotes = sorted(laps["driver"].unique())
    # Miami 2025 : OpenF1 ne donne aucun tour avant le 25e.
    t0 = laps.loc[laps["lap_number"] == laps["lap_number"].min(), "date_start"].min()

    def grille(valeurs, vide=np.nan, dtype=float):
        out = np.full((n_tours + 1, len(pilotes)), vide, dtype=dtype)
        out[laps["lap_number"].to_numpy(), laps["driver"].map(pilotes.index).to_numpy()] = valeurs
        return out

    T = grille((laps["lap_end"] - t0).dt.total_seconds())
    duree = np.full_like(T, np.nan)
    duree[2:] = np.diff(T[1:], axis=0)
    passages = read_sql(engine, """
        SELECT d.acronym AS driver, p.lap_number, p.lane_duration_s AS duree, l.track_status AS etat
        FROM pit_stops p JOIN drivers d USING (session_key, driver_number)
        LEFT JOIN laps l USING (session_key, driver_number, lap_number)
        WHERE p.session_key = :k AND p.lane_duration_s IS NOT NULL""", k=sk)
    reparations = _reparations(passages)
    plans, raisons = {}, {}
    for d, g in laps.groupby("driver"):
        connu = g.dropna(subset=["stint_number", "compound"])
        plans[d] = _plan(connu, dec) if len(connu) else []
        statut = res["status"].get(d, "DNS")
        raison = _raison(g, plans[d], dec, statut, n_tours)
        if raison:
            raisons[d] = raison
        elif d in reparations:
            raisons[d] = "un arrêt bien plus long qu'un changement de pneus"
    clean = load_clean_laps(engine, FuelModel(sec_per_kg=0.0))   # la tendance du modèle B prend le carburant
    messages = read_sql(engine, "SELECT date, message FROM race_control WHERE session_key = :k ORDER BY msg_id", k=sk)
    penalites, purgees = _penalites(messages, t0)
    course = Course(
        sk, s["circuit"], int(s["year"]), n_tours, pilotes, T, duree,
        etat=grille(laps["track_status"], "", object),
        gomme=grille(laps["compound"].where(laps["compound"].notna(), None), None, object),
        age=grille(laps["tyre_age"].astype(float)), propre=grille(laps["is_clean"] == 1, False, bool),
        stands=grille((laps["is_pit_in_lap"] == 1) | (laps["is_pit_out_lap"] == 1), False, bool),
        plans=plans, raisons=raisons, classes=set(res.index[res["status"] == "FINISHED"]),
        propres=clean[clean["session_key"] == sk].copy(),
        pluie=float(laps["compound"].isin(["INTERMEDIATE", "WET"]).mean()),
        liberations=_liberations(messages, t0), passages_longs=_passages_longs(passages, laps),
        penalites={d: p for d, p in penalites.items() if d in pilotes},
        places=res.loc[(res["status"] == "FINISHED") & res["position"].notna(), "position"].astype(int).to_dict())
    for d, p in _purgees_sans_arret(course, purgees).items():
        course.penalites[d] = p
        course.raisons.setdefault(d, "une pénalité purgée sans changement de pneus")
    return course

"""Nettoyage des tours : état de la piste, pneus, trafic, tours aberrants, carburant."""
import re

import numpy as np
import pandas as pd

from .config import DRY_COMPOUNDS, CleaningRules, FuelModel

STATUS_PRIORITY = {"GREEN": 0, "YELLOW": 1, "VSC": 2, "SC": 3, "RED": 4}


def est_vsc(msg: str) -> bool:
    """« VIRTUAL SAFETY CAR DEPLOYED » jusqu'en 2025, « VSC DEPLOYED » en 2026 (message en majuscules)."""
    return "VIRTUAL" in msg or re.search(r"\bVSC\b", msg) is not None


def ouvre_rouge(flag, msg: str) -> bool:
    """Drapeau RED jusqu'en 2025, seulement « RED FLAG - RACE SUSPENDED » en 2026 (message en majuscules)."""
    return flag == "RED" or re.match(r"RED FLAG(?! INFRINGEMENT)", msg) is not None


def ferme_rouge(flag, msg: str) -> bool:
    return flag == "GREEN" or msg == "SESSION STARTED"


def neutralisation_windows(rc: pd.DataFrame, rules: CleaningRules = CleaningRules()) -> pd.DataFrame:
    """Fenêtres [start, end, status] SC, VSC, rouge et jaune ; SC/VSC prolongés de sc_buffer_s (tour de relance)."""
    rc = rc.sort_values("date")
    buffer = pd.to_timedelta(rules.sc_buffer_s, unit="s")
    windows: list[tuple] = []
    open_sc = open_vsc = open_red = sc_in_lap = None
    open_yellow: dict = {}  # clé : numéro de secteur, ou "TRACK"

    for row in rc.itertuples(index=False):
        msg = str(row.message).upper()
        flag = row.flag if isinstance(row.flag, str) else None
        scope = row.scope if isinstance(row.scope, str) else None
        t = row.date

        if row.category == "SafetyCar":
            if est_vsc(msg) and "DEPLOYED" in msg:
                open_vsc = t
            elif est_vsc(msg) and "ENDING" in msg and open_vsc is not None:
                windows.append((open_vsc, t + buffer, "VSC"))
                open_vsc = None
            elif "DEPLOYED" in msg and open_sc is None:
                open_sc = t
            elif "IN THIS LAP" in msg:
                sc_in_lap = t
            continue

        if ouvre_rouge(flag, msg):
            open_red = t
            if open_sc is not None:   # la course s'arrête, la safety car aussi
                windows.append((open_sc, t, "SC"))
                open_sc = sc_in_lap = None
        elif ferme_rouge(flag, msg) and open_red is not None:
            windows.append((open_red, t, "RED"))
            open_red = None

        if flag in ("YELLOW", "DOUBLE YELLOW"):
            key = row.sector if scope == "Sector" and pd.notna(row.sector) else "TRACK"
            open_yellow.setdefault(key, t)
        elif flag == "CLEAR":
            if scope == "Track":
                for start in open_yellow.values():
                    windows.append((start, t, "YELLOW"))
                open_yellow.clear()
                if open_sc is not None and sc_in_lap is not None:
                    windows.append((open_sc, t + buffer, "SC"))
                    open_sc = sc_in_lap = None
            elif pd.notna(row.sector) and row.sector in open_yellow:
                windows.append((open_yellow.pop(row.sector), t, "YELLOW"))

    # Fenêtres jamais refermées dans les messages : durée par défaut.
    fallback = pd.to_timedelta(rules.yellow_fallback_s, unit="s")
    for start in open_yellow.values():
        windows.append((start, start + fallback, "YELLOW"))
    if open_sc is not None:
        end = sc_in_lap + pd.to_timedelta(120, unit="s") if sc_in_lap is not None else open_sc + pd.to_timedelta(600, unit="s")
        windows.append((open_sc, end + buffer, "SC"))
    if open_vsc is not None:
        windows.append((open_vsc, open_vsc + pd.to_timedelta(300, unit="s"), "VSC"))

    return pd.DataFrame(windows, columns=["start", "end", "status"])


def vrai_depart(laps: pd.DataFrame, rc: pd.DataFrame) -> pd.Series:
    """Début de chaque tour, le premier étant remis au vrai départ après un drapeau rouge au tour 1.

    OpenF1 fait alors commencer ce tour à la reprise, une demi-heure trop tard (Suzuka et Monaco 2024) : il ne passait pas
    pour un tour sous drapeau rouge. Un drapeau rouge plus tardif ne change rien, même pour un abandon au tour 1."""
    message = rc["message"].str.upper()
    departs = rc.loc[message == "SESSION STARTED", "date"]
    rouges = rc.loc[[ouvre_rouge(f, m) and n == 1 for f, m, n in zip(rc["flag"], message, rc["lap_number"])], "date"]
    if departs.empty or rouges.empty:
        return laps["date_start"]
    faux = (laps["lap_number"] == 1) & (laps["date_start"] > rouges.min()) & (departs.min() < rouges.min())
    return laps["date_start"].mask(faux, departs.min())


def assign_track_status(laps: pd.DataFrame, windows: pd.DataFrame) -> pd.Series:
    """État de piste le plus grave rencontré pendant chaque tour (chevauchement temporel)."""
    laps = laps.sort_values(["driver_number", "lap_number"])
    next_start = laps.groupby("driver_number")["date_start"].shift(-1)
    lap_end = next_start.fillna(laps["date_start"] + pd.to_timedelta(laps["lap_time_s"], unit="s"))
    lap_end = lap_end.fillna(laps["date_start"] + pd.to_timedelta(120, unit="s"))

    level = pd.Series(0, index=laps.index)
    for w in windows.itertuples(index=False):
        overlap = (laps["date_start"] < w.end) & (lap_end > w.start)
        level = level.where(~overlap, np.maximum(level, STATUS_PRIORITY[w.status]))
    names = {v: k for k, v in STATUS_PRIORITY.items()}
    return level.map(names).reindex(laps.index)


def fusionner_relais_fantomes(stints: pd.DataFrame, pits: pd.DataFrame) -> pd.DataFrame:
    """Réunit deux relais voisins de même gomme si l'âge se suit, ou si l'un ne dure qu'un tour sans passage aux stands."""
    s = stints.sort_values(["driver_number", "stint_number"])
    avant = s.groupby("driver_number")[["compound", "lap_start", "lap_end", "tyre_age_at_start"]].shift(1)
    un_tour = (s["lap_start"] == s["lap_end"]) | (avant["lap_start"] == avant["lap_end"])
    age_suit = s["tyre_age_at_start"] - avant["tyre_age_at_start"] == s["lap_start"] - avant["lap_start"]
    # Selon le circuit, l'arrêt porte le numéro du dernier tour de l'ancien train ou du premier du nouveau.
    passages = set(zip(pits["driver_number"], pits["lap_number"]))
    sans_passage = np.array([passages.isdisjoint({(d, n - 1), (d, n)})
                             for d, n in zip(s["driver_number"], s["lap_start"])], dtype=bool)
    fantome = (s["compound"] == avant["compound"]) & (age_suit | (un_tour & sans_passage))
    s["lap_end"] = s.groupby((~fantome).cumsum())["lap_end"].transform("last")
    s["stint_number"] -= fantome.astype(int).groupby(s["driver_number"]).cumsum()
    return s[~fantome].reindex(stints.index[~fantome.reindex(stints.index)])


def tours_aux_pneus_inconnus(laps: pd.DataFrame, bruts: pd.DataFrame, stints: pd.DataFrame,
                             pits: pd.DataFrame) -> pd.Series:
    """Tours dont OpenF1 ne donne pas les vrais pneus, jusqu'au prochain relais fiable de stints (relais réunis) :
    après un arrêt absent des relais d'origine (bruts), ou dès le début d'un relais qui n'est pas fiable.

    laps porte track_status et sortie_brute (tour de sortie signalé par OpenF1). Un relais est fiable s'il commence
    par un passage aux stands ou un tour de sortie. Sinon il est mal daté : 4 à 8 tours trop tard à Miami 2025, dès le
    tour 2 à Spa 2025, où le plateau roule encore en intermédiaires."""
    etat = laps.set_index(["driver_number", "lap_number"])["track_status"].to_dict()
    sorties = set(map(tuple, laps.loc[laps["sortie_brute"], ["driver_number", "lap_number"]].to_numpy()))
    debuts = set(zip(bruts["driver_number"], bruts["lap_start"]))
    passages = set(zip(pits["driver_number"], pits["lap_number"]))
    sans_duree = pits[pits["stop_duration"].isna()]

    def peloton(n):
        proches = sans_duree[sans_duree["lap_number"].between(n - 1, n + 1)]
        return proches["driver_number"].nunique() >= (laps["lap_number"] == n).sum() / 2

    fiables, douteux = {}, []
    for d, relais in stints.groupby("driver_number")["lap_start"]:
        for s in sorted(relais)[1:]:
            if passages.isdisjoint({(d, s - 1), (d, s)}) and sorties.isdisjoint({(d, s), (d, s + 1)}):
                douteux.append((d, s))
            else:
                fiables.setdefault(d, []).append(s)
    for p in pits.itertuples():
        d, n = p.driver_number, p.lap_number
        if not debuts.isdisjoint({(d, n), (d, n + 1)}):
            continue
        # Une durée absente ne prouve rien, sauf au tour 1, sous drapeau rouge ou quand tout le peloton passe.
        if pd.isna(p.stop_duration) and (n == 1 or etat.get((d, n)) == "RED"
                                         or (etat.get((d, n)) == "SC" and peloton(n))):
            continue
        douteux.append((d, n + 1))

    inconnus = pd.Series(False, index=laps.index)
    for d, debut in douteux:
        fin = min((s for s in fiables.get(d, []) if s > debut), default=np.inf)
        inconnus |= (laps["driver_number"] == d) & (laps["lap_number"] >= debut) & (laps["lap_number"] < fin)
    return inconnus


def attach_tyres(laps: pd.DataFrame, stints: pd.DataFrame) -> pd.DataFrame:
    """Ajoute stint_number, compound et tyre_age (tours déjà effectués par le train)."""
    merged = laps.merge(
        stints[["driver_number", "stint_number", "compound", "lap_start", "lap_end", "tyre_age_at_start"]],
        on="driver_number", how="left",
    )
    in_stint = (merged["lap_number"] >= merged["lap_start"]) & (merged["lap_number"] <= merged["lap_end"])
    merged = merged[in_stint].copy()
    merged["tyre_age"] = merged["tyre_age_at_start"] + merged["lap_number"] - merged["lap_start"]
    # Si deux relais se chevauchent (erreur de données), on garde le plus récent.
    merged = merged.sort_values("stint_number").drop_duplicates(["driver_number", "lap_number"], keep="last")
    out = laps.merge(
        merged[["driver_number", "lap_number", "stint_number", "compound", "tyre_age"]],
        on=["driver_number", "lap_number"], how="left",
    )
    out["stint_number"] = out["stint_number"].astype("Int64")
    out["tyre_age"] = out["tyre_age"].astype("Int64")
    return out


def gap_ahead(laps: pd.DataFrame, intervals: pd.DataFrame, tolerance_s: float = 20) -> pd.Series:
    """Écart à la voiture devant, dernière mesure avant le début du tour ; "+1 LAP" (OpenF1) et le 0 du leader
    deviennent NaN (air libre)."""
    iv = intervals[["date", "driver_number", "interval"]].copy()
    iv["interval"] = pd.to_numeric(iv["interval"], errors="coerce")
    iv["interval"] = iv["interval"].mask(iv["interval"] == 0)  # OpenF1 renvoie 0 pour le leader : personne devant
    iv = iv.dropna(subset=["date"]).sort_values("date")
    left = laps[["driver_number", "date_start"]].reset_index().dropna(subset=["date_start"]).sort_values("date_start")
    merged = pd.merge_asof(
        left, iv, left_on="date_start", right_on="date", by="driver_number",
        direction="backward", tolerance=pd.to_timedelta(tolerance_s, unit="s"),
    )
    return merged.set_index("index")["interval"].reindex(laps.index)


def mark_clean(laps: pd.DataFrame, rules: CleaningRules = CleaningRules()) -> pd.DataFrame:
    """Renseigne `exclusion` (première raison d'écarter le tour) et `is_clean`."""
    laps = laps.copy()
    reason = pd.Series(pd.NA, index=laps.index, dtype="object")

    def flag(mask, label):
        nonlocal reason
        reason = reason.where(reason.notna() | ~mask.fillna(False).astype(bool), label)

    flag(laps["lap_number"] == 1, "lap1")
    flag(laps["lap_time_s"].isna(), "no_time")
    flag(laps["is_pit_in_lap"] == 1, "pit_in")
    flag(laps["is_pit_out_lap"] == 1, "pit_out")
    flag(laps["track_status"] != "GREEN", "neutralised")
    if "pneus_inconnus" in laps:
        flag(laps["pneus_inconnus"], "age_unknown")
    flag(~laps["compound"].isin(DRY_COMPOUNDS), "not_dry")
    flag(laps["gap_ahead_s"] < rules.min_gap_ahead_s, "traffic")

    # Aberrants : comparés à la médiane des tours encore valides du même pilote.
    candidate = reason.isna()
    median = laps["lap_time_s"].where(candidate).groupby(laps["driver_number"]).transform("median")
    flag(candidate & (laps["lap_time_s"] > rules.outlier_ratio * median), "outlier")

    laps["exclusion"] = reason
    laps["is_clean"] = reason.isna().astype(int)
    return laps


def fuel_corrected(lap_time_s, lap_number, total_laps, fuel: FuelModel = FuelModel()):
    """Retire l'effet du carburant restant, débit constant : masse au tour n = start_kg * (1 - (n - 0.5) / total_laps)."""
    fuel_kg = fuel.start_kg * (1 - (np.asarray(lap_number) - 0.5) / total_laps)
    return np.asarray(lap_time_s) - fuel.sec_per_kg * np.clip(fuel_kg, 0, None)

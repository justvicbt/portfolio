"""Contrôle des données d'une base avant la validation : libellés, relais, pneus, neutralisations, cas évaluables, identité.

Aucune prévision n'est calculée. Pour compter les cas, le modèle et le pilote vidé sont construits, puis abandonnés ;
le test d'identité rejoue le vrai plan de pneus à partir des vrais tours, il ne prévoit rien.
"""
import re
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from paddock.socle import openf1
from paddock.socle.cleaning import est_vsc, ferme_rouge, fusionner_relais_fantomes, neutralisation_windows, ouvre_rouge
from paddock.socle.db import get_engine, read_sql
from paddock.socle.ingest import valid_stint

from .calibration import RESULTATS, preparer, transversaux
from .calibration_v2 import lire_v2
from .course import LIBERATION, NEUTRE
from .modele import rythme_attendu
from .moteur import Parametres, Pilote, central, etat_pneu, rejouer
from .moteur_v2 import rejouer_v2, tirer_v2
from .validation import HORIZONS, _parametres, arret_vert, parametres_v2, vider
from .validation_v2 import SAISONS_TEST, lignes_figees

SUJETS = r"SAFETY CAR|VSC|RED FLAG|LAPPED|SUSPEND|RESUM|STANDING START|ROLLING START|SESSION|ABORTED|PIT LANE"
SANS_SUITE = r"INFRINGEMENT|STEWARDS|INVESTIGAT|INCIDENT|PENALTY"


def role(categorie, drapeau, message: str) -> str:
    """Ce que le code fait d'un message de la direction de course."""
    m, drapeau = message.upper(), drapeau if isinstance(drapeau, str) else None
    if categorie == "SafetyCar":
        if est_vsc(m):
            return "ouvre une VSC" if "DEPLOYED" in m else "ferme une VSC" if "ENDING" in m else "ignoré"
        return "ouvre une safety car" if "DEPLOYED" in m else "annonce la fin d'une safety car" if "IN THIS LAP" in m else "ignoré"
    if ouvre_rouge(drapeau, m):
        return "ouvre un drapeau rouge"
    if ferme_rouge(drapeau, m):
        return "ferme un drapeau rouge"
    return "libère les retardataires" if re.search(LIBERATION, m) else "ignoré"


def libelles(engine) -> pd.DataFrame:
    """Messages qui touchent aux neutralisations, chiffres et pilotes effacés, avec leur rôle et leur nombre par saison."""
    m = read_sql(engine, "SELECT s.year, r.category, r.flag, r.message FROM race_control r JOIN sessions s USING (session_key)")
    m["role"] = [role(*x) for x in zip(m["category"], m["flag"], m["message"])]
    brut = m["message"].str.upper()
    m = m[(m["role"] != "ignoré") | (m["category"] == "SafetyCar")
          | (brut.str.contains(SUJETS, regex=True) & ~brut.str.contains(SANS_SUITE, regex=True))]
    m["libelle"] = (m["message"].str.upper().str.replace(r"\([A-Z]{3}\)", "", regex=True).str.replace(r"\d+", "#", regex=True)
                    .str.replace(r"#(?:\s*(?:,|AND)\s*#)+", "#, #...", regex=True).str.replace(r"\s+", " ", regex=True).str.strip())
    return (m.groupby(["role", "category", "flag", "libelle", "year"], dropna=False).size().unstack(fill_value=0)
            .reset_index().rename_axis(columns=None))


def relais_et_passages(engine, sk: int) -> dict:
    """Compare les relais et les passages bruts d'OpenF1, avant tout nettoyage, puis ce que la base en a fait."""
    bruts, pits = pd.DataFrame(openf1.get("stints", session_key=sk)), pd.DataFrame(
        openf1.get("pit", session_key=sk), columns=["driver_number", "lap_number", "lane_duration", "stop_duration"])
    incoherents = [s for s in bruts.to_dict("records") if not valid_stint(s)]
    laps = read_sql(engine, "SELECT driver_number, lap_number, track_status, compound, is_clean, exclusion FROM laps "
                            "WHERE session_key = :k", k=sk)
    n_max, connus = laps["lap_number"].max(), set(laps["driver_number"])
    b = pd.DataFrame([s for s in bruts.to_dict("records") if valid_stint(s) and s["lap_start"]
                      and s["driver_number"] in connus and s["lap_start"] <= n_max])
    b = b.assign(compound=b["compound"].fillna("UNKNOWN").str.upper(), tyre_age_at_start=b["tyre_age_at_start"].fillna(0))
    b["lap_end"] = b["lap_end"].fillna(n_max).clip(upper=n_max)
    b = b.drop_duplicates(["driver_number", "stint_number"])
    pits = pits[pits["driver_number"].isin(connus)].drop_duplicates(["driver_number", "lap_number"])
    etat = laps.set_index(["driver_number", "lap_number"])["track_status"].to_dict()
    debuts = set(zip(b["driver_number"], b["lap_start"]))
    sans = pits[[debuts.isdisjoint({(d, n), (d, n + 1)}) for d, n in zip(pits["driver_number"], pits["lap_number"])]]
    lignes = []
    for p in sans.itertuples():
        d, n = p.driver_number, p.lap_number
        suivants = [s for q, s in debuts if q == d and s > n + 1]
        apres = laps[(laps["driver_number"] == d) & laps["lap_number"].between(n + 1, min(suivants, default=np.inf) - 1)]
        ensemble = pits[pits["lap_number"].between(n - 1, n + 1)]["driver_number"].nunique()
        lignes.append({"driver_number": d, "tour": n, "etat": etat.get((d, n)), "voie_s": p.lane_duration,
                       "immobilisation_s": p.stop_duration, "pilotes_aux_stands": ensemble,
                       "tours_inconnus_apres": int(apres["compound"].isna().sum()),
                       "tours_propres_apres": int(apres["is_clean"].sum())})
    return {"passages": len(pits), "relais_incoherents": len(incoherents),
            "relais_reunis": len(b) - len(fusionner_relais_fantomes(b, pits)),
            "sans_duree": int(pits["stop_duration"].isna().sum()), "detail": pd.DataFrame(lignes)}


def evaluables(p, trans, v2) -> list[dict]:
    """Un cas par arrêt sous drapeau vert : évaluable ou non, et encore en course à chaque horizon. Rien n'est prévu."""
    c, lignes = p.course, []
    for j, d in enumerate(c.pilotes):
        for n in sorted(c.arrets(d)) if c.plans[d] else ():
            if not arret_vert(c, d, n):
                continue
            r = {"annee": c.annee, "circuit": c.circuit, "niveau": p.niveau, "pilote": d, "tour_entree": n, "motif": "",
                 "gomme_retiree": etat_pneu(c.plans[d], n)[0], "gomme_montee": etat_pneu(c.plans[d], n + 1)[0]}
            lignes.append(r)
            try:
                vide = vider(c, {d: n - 1})
                par = _parametres(p, trans, vide, (d,))
                par2 = parametres_v2(par, v2, vide, (d,), "reprise" in (p.raison or ""))
                for x in (par, par2):
                    x.modele.tirer(np.zeros((1, len(x.modele.estimes))))
                    Pilote(vide, d, x.modele, trans.air, coupe=n - 1, fin=min(n + max(HORIZONS), c.n_tours))
            except ValueError as exc:
                r["motif"] = str(exc)
                continue
            for h in HORIZONS:
                r[f"cas_{h}"] = n + h <= c.n_tours and bool(np.isfinite(c.T[n + h, j]))
                etats = set(c.etat[n + 1:min(n + h, c.n_tours) + 1, j])
                r[f"neutralisation_{h}"] = bool(etats & {*NEUTRE, "VSC"})
                r[f"vsc_seule_{h}"] = "VSC" in etats and not etats & set(NEUTRE)
                r[f"passage_long_{h}"] = any(q == d and n <= m <= n + h for q, m in c.passages_longs)
    return lignes


def identite(p, trans, v2) -> list[dict]:
    """Écart maximal (s) entre la vraie course et le vrai plan entièrement recalculé, pour chaque pilote modifiable."""
    c, lignes = p.course, []
    par = Parametres(p.modele, p.pertes, p.part_entree, trans)
    par2 = parametres_v2(par, v2, c, (), "reprise" in (p.raison or ""))
    attendu = rythme_attendu(c, p.modele)
    for d in c.pilotes:
        if d in c.raisons or any(x[1] not in p.modele.gommes for x in c.plans[d]):
            continue
        un, deux = Pilote(c, d, p.modele, trans.air, attendu=attendu), Pilote(c, d, par2.modele, trans.air, attendu=attendu)
        n, vrai = len(un.rivaux), un.T[1:un.fin + 1]
        T1 = rejouer(un, par, un.plan, central(par, n, c.n_tours), forcer=True)[:, 1:]
        T2 = rejouer_v2(deux, par2, deux.plan, tirer_v2(par2, n, c.n_tours, 20, np.random.default_rng(0)), forcer=True)[:, 1:]
        lignes.append({"annee": c.annee, "circuit": c.circuit, "pilote": d, "ecart_v1_s": float(np.abs(T1 - vrai).max()),
                       "ecart_v2_s": float(np.abs(T2 - vrai).max())})
    return lignes


def _course(args) -> dict:
    ligne, reglage = args
    engine, sk = get_engine(), int(ligne["session_key"])
    p = preparer(engine, sk, ligne["air"])
    c, cle = p.course, {"annee": p.course.annee, "circuit": p.course.circuit}
    laps = read_sql(engine, "SELECT driver_number, lap_number, track_status, compound, is_clean FROM laps WHERE session_key = :k", k=sk)
    rc = read_sql(engine, "SELECT * FROM race_control WHERE session_key = :k ORDER BY msg_id", k=sk)
    rc["date"] = pd.to_datetime(rc["date"], utc=True, format="ISO8601")
    fenetres = neutralisation_windows(rc)["status"].value_counts() if len(rc) else {}
    roles = pd.Series([role(*x) for x in zip(rc["category"], rc["flag"], rc["message"])]).value_counts()
    etl = read_sql(engine, "SELECT check_name, value FROM etl_checks WHERE session_key = :k", k=sk).set_index("check_name")["value"]
    r = relais_et_passages(engine, sk)
    sans = r.pop("detail")
    excuses = sans[sans["immobilisation_s"].isna() & (sans["tours_inconnus_apres"] == 0)] if len(sans) else sans
    niveau = p.niveau if p.niveau != "indisponible" else "solide"
    trans = transversaux(pd.Series(ligne | {"tau": ligne.get("tau", ligne.get(f"tau_{niveau}"))}))
    v2, jouable = lire_v2(pd.Series(reglage), niveau), p.niveau != "indisponible"
    cas = evaluables(p, trans, v2) if jouable else []
    pentes = [] if p.modele is None else [
        {**cle, "niveau": p.niveau, "gomme": g, "pente": p.modele.pentes[i],
         "erreur_type": float(np.sqrt(p.modele.covariance[len(p.modele.gommes) + i, len(p.modele.gommes) + i])),
         "tours": int((c.propres["compound"] == g).sum()), "relais": c.propres.loc[c.propres["compound"] == g, "stint_id"].nunique()}
        for i, g in enumerate(p.modele.gommes)]
    course = {**cle, "niveau": p.niveau, "raison": p.raison, "pilotes": len(c.pilotes), "modifiables": len(c.pilotes) - len(c.raisons),
              "tours": len(laps), "tours_propres": int(laps["is_clean"].sum()), "tours_pneus_inconnus": int(laps["compound"].isna().sum()),
              **r, "passages_sans_relais": len(sans), "dont_sans_consequence": len(excuses),
              "propres_apres_passage_sans_relais": int(sans["tours_propres_apres"].sum()) if len(sans) else 0,
              **{nom: int(fenetres.get(cle_, 0)) for nom, cle_ in (("safety_cars", "SC"), ("vsc", "VSC"), ("drapeaux_rouges", "RED"))},
              **{f"messages_{nom}": int(roles.get(cle_, 0)) for nom, cle_ in (
                  ("safety_car", "ouvre une safety car"), ("vsc", "ouvre une VSC"), ("rouge", "ouvre un drapeau rouge"),
                  ("liberation", "libère les retardataires"))},
              "tours_rouges": int((laps["track_status"] == "RED").sum()), "tours_manquants": etl.get("laps_missing"),
              "ordre_final_juste": etl.get("final_order_vs_results"), "arrets_mesures": len(p.pertes),
              "perte_mediane_s": float(np.median(p.pertes)) if len(p.pertes) else np.nan,
              "cas_3": sum(x.get("cas_3", False) for x in cas), "cas_10": sum(x.get("cas_10", False) for x in cas)}
    noms = dict(read_sql(engine, "SELECT driver_number, acronym FROM drivers WHERE session_key = :k", k=sk).itertuples(index=False, name=None))
    if len(sans):
        sans = sans.assign(pilote=sans["driver_number"].map(noms), **cle)
    return {"courses": [course], "pentes": pentes, "cas": cas, "passages": sans.to_dict("records"),
            "identite": identite(p, trans, v2) if jouable else []}


def controler() -> dict[str, pd.DataFrame]:
    """Tous les tableaux du contrôle pour la base courante (DATABASE_URL)."""
    engine = get_engine()
    s = read_sql(engine, "SELECT session_key, circuit, year FROM sessions ORDER BY date_start")
    v2 = pd.read_csv(RESULTATS / "parametres_v2.csv")
    if set(s["year"]) <= set(SAISONS_TEST):
        travaux = lignes_figees(s, pd.read_csv(RESULTATS / "parametres_2023_2024.csv"), v2.set_index("circuit").loc["toutes"].to_dict())
    else:
        reglages = v2.set_index("session_key").to_dict("index")
        travaux = [(r, reglages[r["session_key"]]) for r in pd.read_csv(RESULTATS / "parametres.csv").to_dict("records")]
    with ProcessPoolExecutor() as pool:
        lus = list(pool.map(_course, travaux))
    return {"libelles": libelles(engine), **{nom: pd.DataFrame([x for l in lus for x in l[nom]]) for nom in (
        "courses", "pentes", "cas", "passages", "identite")}}

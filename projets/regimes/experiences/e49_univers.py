"""E49, univers : huit indices jamais utilisés, choisis par une règle commitée AVANT tout téléchargement
(docs/e49_univers.md). Seule la structure des séries est contrôlée : aucun rendement moyen, aucune baisse, aucune performance.

Le premier téléchargement s'arrête à fin 2007. L'après-2007 est refusé tant que la ligne de statut du protocole E49 ne porte pas
la validation de Victor ; il fait alors l'objet d'un second téléchargement, contrôlé contre le premier.

    python -m experiences.e49_univers
"""
import hashlib
import re

import pandas as pd
import requests

from experiences import marches
from experiences.e00_anticipation import FIN_TRAIN
from veille.config import RACINE
from veille.http import obtenir

PRINCIPALE = {"AEX": "^AEX", "IBEX": "^IBEX", "OMXS30": "^OMX", "ASX200": "^AXJO", "KOSPI": "^KS11", "TAIEX": "^TWII", "BOVESPA": "^BVSP", "IPC": "^MXX"}
REMPLACANTS = {"STI": "^STI", "SENSEX": "^BSESN", "JKSE": "^JKSE", "KLCI": "^KLSE"}
SYMBOLES = PRINCIPALE | REMPLACANTS
DEBUTS = {"BOVESPA": pd.Timestamp("1994-07-01")}                         # fin de l'hyperinflation (plan Real)
DEBUT, FIN, LIMITE = pd.Timestamp("1990-01-01"), pd.Timestamp(FIN_TRAIN), pd.Timestamp("1997-12-31")
TROU, IDENTIQUES, UNITE, SAUT, ANNULE = 15, 5, 0.50, 0.20, 0.80          # défauts localisés
SEANCES, NULLES, DOUBLONS = 230, 0.02, 5                                 # contrôles d'ensemble
TAILLE, MINIMUM = 8, 6
DOSSIER = RACINE / "data" / "e49"
PROTOCOLE = RACINE / "docs" / "protocoles" / "E49_replication_indices.md"
RAPPORT = RACINE / "resultats" / "donnees" / "e49_univers.md"


# ---------- Verrou et téléchargement ----------

def statut_valide() -> bool:
    """Ligne entière exigée : une phrase du protocole qui cite le statut ne déverrouille rien."""
    return PROTOCOLE.exists() and bool(re.search(r"^- \*\*Statut : validé par Victor le \d\d/\d\d/\d{4}\.\*\*$", PROTOCOLE.read_text(), re.M))


def verifier_fin(fin) -> pd.Timestamp:
    if pd.Timestamp(fin) > FIN and not statut_valide():
        raise ValueError("Refus : l'après-2007 demande le protocole E49 validé par Victor.")
    return pd.Timestamp(fin)


def telecharger(code: str, fin=FIN) -> pd.Series:
    """Clôtures brutes jusqu'à `fin` comprise, une ligne par date rendue. Série vide si Yahoo n'a rien avant cette date."""
    fin = verifier_fin(fin)
    s, bas, haut = SYMBOLES[code].replace("^", "%5E"), int(DEBUT.timestamp()), int((fin + pd.Timedelta(days=1)).timestamp())
    try:
        rep = obtenir(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1={bas}&period2={haut}&interval=1d", pause=2.0, en_tetes=marches.EN_TETES)
    except requests.HTTPError as e:
        if e.response.status_code in (400, 404, 422):                    # symbole ou période sans donnée ; toute autre erreur arrête tout
            return pd.Series(dtype=float)
        raise
    if not (rep["chart"]["result"] or [{}])[0].get("timestamp"):
        return pd.Series(dtype=float)
    return marches.lire_yahoo(rep)["close"].loc[:fin]


# ---------- Contrôles (structure seulement) ----------

def dernier_defaut(p: pd.Series) -> tuple[pd.Timestamp | None, dict]:
    """(première date saine après le dernier défaut localisé, ou None ; nombre de défauts par genre). `p` sans valeur manquante."""
    r = p.pct_change()
    suites = p.groupby((p != p.shift()).cumsum()).transform("size")
    ecart = p.index.to_series().diff().dt.days
    annule = (r.abs() > SAUT) & ((p.shift(-1) - p).abs() >= ANNULE * (p - p.shift()).abs()) & ((p.shift(-1) - p) * (p - p.shift()) < 0)
    # date du défaut → la série saine commence ce jour-là (trou, unité) ou le lendemain (prix faux)
    le_jour = {"trous": ecart > TROU, "changements d'unité": (r.abs() > UNITE) & ~annule & ~annule.shift(fill_value=False)}
    lendemain = {"prix non positifs": p <= 0, "clôtures identiques": suites >= IDENTIQUES, "sauts annulés": annule}
    debuts = [f[f].index[-1] for f in le_jour.values() if f.any()]
    for f in lendemain.values():
        if f.any():
            i = p.index.get_loc(f[f].index[-1]) + 1
            debuts.append(p.index[i] if i < len(p) else pd.Timestamp.max)
    return max(debuts, default=None), {k: int(f.sum()) for k, f in (le_jour | lendemain).items()}


def controler(code: str, brut: pd.Series) -> dict:
    """Structure de la série avant 2008 et raison d'exclusion (vide si l'indice est gardé)."""
    d = {"code": code, "symbole": SYMBOLES[code], "raison": ""}
    brut = brut.loc[DEBUTS.get(code, DEBUT):FIN]
    doublons = int(brut.index.duplicated().sum())
    p = brut[~brut.index.duplicated()].dropna()
    if p.empty:
        return d | {"raison": "aucune donnée avant 2008 dans cette source"}
    sain, defauts = dernier_defaut(p)
    q = p.loc[max(sain, p.index[0]):] if sain is not None else p
    d |= {"premiere_date": p.index[0].date(), "debut_retenu": q.index[0].date() if len(q) else "", "derniere_date": p.index[-1].date(), "seances": len(q), "doublons": doublons, **defauts}
    if q.empty or q.index[0] > LIMITE:
        return d | {"raison": "moins de 10 ans de données avant 2008" + (" après le dernier défaut" if p.index[0] <= LIMITE else "")}
    an = q.groupby(q.index.year).size().reindex(range(1998, 2008), fill_value=0)
    nulles = float((q.pct_change() == 0).mean())
    d |= {"seances_min_par_an": int(an.min()), "part_variations_nulles": round(nulles, 4), "samedis": int((q.index.dayofweek == 5).sum())}
    echecs = [t for t, e in ((f"moins de {SEANCES} séances en {an.idxmin()} ({an.min()})", an.min() < SEANCES), (f"{nulles:.1%} de variations nulles", nulles > NULLES),
                             (f"{doublons} dates en double", doublons > DOUBLONS)) if e]
    return d | {"raison": " ; ".join(echecs)}


def choisir(lire=telecharger) -> tuple[list[dict], dict[str, pd.Series]]:
    """Liste principale en entier, puis remplaçants dans l'ordre tant qu'il manque un indice. Les autres ne sont pas téléchargés."""
    fiches, series = [], {}
    for code in SYMBOLES:
        if code in REMPLACANTS and len(series) >= TAILLE:
            fiches.append({"code": code, "symbole": SYMBOLES[code], "raison": "remplaçant non consulté"})
            continue
        brut = lire(code)
        f = controler(code, brut)
        fiches.append(f)
        print(f"  {len(fiches)}/{len(SYMBOLES)} {code} : {f['raison'] or 'gardé'}", flush=True)
        if not f["raison"]:
            series[code] = brut[~brut.index.duplicated()].dropna().loc[str(f["debut_retenu"]):FIN]
    return fiches, series


def main() -> None:
    fiches, series = choisir()
    DOSSIER.mkdir(parents=True, exist_ok=True)
    empreintes = {}
    for code, p in series.items():
        chemin = DOSSIER / f"{code}_avant_2008.csv"
        p.to_csv(chemin, index_label="date")
        empreintes[code] = hashlib.sha256(chemin.read_bytes()).hexdigest()[:16]
    t = pd.DataFrame(fiches)
    t.insert(2, "statut", t.apply(lambda f: "retenu" if f.code in series else "non consulté" if "non consulté" in f.raison else "exclu", axis=1))
    t["sha256_16"] = t.code.map(empreintes)
    t.to_csv(RAPPORT.with_suffix(".csv"), index=False)
    entiers = t.astype(object).map(lambda v: "" if pd.isna(v) else int(v) if isinstance(v, float) and v.is_integer() else v)
    lignes = ["| " + " | ".join(map(str, l)) + " |" for l in [entiers.columns, ["---"] * len(entiers.columns), *entiers.to_numpy()]]
    RAPPORT.write_text(f"""# E49 : univers retenu et indices exclus

Produit par `python -m experiences.e49_univers` le {pd.Timestamp.today():%d/%m/%Y}, avec la [règle](../../docs/e49_univers.md) commitée avant le téléchargement. Yahoo Finance, API « chart »,
**coupée au 31/12/2007**. Les séries restent dans `data/e49/` (non versionné). Aucun rendement moyen, aucune baisse, aucune performance n'a été calculé.

**{len(series)} indices retenus** : {", ".join(series)}.

{chr(10).join(lignes)}
""", encoding="utf-8")
    print(t.to_string(index=False))
    if len(series) < MINIMUM:
        raise SystemExit(f"{len(series)} indices seulement, moins de {MINIMUM} : arrêt, décision de Victor requise.")


if __name__ == "__main__":
    main()

"""Données multi-marchés (session 5 du plan, hypothèse H12) : téléchargement et contrôle qualité.

    python -m experiences.marches

Source : API « chart » de Yahoo Finance (non officielle). Stooq, testé le 18/12/2026, bloque les
téléchargements automatiques. Les réponses sont gardées dans data/cache/ (non versionné), avec une
date de fin FIXE pour que l'URL, donc le cache, reste reproductible.

Aucun backtest ici. Le CAC 40 est RÉSERVÉ au test final unique du plan (décision de Victor du
18/12/2026) : on contrôle la structure de ses données, sans jamais afficher de rendement.
"""
import hashlib
import time

import numpy as np
import pandas as pd

from veille.config import RACINE
from veille.http import obtenir

MARCHES = {                       # code → (symbole Yahoo, libellé, remarque)
    "SPX": ("^GSPC", "S&P 500", "indice de prix"),
    "DAX": ("^GDAXI", "DAX", "indice de RENDEMENT TOTAL (dividendes réinvestis), à la différence des autres"),
    "N225": ("^N225", "Nikkei 225", "indice de prix"),
    "FTSE": ("^FTSE", "FTSE 100", "indice de prix"),
    "CAC": ("^FCHI", "CAC 40", "indice de prix — RÉSERVÉ au test final"),
    "NDX": ("^NDX", "Nasdaq-100", "contrôle : comparé au NDX.csv d'E00"),
    "HSI": ("^HSI", "Hang Seng", "indice de prix (ajouté pour E10, jamais regardé avant)"),
    "TSX": ("^GSPTSE", "S&P/TSX composite", "indice de prix (ajouté pour E10, jamais regardé avant)"),
    "SMI": ("^SSMI", "SMI", "indice de prix (ajouté pour E10, jamais regardé avant)"),
}
RESERVES = {"CAC"}
DEBUT, FIN = 473385600, 1797465600          # 1985-01-01 et 2026-12-17 (UTC), fixes
EN_TETES = {"User-Agent": "Mozilla/5.0"}    # Yahoo refuse les agents non navigateurs ; agent générique
DOSSIER = RACINE / "data" / "marches"
RAPPORT = RACINE / "resultats" / "donnees" / "qualite_marches.md"
SEUIL_ABERRANT, TROU_JOURS = 0.20, 5


def url(symbole: str) -> str:
    s = symbole.replace("^", "%5E")
    return f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1={DEBUT}&period2={FIN}&interval=1d"


def lire_yahoo(reponse: dict) -> pd.DataFrame:
    """Réponse « chart » → clôtures journalières indexées par date locale de la place, nulls retirés."""
    r = reponse["chart"]["result"][0]
    fuseau = r["meta"]["exchangeTimezoneName"]
    dates = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(fuseau).tz_localize(None).normalize()
    close = pd.Series(r["indicators"]["quote"][0]["close"], index=dates, dtype="float64", name="close")
    return close.to_frame()


def controle(df: pd.DataFrame, reserve: bool) -> dict:
    """Checklist de docs/donnees.md. Pour un marché réservé, aucune valeur de rendement n'est rendue."""
    idx = df.index
    nuls = int(df["close"].isna().sum())
    propre = df[~idx.duplicated(keep="first")].dropna()
    ret = propre["close"].pct_change().dropna()
    ecarts = pd.Series(propre.index[1:] - propre.index[:-1], index=propre.index[1:]).dt.days
    trous = ecarts[ecarts > TROU_JOURS]
    aberrants = ret[ret.abs() > SEUIL_ABERRANT]
    sortie = {
        "premiere_date": propre.index[0].date(), "derniere_date": propre.index[-1].date(),
        "observations": len(propre), "doublons": int(idx.duplicated().sum()), "nuls_retires": nuls,
        "prix_non_positifs": int((propre["close"] <= 0).sum()),
        "jours_de_week_end": int((propre.index.dayofweek >= 5).sum()),
        "rendements_nuls": int((ret == 0).sum()),
        "trous_plus_de_5_jours": len(trous),
        "plus_long_trou": f"{int(ecarts.max())} j (fin {ecarts.idxmax().date()})" if len(ecarts) else "—",
        "aberrants_plus_de_20pct": len(aberrants),
    }
    if not reserve:
        sortie["aberrants_detail"] = ", ".join(f"{d.date()} {v:+.1%}" for d, v in aberrants.items()) or "aucun"
    return sortie


def comparer_ndx(ndx_yahoo: pd.DataFrame) -> dict:
    """Le NDX.csv d'E00 vient de Yahoo via jump-models : les deux sources doivent concorder."""
    from experiences.e00_anticipation import charger
    ref = charger()
    ret_y = ndx_yahoo["close"].pct_change()
    communs = ref.index.intersection(ret_y.dropna().index)
    d = (ret_y.loc[communs] - ref.loc[communs]).abs()
    return {"dates_communes": len(communs), "correlation": float(np.corrcoef(ret_y.loc[communs], ref.loc[communs])[0, 1]),
            "ecart_max_rendement": float(d.max()), "dates_ecart_plus_1e-6": int((d > 1e-6).sum())}


def main() -> None:
    DOSSIER.mkdir(parents=True, exist_ok=True)
    RAPPORT.parent.mkdir(parents=True, exist_ok=True)
    lignes, sources, debut = {}, [], time.time()
    donnees = {}
    for k, (code, (symbole, libelle, remarque)) in enumerate(MARCHES.items(), 1):
        df = lire_yahoo(obtenir(url(symbole), pause=2.0, en_tetes=EN_TETES))
        chemin = DOSSIER / f"{code}.csv"
        df.to_csv(chemin, index_label="date")
        sources.append(f"| {code} | {libelle} | `{symbole}` | {url(symbole)} | "
                       f"{hashlib.sha256(chemin.read_bytes()).hexdigest()[:16]} | {remarque} |")
        donnees[code] = df
        lignes[code] = controle(df, code in RESERVES)
        eta = (time.time() - debut) / k * (len(MARCHES) - k)
        print(f"  {k}/{len(MARCHES)} {libelle} : {lignes[code]['observations']} jours, reste ~{eta:.0f} s", flush=True)

    ndx = comparer_ndx(donnees["NDX"])
    (RACINE / "data" / "SOURCES.md").write_text(
        f"# Sources des données (téléchargées le {pd.Timestamp.today().date()})\n\n"
        "| Code | Marché | Symbole | URL | SHA-256 (16) | Remarque |\n|---|---|---|---|---|---|\n"
        + "\n".join(sources) + "\n", encoding="utf-8")

    tableau = pd.DataFrame(lignes).T
    print(tableau.drop(columns="aberrants_detail", errors="ignore").to_string())
    print("Contrôle NDX :", ndx)
    ecrire_rapport(tableau, ndx)


def ecrire_rapport(tableau: pd.DataFrame, ndx: dict) -> None:
    colonnes = [c for c in tableau.columns if c != "aberrants_detail"]
    lignes = ["| Marché | " + " | ".join(colonnes) + " |", "|---" * (len(colonnes) + 1) + "|"]
    for code, l in tableau.iterrows():
        lignes.append(f"| {code} | " + " | ".join(str(l[c]) for c in colonnes) + " |")
    details = "\n".join(f"- **{code}** : {l['aberrants_detail']}" for code, l in tableau.iterrows()
                        if code not in RESERVES)
    RAPPORT.write_text(f"""# Contrôle qualité des données multi-marchés

Produit par `python -m experiences.marches` (Yahoo Finance, API « chart », de 1985 à 2026-12-17). Les fichiers
eux-mêmes restent dans `data/marches/` (non versionné) ; leur provenance et leur empreinte sont dans `data/SOURCES.md`.
**Aucune statistique de performance** n'est calculée ici. Le **CAC 40 est réservé au test final** : seule sa
structure est contrôlée, aucun de ses rendements n'est affiché.

## Structure

{chr(10).join(lignes)}

## Rendements journaliers de plus de 20 % en valeur absolue (à vérifier un par un)

{details}

## Contrôle de la source : Nasdaq-100 Yahoo contre le NDX.csv d'E00

{ndx['dates_communes']} dates communes, corrélation des rendements {ndx['correlation']:.6f}, écart maximal
{ndx['ecart_max_rendement']:.2e}, {ndx['dates_ecart_plus_1e-6']} dates avec un écart de plus de 1e-6.
""", encoding="utf-8")


if __name__ == "__main__":
    main()

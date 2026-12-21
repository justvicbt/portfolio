"""E39 — Scénarios transplantés pour la stratégie du forward E11 (NP-23, fiche de risque P30). Outil : 0 essai,
aucune performance revendiquée. Protocole : docs/protocoles/E39_scenarios.md (lancement REFUSÉ tant que la ligne de
statut porte « en attente de la validation »). E11 n'est PAS modifié : ses fonctions sont seulement importées.

Chaque scénario = les rendements quotidiens d'un épisode passé (plage de dates fixée dans le protocole), remis à
l'échelle de la volatilité actuelle du S&P 500 (facteur = volatilité EWM actuelle du S&P 500 / volatilité du marché
du scénario sur les 250 séances avant la plage), puis rejoués à la suite des dernières clôtures connues par la
stratégie d'E11, déjà investie depuis son démarrage (18/12/2026).

    python -m experiences.e39_scenarios          # échelle = volatilité actuelle (E39)
    python -m experiences.e39_scenarios cible    # échelle = σ* (avenant E39b)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from experiences.e00_anticipation import SORTIE
from experiences.e04_reference import volatilite_ewm
from experiences.e09_replication import charger_marche
from experiences.e11_forward import BRUTS, CIBLE, SEUIL_ARRET, lire_brut, poids_forward, portefeuille, rendements_close
from veille.config import RACINE

PROTOCOLE = RACINE / "docs" / "protocoles" / "E39_scenarios.md"
AVENANT = RACINE / "docs" / "protocoles" / "E39b_scenarios_cible.md"   # sensibilité : échelle = σ* au lieu de la vol actuelle
DEMARRAGE_E11 = pd.Timestamp("2026-12-18")
SCENARIOS = {  # nom : (marché, début, fin)
    "Nikkei 1990–1992 (baisse lente)": ("N225", "1990-01-01", "1992-12-31"),
    "Nikkei 2000–2003 (baisse lente)": ("N225", "2000-01-01", "2003-12-31"),
    "S&P 500 2008–2009 (krach et reprise)": ("SPX", "2008-01-01", "2009-12-31"),
    "FTSE 2008–2012 (krach puis lenteur)": ("FTSE", "2008-01-01", "2012-12-31"),
    "S&P 500 2020 (krach rapide)": ("SPX", "2020-01-01", "2020-12-31"),
    "Hang Seng 2018–2024 (baisse lente)": ("HSI", "2018-01-01", "2024-12-31"),
}
AVANT = 250


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def historique() -> pd.Series:
    """Clôtures du S&P 500 du dernier téléchargement d'E11."""
    dernier = sorted(p.name for p in Path(BRUTS).glob("20*.json"))[-1]
    return lire_brut(dernier)


def transplanter(close: pd.Series, r_scen: pd.Series, facteur: float) -> pd.Series:
    """Clôtures historiques suivies du chemin du scénario remis à l'échelle (dates ouvrées fictives)."""
    r = np.maximum(r_scen.to_numpy() * facteur, -0.95)
    dates = pd.bdate_range(close.index[-1] + pd.offsets.BDay(1), periods=len(r))
    return pd.concat([close, pd.Series(close.iloc[-1] * np.cumprod(1 + r), index=dates)])


def mesures(pf: pd.DataFrame, debut_scen: pd.Timestamp, bh: pd.Series) -> dict:
    s = pf.loc[debut_scen:]
    dd = s["valeur"] / s["valeur"].cummax().clip(lower=s["valeur"].iloc[0]) - 1
    sous_eau = (dd < 0).astype(int)
    plus_long = int(sous_eau.groupby((sous_eau == 0).cumsum()).sum().max())
    arret = pf["drawdown"].loc[debut_scen:]
    declenche = arret[arret < SEUIL_ARRET]
    bh_dd = bh / bh.cummax() - 1
    return {"seances": len(s), "perte_max_strategie": float(dd.min()), "perte_max_buy_and_hold": float(bh_dd.min()),
            "pire_semaine": float((1 + s["net"]).rolling(5).apply(np.prod, raw=True).min() - 1),
            "plus_longue_duree_sous_eau": plus_long, "position_moyenne": float(s["position"].mean()),
            "seance_arret": int(s.index.get_loc(declenche.index[0])) + 1 if len(declenche) else None}


def main() -> None:
    cible = len(sys.argv) > 1 and sys.argv[1] == "cible"
    proto = AVENANT if cible else PROTOCOLE
    if not protocole_valide(proto.read_text()):
        sys.exit(f"Protocole {proto.stem} non validé : lancement refusé (voir docs/protocoles/{proto.name}).")
    close = historique()
    sigma_now = CIBLE if cible else float(volatilite_ewm(rendements_close(close)).iloc[-1])
    lignes = []
    for k, (nom, (m, d, f)) in enumerate(SCENARIOS.items(), 1):
        ret = charger_marche(m)["ret"].dropna()
        r_scen = ret.loc[d:f]
        sigma_avant = float(ret.loc[:d].iloc[-AVANT - 1:-1].std() * np.sqrt(252))
        facteur = sigma_now / sigma_avant
        ext = transplanter(close, r_scen, facteur)
        pf = portefeuille(poids_forward(ext), ext, DEMARRAGE_E11)
        debut_scen = ext.index[len(close)]
        bh = ext.loc[close.index[-1]:]
        lignes.append({"scenario": nom, "marche": m, "facteur_echelle": facteur, **mesures(pf, debut_scen, bh)})
        print(f"  {k}/{len(SCENARIOS)} {nom} : facteur {facteur:.2f}", flush=True)
    t = pd.DataFrame(lignes)
    t.to_csv(SORTIE / ("e39b_scenarios_cible.csv" if cible else "e39_scenarios.csv"), index=False)
    print(f"volatilité d'échelle : {sigma_now:.3f} ({'σ* d’E11' if cible else 'EWM actuelle du S&P 500'} ; dernière clôture {close.index[-1].date()})")
    print(t.round(3).to_string(index=False))


if __name__ == "__main__":
    main()

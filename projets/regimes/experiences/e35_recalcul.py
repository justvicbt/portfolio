"""E35 — Recalcul des intervalles publiés avec un bootstrap corrigé (revue n°4 : FAI-24, FAI-25, FAI-32 ; NP-32).

Protocole : docs/protocoles/E35_recalcul.md. Le lancement est REFUSÉ tant que la ligne de statut du protocole
porte « en attente de la validation ». 0 nouvelle configuration : mêmes séries, mêmes comparaisons, mêmes tailles
de blocs et nombres de tirages ; seuls changent le schéma de blocs (circulaire) et les résumés rapportés.

Pour chaque IC décisionnel publié (10 pb) d'E04, E09, E10, E12 et E14 :
  1. garde-fou : l'ancien schéma redonne l'IC publié (à 1e-9 près ; 1e-12 au préenregistrement) ;
  2. IC percentile avec blocs circulaires, centre bootstrap (moyenne, médiane), IC basique (2θ̂ − quantiles) ;
  3. statut avant / après (« > 0 », « < 0 », « contient 0 ») ; tout changement est signalé, jamais corrigé en silence.
Pour E14 : corrélation des répliques bootstrap par marché et n_eff de la statistique testée.

    python -m experiences.e35_recalcul
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from experiences.e00_anticipation import COUT, DEBUT_TEST, FIN_TEST, SORTIE, ic_ecart_sharpe
from experiences.e03_placebo import rendements
from experiences.e04_reference import (BLOC_DD, BLOCS_SHARPE, N_BOOT, GRAINE as GRAINE_E04, appliquer, charger_prix,
                                       drawdown_max, ic_ecart_drawdown)
from experiences.e09_replication import FIN_E09, MARCHES as MARCHES_E09, charger_marche, poids
from experiences.e10_jm_vol import positions as positions_e10
from experiences import e12_placebo_vol as e12
from experiences import e14_conjoint as e14
from outils.puissance import indices_bootstrap
from outils.risque import cdar

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E35_recalcul.md"
BH = "0 · Buy & hold"
TOLERANCE = 1e-9   # 1e-12 au préenregistrement ; relevée par Victor le 21/12/2026 (bruit du HMM progressif, voir Écarts)


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


# ---------- Statistiques ----------

def sharpe(x: np.ndarray) -> np.ndarray:
    return x.mean(axis=-1) / x.std(axis=-1) * np.sqrt(252)


def ic_circulaire(r1: np.ndarray, r2: np.ndarray, metrique, bloc: int, n: int, graine: int) -> dict:
    """IC percentile (blocs circulaires), centre bootstrap et IC basique de metrique(r1) − metrique(r2)."""
    idx = indices_bootstrap(len(r1), bloc, n, np.random.default_rng(graine))
    e = metrique(r1[idx]) - metrique(r2[idx])
    point = float(metrique(r1[None, :])[0] - metrique(r2[None, :])[0])
    lo, hi = float(np.quantile(e, 0.025)), float(np.quantile(e, 0.975))
    return {"point": point, "bas": lo, "haut": hi, "moyenne_boot": float(e.mean()), "mediane_boot": float(np.median(e)),
            "basique_bas": 2 * point - hi, "basique_haut": 2 * point - lo}


def statut(bas: float, haut: float) -> str:
    return "> 0" if bas > 0 else "< 0" if haut < 0 else "contient 0"


def ligne(exp, marche, comp, mesure, bloc, publie: tuple, ancien: tuple, nouveau: dict) -> dict:
    if not (abs(ancien[0] - publie[0]) < TOLERANCE and abs(ancien[1] - publie[1]) < TOLERANCE):   # pas d'assert : python -O l'ôterait
        raise RuntimeError(f"garde-fou {exp} {marche} {comp} {mesure} : l'ancien schéma ne redonne pas l'IC publié")
    avant, apres = statut(*publie), statut(nouveau["bas"], nouveau["haut"])
    return {"experience": exp, "marche": marche, "comparaison": comp, "mesure": mesure, "bloc": bloc,
            "publie_bas": publie[0], "publie_haut": publie[1], **nouveau, "statut_avant": avant, "statut_apres": apres,
            "statut_basique": statut(nouveau["basique_bas"], nouveau["basique_haut"]), "change": avant != apres}


def comparaisons_paires(exp, marche, series: dict, publies: pd.DataFrame) -> list[dict]:
    """E04, E09, E10 : drawdown (blocs de 250 j) et Sharpe (20, 60, 120 j), comme publiés."""
    sortie = []
    for p in publies.itertuples():
        r1, r2 = series[p.variante], series[p.reference]
        comp = f"{p.variante} − {p.reference}"
        _, a_lo, a_hi = ic_ecart_drawdown(r1, r2)
        sortie.append(ligne(exp, marche, comp, "drawdown max", BLOC_DD, (p.dd_ic_bas, p.dd_ic_haut), (a_lo, a_hi),
                            ic_circulaire(r1, r2, drawdown_max, BLOC_DD, N_BOOT, GRAINE_E04)))
        for bloc in BLOCS_SHARPE:
            _, a_lo, a_hi = ic_ecart_sharpe(pd.Series(r1), pd.Series(r2), bloc=bloc, graine=GRAINE_E04)
            sortie.append(ligne(exp, marche, comp, "Sharpe", bloc,
                                (getattr(p, f"sh_ic_bas_{bloc}"), getattr(p, f"sh_ic_haut_{bloc}")), (a_lo, a_hi),
                                ic_circulaire(r1, r2, sharpe, bloc, N_BOOT, GRAINE_E04)))
    return sortie


def series_e09(prix: pd.DataFrame, fin: str) -> dict[str, np.ndarray]:
    r = prix["ret"].loc[DEBUT_TEST:fin]
    pos = {BH: np.ones(len(r)), **{n: appliquer(w, r) for n, w in poids(prix, fin).items()}}
    return {n: rendements(p, r.values, COUT)[0] for n, p in pos.items()}


# ---------- Expériences ----------

def recalcul_e04_e09_e10() -> list[dict]:
    lignes = []
    e04 = pd.read_csv(SORTIE / "e04_ecarts.csv").query("cout_pb == 10")
    lignes += comparaisons_paires("E04", "NDX", series_e09(charger_prix(), FIN_TEST), e04)
    e09 = pd.read_csv(SORTIE / "e09_ecarts.csv").query("cout_pb == 10")
    e10 = pd.read_csv(SORTIE / "e10_ecarts.csv").query("cout_pb == 10")
    for k, m in enumerate(MARCHES_E09, 1):
        lignes += comparaisons_paires("E09", m, series_e09(charger_marche(m), FIN_E09), e09.query("marche == @m"))
        print(f"  E09 {k}/{len(MARCHES_E09)} ({m})", flush=True)
    for k, m in enumerate(e14.MARCHES, 1):
        prix, fin = e14.donnees_marche(m)
        r = prix["ret"].loc[DEBUT_TEST:fin]
        series = {n: rendements(p, r.values, COUT)[0] for n, p in positions_e10(prix, fin, r).items()}
        lignes += comparaisons_paires("E10", m, series, e10.query("marche == @m"))
        print(f"  E10 {k}/{len(e14.MARCHES)} ({m})", flush=True)
    return lignes


def recalcul_e12() -> list[dict]:
    publies = pd.read_csv(SORTIE / "e12_ecarts_constante.csv").set_index("marche")
    lignes = []
    for m in e12.MARCHES:
        prix, fin = e12.donnees_marche(m)
        pos, r = e12.position_vol(prix, DEBUT_TEST, fin)
        vrai = e12.rendements_nets(pos, r.values)[0]
        const = e12.rendements_nets(np.full(len(r), pos.mean()), r.values)[0]
        p = publies.loc[m]
        _, a_lo, a_hi = e12.ic_ecart_cdar(vrai, const)
        cd = lambda x: cdar(x, e12.ALPHA)
        lignes.append(ligne("E12", m, "ciblage − exposition constante", "CDaR 95 %", e12.BLOC_CDAR,
                            (p.cdar_ic_bas, p.cdar_ic_haut), (a_lo, a_hi),
                            ic_circulaire(vrai, const, cd, e12.BLOC_CDAR, e12.N_BOOT, e12.GRAINE)))
        _, a_lo, a_hi = ic_ecart_sharpe(pd.Series(vrai), pd.Series(const), bloc=20, graine=e12.GRAINE)
        lignes.append(ligne("E12", m, "ciblage − exposition constante", "Sharpe", 20, (p.sh_ic_bas_20, p.sh_ic_haut_20),
                            (a_lo, a_hi), ic_circulaire(vrai, const, sharpe, 20, e12.N_BOOT, e12.GRAINE)))
    return lignes


def recalcul_e14() -> tuple[list[dict], pd.DataFrame]:
    p = e14.panneau({m: e14.series_nettes(m, DEBUT_TEST, e14.FIN_COMMUNE) for m in e14.MARCHES})
    vol, jv = p[e14.VOL].values, p[e14.JMVOL].values
    publies = pd.read_csv(SORTIE / "e14_ic.csv")
    point = e14.ecart_moyen(vol, jv)
    lignes, corr = [], None
    for q in publies.query("stationnaire == False").itertuples():
        ancien = e14.bootstrap_conjoint(vol, jv, bloc=q.bloc)
        idx = indices_bootstrap(len(vol), q.bloc, e14.N_BOOT, np.random.default_rng(e14.GRAINE))
        rep = np.stack([cdar(jv[:, k][idx], e14.ALPHA) - cdar(vol[:, k][idx], e14.ALPHA) for k in range(vol.shape[1])], axis=1)
        e = rep.mean(axis=1)
        lo, hi = float(np.quantile(e, 0.025)), float(np.quantile(e, 0.975))
        nouveau = {"point": point, "bas": lo, "haut": hi, "moyenne_boot": float(e.mean()), "mediane_boot": float(np.median(e)),
                   "basique_bas": 2 * point - hi, "basique_haut": 2 * point - lo}
        lignes.append(ligne("E14", "8 marchés", "JM × vol − vol (moyenne)", "CDaR 95 %", q.bloc, (q.ic_bas, q.ic_haut),
                            (float(np.quantile(ancien, 0.025)), float(np.quantile(ancien, 0.975))), nouveau))
        if q.bloc == e14.BLOC:
            corr = pd.DataFrame(rep, columns=e14.MARCHES).corr()
    if corr is None:
        raise RuntimeError(f"e14_ic.csv n'a pas de ligne à blocs fixes de {e14.BLOC} jours : n_eff des répliques non calculé")
    return lignes, corr


def main() -> None:
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E35 non validé : lancement refusé (voir docs/protocoles/E35_recalcul.md).")
    debut = time.time()
    lignes = recalcul_e04_e09_e10()
    print(f"1/3 E04, E09, E10 faits ({time.time() - debut:.0f} s)", flush=True)
    lignes += recalcul_e12()
    print("2/3 E12 fait", flush=True)
    l14, corr = recalcul_e14()
    lignes += l14
    t = pd.DataFrame(lignes)
    t.to_csv(SORTIE / "e35_recalcul.csv", index=False)
    corr.to_csv(SORTIE / "e35_correlation_repliques_e14.csv")
    v = corr.values[np.triu_indices(len(corr), 1)].mean()
    print(f"3/3 E14 fait. {len(t)} intervalles, {int(t['change'].sum())} statut(s) changé(s) ; "
          f"corrélation moyenne des répliques E14 = {v:.2f}, n_eff = {len(corr) / (1 + (len(corr) - 1) * v):.2f}")
    print(t[t["change"]][["experience", "marche", "comparaison", "mesure", "bloc", "statut_avant", "statut_apres"]].to_string(index=False))


if __name__ == "__main__":
    main()

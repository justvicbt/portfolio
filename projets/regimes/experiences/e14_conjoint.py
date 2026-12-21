"""E14 — Test conjoint multi-marchés : JM × ciblage − ciblage seul, en moyenne sur 8 marchés (H50, ferme R34).

Protocole : docs/protocoles/E14_conjoint.md. Le lancement est REFUSÉ tant que la ligne de statut du protocole
porte « en attente de la validation ».

Un seul test au lieu de 8 décomptes : les 8 marchés sont rééchantillonnés ENSEMBLE (mêmes blocs de dates), ce qui
garde la dépendance dans le temps et entre marchés (revue critique FAI-03 et FAI-14). Statistique : moyenne sur les
8 marchés de CDaR(JM × vol) − CDaR(vol), 10 pb, fenêtre commune 2008-01-01 → 2024-09-27.

    python -m experiences.e14_conjoint puissance   # MDE sur l'entraînement 1990–2007 (avant lancement)
    python -m experiences.e14_conjoint             # lancement (après validation)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from experiences.dependance_marches import correlation_long_terme, moyenne_hors_diagonale, n_effectif
from experiences.e00_anticipation import COUT, DEBUT_TEST, DEBUT_TRAIN, FIN_TEST, FIN_TRAIN, SORTIE
from experiences.e03_placebo import metriques, rendements
from experiences.e09_replication import VOL
from experiences.e10_jm_vol import JMVOL, donnees_marche, positions
from outils.puissance import facteur_mde, indices_bootstrap_ancien as indices_bootstrap   # schéma publié (FAI-24 : recalcul circulaire dans E35)
from outils.risque import cdar

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E14_conjoint.md"
MARCHES = ("NDX", "SPX", "DAX", "N225", "FTSE", "HSI", "TSX", "SMI")
FIN_COMMUNE = FIN_TEST                       # limite du fichier Nasdaq-100 d'E00
ALPHA, BLOC, N_BOOT, GRAINE, PAQUET = 0.95, 60, 2000, 20261220, 250
BLOCS_SECONDAIRES = (20, 120, 250)


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def series_nettes(code: str, debut: str, fin: str) -> pd.DataFrame:
    """Rendements nets (10 pb) du ciblage et du JM × ciblage sur [debut, fin], positions d'E09/E10 inchangées."""
    prix, fin_publiee = donnees_marche(code)
    r = prix["ret"].loc[debut:fin_publiee]
    p = positions(prix, fin_publiee, r)
    s = pd.DataFrame({n: rendements(p[n], r.values, COUT)[0] for n in (VOL, JMVOL)}, index=r.index)
    return s.loc[debut:fin]


def panneau(series: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Calendrier commun (union des jours de cotation) ; un jour férié d'un marché = rendement nul, position inchangée."""
    union = sorted(set().union(*(s.index for s in series.values())))
    return {n: pd.concat({m: s[n] for m, s in series.items()}, axis=1, sort=True).reindex(union).fillna(0.0) for n in (VOL, JMVOL)}


def ecart_moyen(vol: np.ndarray, jmvol: np.ndarray) -> float:
    """vol, jmvol : (T, n_marchés). Moyenne sur les marchés de CDaR(JM × vol) − CDaR(vol)."""
    return float(np.mean([cdar(jmvol[:, k], ALPHA) - cdar(vol[:, k], ALPHA) for k in range(vol.shape[1])]))


def bootstrap_conjoint(vol: np.ndarray, jmvol: np.ndarray, bloc: int = BLOC, n: int = N_BOOT,
                       graine: int = GRAINE, stationnaire: bool = False) -> np.ndarray:
    """Distribution de l'écart moyen : les MÊMES dates pour tous les marchés et les deux stratégies."""
    idx = indices_bootstrap(len(vol), bloc, n, np.random.default_rng(graine), stationnaire)
    sortie = np.empty(n)
    for a in range(0, n, PAQUET):
        i = idx[a:a + PAQUET]
        e = [cdar(jmvol[:, k][i], ALPHA) - cdar(vol[:, k][i], ALPHA) for k in range(vol.shape[1])]
        sortie[a:a + PAQUET] = np.mean(e, axis=0)
    return sortie


def verdict(bas: float, haut: float) -> str:
    return "non réfutée" if bas > 0 else "réfutée"


def puissance_entrainement() -> dict:
    s = {m: series_nettes(m, DEBUT_TRAIN, FIN_TRAIN) for m in MARCHES}
    p = panneau(s)
    dist = bootstrap_conjoint(p[VOL].values, p[JMVOL].values, n=500)
    se = float(np.std(dist, ddof=1))
    par_marche = {m: 100 * (cdar(p[JMVOL][m].values, ALPHA) - cdar(p[VOL][m].values, ALPHA)) for m in MARCHES}
    return {"jours": len(p[VOL]), "erreur_type_pt": 100 * se, "mde_pt": 100 * facteur_mde() * se,
            "ecart_moyen_entrainement_pt": 100 * ecart_moyen(p[VOL].values, p[JMVOL].values), "par_marche_pt": par_marche}


def garde_fou(code: str) -> None:
    """Sur sa période publiée complète, chaque marché redonne les chiffres d'E04/E09/E10 (1e-9)."""
    prix, fin = donnees_marche(code)
    r = prix["ret"].loc[DEBUT_TEST:fin]
    p = positions(prix, fin, r)
    if code == "NDX":
        pub = pd.read_csv(SORTIE / "e04_reference.csv")
    else:
        pub = pd.read_csv(SORTIE / ("e10_metriques.csv")).query("marche == @code")
    pub = pub.query("cout_pb == 10").set_index("variante")
    for n in (VOL, JMVOL):
        m = metriques(rendements(p[n], r.values, COUT), r.index)
        for cle in ("drawdown_max", "sharpe"):
            assert abs(m[cle][0] - pub.loc[n, cle]) < 1e-9, f"garde-fou {code} : {n} {cle}"


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "puissance":
        print(puissance_entrainement())
        return
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E14 non validé : lancement refusé (voir docs/protocoles/E14_conjoint.md).")
    series = {}
    for k, m in enumerate(MARCHES, 1):
        garde_fou(m)
        series[m] = series_nettes(m, DEBUT_TEST, FIN_COMMUNE)
        print(f"{k}/{len(MARCHES)} marchés prêts ({m})", flush=True)
    p = panneau(series)
    vol, jv = p[VOL].values, p[JMVOL].values
    point = ecart_moyen(vol, jv)
    resultats = []
    for bloc, stat in [(BLOC, False), (BLOC, True)] + [(b, False) for b in BLOCS_SECONDAIRES]:
        d = bootstrap_conjoint(vol, jv, bloc=bloc, stationnaire=stat)
        resultats.append({"bloc": bloc, "stationnaire": stat, "ecart_moyen": point,
                          "ic_bas": float(np.quantile(d, 0.025)), "ic_haut": float(np.quantile(d, 0.975))})
        print(f"bloc {bloc}{' stationnaire' if stat else ''} : IC [{resultats[-1]['ic_bas']:.4f} ; {resultats[-1]['ic_haut']:.4f}]", flush=True)
    par_marche = pd.DataFrame({"marche": MARCHES,
                               "ecart_cdar": [cdar(jv[:, k], ALPHA) - cdar(vol[:, k], ALPHA) for k in range(len(MARCHES))]})
    ecarts = pd.DataFrame(jv - vol, columns=MARCHES)
    hebdo = ecarts.set_index(p[VOL].index).resample("W-FRI").sum()
    dep = []
    for nom, mat in (("quotidienne", ecarts.corr()), ("corrigée des retards (1 j)", correlation_long_terme(ecarts)),
                     ("hebdomadaire", hebdo.corr())):
        rho = moyenne_hors_diagonale(mat)
        dep.append({"mesure": nom, "rho_moyen_des_ecarts": rho, "n_eff": n_effectif(len(MARCHES), rho)})
    principal = resultats[0]
    v = verdict(principal["ic_bas"], principal["ic_haut"])
    pd.DataFrame(resultats).to_csv(SORTIE / "e14_ic.csv", index=False)
    par_marche.to_csv(SORTIE / "e14_par_marche.csv", index=False)
    pd.DataFrame(dep).to_csv(SORTIE / "e14_dependance.csv", index=False)
    pd.DataFrame([{"ecart_moyen": point, "ic_bas": principal["ic_bas"], "ic_haut": principal["ic_haut"],
                   "verdict": v}]).to_csv(SORTIE / "e14_verdict.csv", index=False)
    print(par_marche.round(4).to_string(index=False))
    print(pd.DataFrame(dep).round(3).to_string(index=False))
    print(f"PRINCIPAL H50 : écart moyen {100 * point:+.2f} pt, IC [{100 * principal['ic_bas']:+.2f} ; "
          f"{100 * principal['ic_haut']:+.2f}] → {v}")


if __name__ == "__main__":
    main()

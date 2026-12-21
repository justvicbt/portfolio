"""E12 — Placebo du ciblage de volatilité (revue critique FAI-04, NP-07, H48).

Protocole : docs/protocoles/E12_placebo_vol.md. Le lancement est REFUSÉ tant que la ligne de statut du protocole
porte « en attente de la validation ».

Le timing du ciblage de volatilité réduit-il le risque de drawdown au-delà de ce que donnent les mêmes poids
placés au hasard (permutation par blocs de 60 jours, 1 000 placebos) et la même exposition moyenne constante ?
Métrique principale : CDaR à 95 % (outils/risque.py), 10 pb. Conclusion à 6 marchés sur 8.

    python -m experiences.e12_placebo_vol puissance   # MDE sur l'entraînement 1990–2007 (avant lancement)
    python -m experiences.e12_placebo_vol             # lancement (après validation)
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from experiences.e00_anticipation import COUT, DEBUT_TEST, DEBUT_TRAIN, FIN_TEST, FIN_TRAIN, SORTIE, ic_ecart_sharpe
from experiences.e03_placebo import metriques, rendements
from experiences.e04_reference import appliquer, charger_prix, cible_entrainement, poids_vol
from experiences.e09_replication import FIN_E09, VOL, charger_marche
from outils.puissance import indices_bootstrap_ancien as indices_bootstrap, mde_bootstrap   # schéma publié (FAI-24 : recalcul circulaire dans E35)
from outils.risque import cdar, duree_sous_eau, ulcer

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E12_placebo_vol.md"
MARCHES = ("NDX", "SPX", "DAX", "N225", "FTSE", "HSI", "TSX", "SMI")
ALPHA, BLOC_PLACEBO, N_PLACEBOS, SEUIL_RANG = 0.95, 60, 1000, 0.95
BLOC_CDAR, N_BOOT, GRAINE = 250, 2000, 20261219
MARCHES_REQUIS = 6
CONSTANTE = "Exposition constante (moyenne du ciblage)"


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def donnees_marche(code: str) -> tuple[pd.DataFrame, str]:
    return (charger_prix(), FIN_TEST) if code == "NDX" else (charger_marche(code), FIN_E09)


def position_vol(prix: pd.DataFrame, debut: str, fin: str) -> tuple[np.ndarray, pd.Series]:
    """Position du ciblage de vol (cible = médiane d'entraînement) appliquée à t+2, comme E04/E09."""
    ret = prix["ret"]
    r = ret.loc[debut:fin]
    w = poids_vol(ret.loc[:fin], cible_entrainement(ret))
    return appliquer(w, r), r


def placebos(pos: np.ndarray, n: int, bloc: int, rng: np.random.Generator) -> np.ndarray:
    """Matrice (n, T) : la série de positions découpée en blocs consécutifs de `bloc` jours, blocs remis
    dans un ordre aléatoire. Mêmes valeurs (donc même exposition moyenne), timing détruit entre blocs."""
    blocs = [pos[i:i + bloc] for i in range(0, len(pos), bloc)]
    return np.stack([np.concatenate([blocs[j] for j in rng.permutation(len(blocs))]) for _ in range(n)])


def rendements_nets(pos: np.ndarray, ret: np.ndarray, cout: float = COUT) -> np.ndarray:
    """Comme e03.rendements, ligne par ligne si `pos` est une matrice."""
    pos = np.atleast_2d(pos)
    change = np.abs(np.diff(pos, axis=1, prepend=0.0))
    return pos * ret - change * cout


def part_battue(valeur: float, distribution: np.ndarray) -> float:
    """Part des placebos dont la CDaR est strictement pire (plus négative) que celle du vrai ciblage."""
    return float((distribution < valeur).mean())


def soutient(part: float) -> bool:
    return part >= SEUIL_RANG


def verdict(soutiens: list[bool]) -> str:
    n = sum(soutiens)
    if n >= MARCHES_REQUIS:
        return "non réfutée"
    if len(soutiens) - n >= MARCHES_REQUIS:
        return "réfutée"
    return "non concluant"


def ic_ecart_cdar(r1: np.ndarray, r2: np.ndarray) -> tuple[float, float, float]:
    idx = indices_bootstrap(len(r1), BLOC_CDAR, N_BOOT, np.random.default_rng(GRAINE))
    e = cdar(r1[idx], ALPHA) - cdar(r2[idx], ALPHA)
    return cdar(r1, ALPHA) - cdar(r2, ALPHA), float(np.quantile(e, 0.025)), float(np.quantile(e, 0.975))


def evaluer(code: str, pos: np.ndarray, r: pd.Series, rng: np.random.Generator) -> tuple[dict, dict, np.ndarray]:
    ret = r.values
    vrai = rendements_nets(pos, ret)[0]
    plac = rendements_nets(placebos(pos, N_PLACEBOS, BLOC_PLACEBO, rng), ret)
    const = rendements_nets(np.full(len(ret), pos.mean()), ret)[0]
    dist = cdar(plac, ALPHA)
    brut_vrai, brut_plac = rendements_nets(pos, ret, 0.0)[0], rendements_nets(placebos(pos, N_PLACEBOS, BLOC_PLACEBO,
                                                                                         np.random.default_rng(GRAINE)), ret, 0.0)
    ligne = {"marche": code, "cdar_vrai": cdar(vrai, ALPHA), "cdar_placebo_mediane": float(np.median(dist)),
             "part_battue": part_battue(cdar(vrai, ALPHA), dist), "part_battue_brut": part_battue(cdar(brut_vrai, ALPHA), cdar(brut_plac, ALPHA)),
             "part_battue_dd_max": part_battue(float(metriques(vrai[None, :], r.index)["drawdown_max"][0]),
                                               metriques(plac, r.index)["drawdown_max"]),
             "exposition_moyenne": float(pos.mean())}
    ligne["soutient"] = soutient(ligne["part_battue"])
    ec = {"marche": code}
    ec["ecart_cdar"], ec["cdar_ic_bas"], ec["cdar_ic_haut"] = ic_ecart_cdar(vrai, const)
    ec["ecart_sharpe"], ec["sh_ic_bas_20"], ec["sh_ic_haut_20"] = ic_ecart_sharpe(pd.Series(vrai), pd.Series(const), bloc=20, graine=GRAINE)
    autres = {"ulcer_vrai": ulcer(vrai), "ulcer_constante": ulcer(const), "duree_sous_eau_vrai": duree_sous_eau(vrai),
              "duree_sous_eau_constante": duree_sous_eau(const)}
    ec.update(autres)
    return ligne, ec, vrai


def garde_fou(code: str, vrai: np.ndarray, r: pd.Series) -> None:
    """À 10 pb, le ciblage doit redonner le drawdown et le Sharpe publiés par E04 (NDX) ou E09/E10."""
    if code == "NDX":
        pub = pd.read_csv(SORTIE / "e04_reference.csv")
    elif code in ("HSI", "TSX", "SMI"):
        pub = pd.read_csv(SORTIE / "e10_metriques.csv").query("marche == @code")
    else:
        pub = pd.read_csv(SORTIE / "e09_metriques.csv").query("marche == @code")
    pub = pub.query("cout_pb == 10").set_index("variante")
    m = metriques(vrai[None, :], r.index)
    for cle in ("drawdown_max", "sharpe"):
        assert abs(m[cle][0] - pub.loc[VOL, cle]) < 1e-9, f"garde-fou {code} : {cle}"


def puissance_entrainement() -> pd.DataFrame:
    """MDE de l'écart de CDaR ciblage − exposition constante, et dispersion des placebos, sur 1990–2007 SEULEMENT."""
    lignes = []
    for code in MARCHES:
        prix, _ = donnees_marche(code)
        pos, r = position_vol(prix, DEBUT_TRAIN, FIN_TRAIN)
        ret = r.values
        vrai = rendements_nets(pos, ret)[0]
        const = rendements_nets(np.full(len(ret), pos.mean()), ret)[0]
        m = mde_bootstrap(vrai, const, lambda x: cdar(x, ALPHA), bloc=BLOC_CDAR, n=500, graine=GRAINE, ancien=True)
        dist = cdar(rendements_nets(placebos(pos, 500, BLOC_PLACEBO, np.random.default_rng(GRAINE)), ret), ALPHA)
        lignes.append({"marche": code, "jours": len(ret), "mde_cdar_pt": 100 * m["mde"],
                       "placebo_cdar_ecart_type_pt": 100 * float(np.std(dist)),
                       "placebo_cdar_p5_p95_pt": f"{100 * np.quantile(dist, 0.05):.1f} / {100 * np.quantile(dist, 0.95):.1f}",
                       "cdar_vrai_pt": 100 * cdar(vrai, ALPHA), "part_battue_entrainement": part_battue(cdar(vrai, ALPHA), dist)})
    return pd.DataFrame(lignes)


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "puissance":
        print(puissance_entrainement().round(2).to_string(index=False))
        return
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E12 non validé : lancement refusé (voir docs/protocoles/E12_placebo_vol.md).")
    rng = np.random.default_rng(GRAINE)
    rangs, ecarts, series, debut = [], [], {}, time.time()
    for k, code in enumerate(MARCHES, 1):
        prix, fin = donnees_marche(code)
        pos, r = position_vol(prix, DEBUT_TEST, fin)
        ligne, ec, vrai = evaluer(code, pos, r, rng)
        garde_fou(code, vrai, r)
        rangs.append(ligne)
        ecarts.append(ec)
        series[code] = pd.Series(vrai, index=r.index)
        eta = (time.time() - debut) / k * (len(MARCHES) - k)
        print(f"{k}/{len(MARCHES)} marchés faits ({code}), reste ~{eta:.0f} s", flush=True)
    rangs, ecarts = pd.DataFrame(rangs), pd.DataFrame(ecarts)
    communs = pd.concat(series, axis=1).dropna()
    rho = communs.corr().values[np.triu_indices(len(MARCHES), 1)].mean()
    rangs.to_csv(SORTIE / "e12_rangs.csv", index=False)
    ecarts.to_csv(SORTIE / "e12_ecarts_constante.csv", index=False)
    v = verdict(list(rangs["soutient"]))
    pd.DataFrame([{"marches_soutiennent": int(rangs["soutient"].sum()), "verdict": v,
                   "correlation_moyenne_rendements": rho}]).to_csv(SORTIE / "e12_verdict.csv", index=False)
    print(rangs.round(3).to_string(index=False))
    print(ecarts.round(3).to_string(index=False))
    print(f"PRINCIPAL H48 : {int(rangs['soutient'].sum())}/{len(MARCHES)} marchés → {v} ; corrélation moyenne {rho:.2f}")


if __name__ == "__main__":
    main()

"""E10 — Le JM ajoute-t-il quelque chose au ciblage de volatilité ? (R32, H47)

Protocole : docs/protocoles/E10_jm_vol_nouveaux_marches.md. Le lancement est REFUSÉ tant que le protocole
porte la mention « en attente de la validation » (règle : rien sur les données de test avant la validation).

Code d'E09 sans changement de paramètre. On n'extrait que le buy & hold, le ciblage de volatilité, le JM D+1
et le JM × ciblage de volatilité. Principal : JM × vol − vol sur 3 marchés jamais vus (Hang Seng, TSX, SMI),
règle de H9, conclusion à 2 marchés sur 3. Secondaire : les 5 marchés déjà vus (E04, E09), sans essai nouveau.

    python -m experiences.e10_jm_vol
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from experiences.e00_anticipation import COUT, DEBUT_TEST, FIN_TEST, SORTIE, ic_ecart_sharpe
from experiences.e03_placebo import GRAINE, metriques, rendements
from experiences.e04_reference import BLOCS_SHARPE, appliquer, charger_prix, ic_ecart_drawdown
from experiences.e09_replication import (FIN_E09, JM, MARCHES, MULTIPLES_COUT, VOL, charger_marche, poids,
                                         verdict_h9)

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E10_jm_vol_nouveaux_marches.md"
BH = "0 · Buy & hold"
JMVOL = "7 · JM × ciblage de volatilité"
GARDEES = (VOL, JM, JMVOL)
NOUVEAUX = ("HSI", "TSX", "SMI")
DEJA_VUS = ("NDX",) + MARCHES
COMPARAISONS = ((JMVOL, VOL), (JM, VOL))
MARCHES_REQUIS = 2


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte   # la ligne de statut seule (la section Tests cite la phrase)


def positions(prix: pd.DataFrame, fin: str, r: pd.Series) -> dict[str, np.ndarray]:
    """Buy & hold et les 3 variantes du protocole, rien d'autre (poids calcule aussi les autres)."""
    w = poids(prix, fin)
    return {BH: np.ones(len(r)), **{n: appliquer(w[n], r) for n in GARDEES}}


def evaluer(code: str, prix: pd.DataFrame, fin: str) -> tuple[list, list, dict]:
    r = prix["ret"].loc[DEBUT_TEST:fin]
    ret, dates, ans = r.values, r.index, len(r) / 252
    metr, ecarts, series = [], [], {}
    for nom, p in positions(prix, fin, r).items():
        for m in MULTIPLES_COUT:
            rr = rendements(p, ret, COUT * m)[0]
            series[(nom, m)] = rr
            met = {c: float(v[0]) for c, v in metriques(rr[None, :], dates).items()}
            metr.append({"marche": code, "variante": nom, "cout_pb": round(COUT * m * 1e4), **met,
                         "turnover_annuel": np.abs(np.diff(p, prepend=0.0)).sum() / ans, "part_investie": p.mean()})
    for a, b in COMPARAISONS:
        for m in MULTIPLES_COUT:
            r1, r2 = series[(a, m)], series[(b, m)]
            l = {"marche": code, "groupe": "nouveau" if code in NOUVEAUX else "déjà vu",
                 "variante": a, "reference": b, "cout_pb": round(COUT * m * 1e4)}
            l["ecart_dd"], l["dd_ic_bas"], l["dd_ic_haut"] = ic_ecart_drawdown(r1, r2)
            for bloc in BLOCS_SHARPE:
                s = ic_ecart_sharpe(pd.Series(r1), pd.Series(r2), bloc=bloc, graine=GRAINE)
                l["ecart_sharpe"], l[f"sh_ic_bas_{bloc}"], l[f"sh_ic_haut_{bloc}"] = s
            ecarts.append(l)
    return metr, ecarts, series


def garde_fou(code: str, metr: list) -> None:
    """À 10 pb, les 3 variantes doivent redonner les chiffres publiés par E04 (Nasdaq-100) ou E09."""
    if code == "NDX":
        pub = pd.read_csv(SORTIE / "e04_reference.csv")
    else:
        pub = pd.read_csv(SORTIE / "e09_metriques.csv").query("marche == @code")
    pub = pub.query("cout_pb == 10").set_index("variante")
    for l in metr:
        if l["cout_pb"] == 10 and l["variante"] in GARDEES:
            for cle in ("drawdown_max", "sharpe"):
                assert abs(l[cle] - pub.loc[l["variante"], cle]) < 1e-9, f"garde-fou {code} : {l['variante']} {cle}"


def verdict_global(verdicts: list[str]) -> str:
    for v in ("non réfutée", "réfutée"):
        if verdicts.count(v) >= MARCHES_REQUIS:
            return v
    return "non concluant"


def donnees_marche(code: str) -> tuple[pd.DataFrame, str]:
    return (charger_prix(), FIN_TEST) if code == "NDX" else (charger_marche(code), FIN_E09)


def main() -> None:
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E10 non validé : lancement refusé (voir docs/protocoles/E10_jm_vol_nouveaux_marches.md).")
    metr, ecarts, debut = [], [], time.time()
    tous = DEJA_VUS + NOUVEAUX            # garde-fou sur les marchés déjà vus AVANT les nouveaux
    for k, code in enumerate(tous, 1):
        prix, fin = donnees_marche(code)
        m, e, _ = evaluer(code, prix, fin)
        if code in DEJA_VUS:
            garde_fou(code, m)
        metr += m
        ecarts += e
        eta = (time.time() - debut) / k * (len(tous) - k)
        print(f"{k}/{len(tous)} marchés faits ({code}), reste ~{eta:.0f} s", flush=True)
    pd.DataFrame(metr).to_csv(SORTIE / "e10_metriques.csv", index=False)
    ecarts = pd.DataFrame(ecarts)
    ecarts.to_csv(SORTIE / "e10_ecarts.csv", index=False)
    decider(ecarts)


def decider(ecarts: pd.DataFrame) -> None:
    lignes = []
    base = ecarts.query("cout_pb == 10")
    for (groupe, a), g in base.groupby(["groupe", "variante"], sort=False):
        par_marche = {l.marche: verdict_h9(l) for l in g.itertuples()}
        principal = groupe == "nouveau" and a == JMVOL
        v = verdict_global(list(par_marche.values())) if groupe == "nouveau" else "confirmatoire"
        lignes.append({"groupe": groupe, "variante": a, "reference": VOL, "verdicts": par_marche,
                       "verdict": v, "principal": principal})
        print(f"{'PRINCIPAL ' if principal else ''}{groupe}, {a} − {VOL} : {par_marche} → {v}")
    pd.DataFrame(lignes).to_csv(SORTIE / "e10_verdicts.csv", index=False)


if __name__ == "__main__":
    main()

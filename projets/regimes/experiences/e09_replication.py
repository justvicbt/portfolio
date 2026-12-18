"""Expérience 9 — Réplication d'E00, E03 et E04 sur 4 marchés (H9 principale ; H8, H17, H12, H7)

    python -m experiences.e09_replication

Protocole préenregistré : docs/protocoles/E09_replication_marches.md (commit 44fbe31).

Le code d'E00, E03 et E04 est appliqué sans aucun changement de paramètre au S&P 500, au DAX, au
Nikkei 225 et au FTSE 100 (entraînement 1990–2007, test 2008-01-01 → 2026-12-16). Le Nasdaq-100 sert
seulement de garde-fou (la chaîne doit redonner les chiffres d'E04) ; le CAC 40 est réservé au test
final et n'est jamais chargé ici.
"""
import time

import numpy as np
import pandas as pd

from experiences.e00_anticipation import COUT, DEBUT_TEST, FIN_TEST, SORTIE, ic_ecart_sharpe
from experiences.e03_placebo import (GRAINE, distribution, metriques, part_battue, placebo_a, rendements,
                                     signaux_honnetes)
from experiences.e04_reference import (BLOCS_SHARPE, appliquer, charger_prix, cible_entrainement,
                                       ic_ecart_drawdown, poids_vol, regle_200, regle_200_vol)
from experiences.marches import DOSSIER, RESERVES

MARCHES = ("SPX", "DAX", "N225", "FTSE")
FIN_E09 = "2026-12-16"
MULTIPLES_COUT = (1, 2, 3)
assert not RESERVES & set(MARCHES), "le CAC 40 est réservé au test final"

JM, HMM, VOL, R200V = "4 · JM D+1", "5 · HMM D+1", "3 · Ciblage de volatilité", "2 · Règle 200 jours + volatilité"


def charger_marche(code: str, dossier=DOSSIER) -> pd.DataFrame:
    """close et rendement simple d'un marché de data/marches, sans valeur nulle."""
    if code in RESERVES:
        raise ValueError(f"{code} est réservé au test final")
    df = pd.read_csv(dossier / f"{code}.csv", parse_dates=["date"], index_col="date").dropna()
    df["ret"] = df["close"].pct_change()
    return df.dropna()


def poids(prix: pd.DataFrame, fin_test: str) -> dict[str, pd.Series]:
    """Les 7 variantes d'E04 + les 2 variantes B d'E00, décidées à la clôture de t."""
    close, ret = prix["close"], prix["ret"]
    p_hmm, jm, hmm_b, jm_b = signaux_honnetes(ret, fin_test, avec_bloc=True)
    w_vol = poids_vol(ret, cible_entrainement(ret))
    jm = jm.astype(float)
    return {
        "1 · Règle 200 jours": regle_200(close),
        R200V: regle_200_vol(close, ret),
        VOL: w_vol,
        JM: jm,
        HMM: (p_hmm > 0.5).astype(float),
        "6 · HMM progressif": p_hmm,
        "7 · JM × ciblage de volatilité": jm * w_vol.reindex(jm.index),
        "B · JM predict() sur le test": jm_b.astype(float),
        "B · HMM Viterbi sur le test": hmm_b.astype(float),
    }


def garde_fou_ndx() -> None:
    """La chaîne d'E09 appliquée au Nasdaq-100 (fin 2024-09-27) doit redonner E04 et E00 B."""
    prix = charger_prix()
    r = prix["ret"].loc[DEBUT_TEST:FIN_TEST]
    w = poids(prix, FIN_TEST)
    e04 = pd.read_csv(SORTIE / "e04_reference.csv").query("cout_pb == 10").set_index("variante")
    for nom in (JM, VOL, R200V):
        m = metriques(rendements(appliquer(w[nom], r), r.values), r.index)
        for cle in ("sharpe", "drawdown_max"):
            assert abs(m[cle][0] - e04.loc[nom, cle]) < 1e-9, f"garde-fou E04 : {nom} {cle}"
    e00 = pd.read_csv(SORTIE / "e00_anticipation.csv").set_index("variante")
    pos_b = w["B · JM predict() sur le test"].shift(1).reindex(r.index).fillna(0.0).values   # E00 B : sans délai
    sh = metriques(rendements(pos_b, r.values), r.index)["sharpe"][0]
    assert abs(sh - e00.loc["JM B · entraînement seul, predict() sur le test", "sharpe"]) < 1e-9, "garde-fou E00 B"
    print("Garde-fou Nasdaq-100 : chiffres d'E04 et d'E00 B retrouvés à l'identique.")


def verdict_h9(l) -> str:
    if l.dd_ic_bas > 0:
        return "non réfutée"
    if l.sh_ic_bas_20 > 0:
        return "non concluant"
    return "réfutée"


def main() -> None:
    garde_fou_ndx()
    metr, ecarts, placebos, debut = [], [], [], time.time()
    for k, code in enumerate(MARCHES, 1):
        prix = charger_marche(code)
        r = prix["ret"].loc[DEBUT_TEST:FIN_E09]
        ret, dates, ans = r.values, r.index, len(r) / 252
        pos = {"0 · Buy & hold": np.ones(len(ret)), **{n: appliquer(w, r) for n, w in poids(prix, FIN_E09).items()}}
        series = {}
        for nom, p in pos.items():
            for m in MULTIPLES_COUT:
                rr = rendements(p, ret, COUT * m)[0]
                series[(nom, m)] = rr
                met = {c: float(v[0]) for c, v in metriques(rr[None, :], dates).items()}
                metr.append({"marche": code, "variante": nom, "cout_pb": round(COUT * m * 1e4), **met,
                             "turnover_annuel": np.abs(np.diff(p, prepend=0.0)).sum() / ans, "part_investie": p.mean()})

        comparaisons = [(n, "0 · Buy & hold") for n in pos if not n.startswith(("0", "B"))]
        comparaisons += [(JM, VOL), (JM, R200V), (HMM, VOL), (HMM, R200V),
                         ("B · JM predict() sur le test", JM), ("B · HMM Viterbi sur le test", HMM)]
        for a, b in comparaisons:
            for m in MULTIPLES_COUT:
                r1, r2 = series[(a, m)], series[(b, m)]
                l = {"marche": code, "variante": a, "reference": b, "cout_pb": round(COUT * m * 1e4)}
                l["ecart_dd"], l["dd_ic_bas"], l["dd_ic_haut"] = ic_ecart_drawdown(r1, r2)
                for bloc in BLOCS_SHARPE:
                    s = ic_ecart_sharpe(pd.Series(r1), pd.Series(r2), bloc=bloc, graine=GRAINE)
                    l["ecart_sharpe"], l[f"sh_ic_bas_{bloc}"], l[f"sh_ic_haut_{bloc}"] = s
                ecarts.append(l)

        rng = np.random.default_rng(GRAINE)          # comme E03 : une graine, HMM puis JM
        for nom in (HMM, JM):
            dist = distribution(pos[nom], ret, dates, placebo_a, rng, f"{code} placebo A {nom}")
            for m in MULTIPLES_COUT:
                dd = metriques(rendements(pos[nom], ret, COUT * m), dates)["drawdown_max"][0]
                placebos.append({"marche": code, "modele": nom, "cout_pb": round(COUT * m * 1e4),
                                 "drawdown_detecteur": dd, "part_battue": part_battue(dd, dist[(m, "drawdown_max")]),
                                 "placebo_mediane": float(np.median(dist[(m, "drawdown_max")]))})
        eta = (time.time() - debut) / k * (len(MARCHES) - k)
        print(f"{k}/{len(MARCHES)} marchés faits ({code}), reste ~{eta:.0f} s", flush=True)

    metr, ecarts, placebos = pd.DataFrame(metr), pd.DataFrame(ecarts), pd.DataFrame(placebos)
    metr.to_csv(SORTIE / "e09_metriques.csv", index=False)
    ecarts.to_csv(SORTIE / "e09_ecarts.csv", index=False)
    placebos.to_csv(SORTIE / "e09_placebos.csv", index=False)
    decider(metr, ecarts, placebos)


def decider(metr: pd.DataFrame, ecarts: pd.DataFrame, placebos: pd.DataFrame) -> None:
    """Critères préenregistrés, à 10 pb, marché par marché puis « au moins 3 marchés sur 4 »."""
    e = ecarts[ecarts.cout_pb == 10].set_index(["marche", "variante", "reference"])
    p = placebos[placebos.cout_pb == 10].set_index(["marche", "modele"])
    m = metr[metr.cout_pb == 10].set_index(["marche", "variante"])
    lignes = []
    for c in MARCHES:
        h9 = verdict_h9(e.loc[(c, JM, VOL)])
        l17 = e.loc[(c, JM, R200V)]
        h17 = "réfutée" if l17.dd_ic_bas > 0 or l17.sh_ic_bas_20 > 0 else "non réfutée"
        parts = [p.loc[(c, n), "part_battue"] for n in (HMM, JM)]
        h8 = ("non réfutée" if min(parts) >= 0.95 else "réfutée" if max(parts) < 0.80 else "non concluant")
        h12 = "biais significatif" if e.loc[(c, "B · JM predict() sur le test", JM)].sh_ic_bas_20 > 0 else "non significatif"
        rapport = m.loc[(c, JM), "drawdown_max"] / m.loc[(c, "0 · Buy & hold"), "drawdown_max"]
        h7 = "non réfutée" if rapport < 0.80 else "réfutée"
        lignes.append({"marche": c, "H9": h9, "H17": h17, "H8": h8, "H8_parts_HMM_JM": [round(x, 3) for x in parts],
                       "H12_JM": h12, "H7": h7, "dd_JM/dd_BH": round(rapport, 3)})
    v = pd.DataFrame(lignes).set_index("marche")
    v.to_csv(SORTIE / "e09_verdicts.csv")
    print(v.to_string())

    def compte(col, val):
        return int((v[col] == val).sum())
    h9 = ("NON RÉFUTÉE" if compte("H9", "non réfutée") >= 3 else
          "RÉFUTÉE" if compte("H9", "réfutée") >= 3 else "NON CONCLUANT")
    print(f"\nH9 (principale) : {h9} — non réfutée sur {compte('H9', 'non réfutée')}, "
          f"réfutée sur {compte('H9', 'réfutée')}, non concluant sur {compte('H9', 'non concluant')} marché(s)")
    h8 = ("NON RÉFUTÉE" if compte("H8", "non réfutée") >= 3 else
          "RÉFUTÉE" if compte("H8", "réfutée") >= 3 else "NON CONCLUANT")
    h17 = "RÉFUTÉE" if compte("H17", "réfutée") >= 3 else "NON RÉFUTÉE"
    n12 = compte("H12_JM", "biais significatif")
    h12 = "NON RÉFUTÉE" if n12 >= 3 else "RÉFUTÉE" if n12 <= 1 else "NON CONCLUANT"
    h7 = ("NON RÉFUTÉE" if compte("H7", "non réfutée") >= 3 else
          "RÉFUTÉE" if compte("H7", "réfutée") >= 3 else "NON CONCLUANT")
    print(f"Secondaires : H8 {h8} · H17 {h17} · H12 {h12} ({n12}/4) · H7 {h7}")


if __name__ == "__main__":
    main()

"""E45b — Intervalle de H86 (effet moyen du timing pendant les baisses) au test final : couverture sur données SIMULÉES.
0 essai, 0 test. Règle et mondes : docs/protocoles/E45b_intervalle_h86.md. Aucune réserve lue.

    python -m experiences.e45b_intervalle_h86
"""
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd

from experiences import e45_intervalle_final as e45
from experiences.e00_anticipation import SORTIE
from experiences.e48_timing_moyen import lot_reserve

GRAINE, N, LOT, MIN_EPISODES = 20270501, 1000, 50, 3
FENETRES = {"US 1885–1984": (["US 1926–1984", "US 1885–1925"], 22), "CAC 2008–2026": (["CAC 2008–2026"], 4)}   # épisodes : médianes d'E48
MONDES, OBSERVES, CONTROLE = ("GARCH", "GJR", "bootstrap"), "effets observés", "GJR agité"
FAMILLES = ("percentile", "centre", "student")


def ligne(x: np.ndarray, monde: str, fenetre: str, rng) -> dict:
    x = np.asarray(x, dtype=float)
    rep = x[rng.integers(0, len(x), size=(e45.N_BOOT, len(x)))].mean(1)
    return {"hypothese": "H86", "monde": monde, "fenetre": fenetre, "n": len(x), "erreur_type": x.std(ddof=1) / np.sqrt(len(x)), **e45.bornes(rep, x.mean(), "blocs")}


def lot(monde: str, n: int, graine: tuple) -> list[dict]:
    rng = np.random.default_rng((*graine, 1))          # distincte de celle du monde simulé
    if monde == OBSERVES:
        effets = pd.read_csv(SORTIE / "e48_episodes.csv").effet_timing.to_numpy()
        return [ligne(rng.choice(effets, k), monde, f, rng) for f, (_, k) in FENETRES.items() for _ in range(n)]
    d = lot_reserve(monde, n, graine)
    return [ligne(g, monde, f, rng) for f, (parts, _) in FENETRES.items()
            for _, g in d[d.fenetre.isin(parts)].groupby("histoire").effet_timing if len(g) >= MIN_EPISODES]


def calibrer(mondes: tuple, controle: str, graine: int, n: int = N) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(couverture de chaque cellule, intervalle retenu par fenêtre). `mondes` et « effets observés » servent au choix, `controle` non."""
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=6) as ex:
        f = [ex.submit(lot, m, LOT, (graine, k, i)) for k, m in enumerate((*mondes, OBSERVES, controle)) for i in range(n // LOT)]
        for i, x in enumerate(as_completed(f), 1):
            x.result()
            if i % 10 == 0:
                print(f"  lot {i}/{len(f)} ({time.time() - t0:.0f} s, reste ~{(time.time() - t0) / i * (len(f) - i):.0f} s)", flush=True)
        d = pd.DataFrame([l for x in f for l in x.result()])
    t = e45.couvertures(d, FAMILLES).assign(part_sans_intervalle=lambda x: 1 - x.histoires / n)
    return t.assign(role=np.where(t.monde == controle, "contrôle déclaré", "choix")), e45.choix_par_mesure(t[t.monde != controle])


def main() -> None:
    t, choix = calibrer(MONDES, CONTROLE, GRAINE)
    t.to_csv(SORTIE / "e45b_couverture.csv", index=False)
    choix.to_csv(SORTIE / "e45b_choix.csv", index=False)
    print(choix.round(3).to_string(index=False))
    r = t.merge(choix[["fenetre", "famille", "facteur"]])
    print(pd.concat([r, t[(t.famille == "percentile") & (t.facteur == 1)]]).round(3).to_string(index=False))


if __name__ == "__main__":
    main()

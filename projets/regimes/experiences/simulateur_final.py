"""Simulateur des nuls du test final : GARCH et GJR ajustés sur les rendements LOGARITHMIQUES, chocs recentrés, retour aux rendements
simples. Une perte de plus de 100 % en un jour est impossible par construction (défaut trouvé dans E49).
Protocole : docs/protocoles/E45c_simulateur_final.md. Les résultats publiés avec e21.simuler ne sont pas recalculés.

    python -m experiences.simulateur_final   # pire journée simulée contre pire journée réelle, entraînement 1990–2007
"""
import numpy as np
import pandas as pd

from experiences import e21_choc_protection as e21
from experiences.e00_anticipation import FIN_TRAIN, SORTIE

GRAINE = 20270801


def ajuster(r: np.ndarray, gjr: bool) -> dict:
    """`r` : rendements simples. Paramètres et résidus sur log(1 + r) ; résidus de moyenne nulle et de variance 1."""
    p = e21.ajuster(np.log1p(np.asarray(r, dtype=float)), gjr)
    z = p["residus"]
    return {**p, "residus": (z - z.mean()) / z.std()}


def simuler(par: dict, T: int, n: int, rng, echelle: float = 1.0) -> np.ndarray:
    """(n, T) rendements simples. `echelle` multiplie les rendements logarithmiques (monde agité)."""
    return np.expm1(echelle * e21.simuler(par, T, n, rng))


def pire_journee(n: int = 500) -> pd.DataFrame:
    """Pire journée de l'entraînement, réelle et simulée à longueur égale, ancien simulateur (rendements simples) et nouveau."""
    from experiences import e49_replication_indices as e49          # importe e45, qui importe ce module
    lignes = []
    for i, (m, (r, _)) in enumerate({**e49.sept(FIN_TRAIN), **e49.series(FIN_TRAIN)[0]}.items()):
        x = r.to_numpy()
        for gjr in (False, True):
            for nom, a, s in (("ancien", e21.ajuster, e21.simuler), ("corrigé", ajuster, simuler)):
                pires = s(a(x, gjr), len(x), n, np.random.default_rng((GRAINE, i, gjr))).min(axis=1)
                lignes.append({"indice": m, "modele": "GJR" if gjr else "GARCH", "simulateur": nom, "seances": len(x), "pire_reelle": x.min(), "pire_simulee_mediane": np.median(pires),
                               "pire_simulee_q05": np.quantile(pires, 0.05), "pire_simulee_min": pires.min(), "part_plus_douce_que_la_reelle": (pires > x.min()).mean(),
                               "part_sous_moins_50": (pires < -0.5).mean(), "part_impossible": (pires <= -1).mean()})
    return pd.DataFrame(lignes)


if __name__ == "__main__":
    t = pire_journee()
    t.to_csv(SORTIE / "simulateur_pire_journee.csv", index=False)
    print(t.round(3).to_string(index=False))

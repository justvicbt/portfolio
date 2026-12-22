"""Puissance statistique : effet minimal détectable (MDE) d'un écart apparié (revue critique FAI-01, NP-04).

À utiliser AVANT un lancement, sur l'entraînement ou sur des données simulées, jamais sur le test.

- `mde_depuis_ic(largeur)` : ordre de grandeur à partir de la largeur d'un IC à 95 % déjà publié
  (erreur type ≈ largeur / 3,92 ; MDE = (z_{1−α/2} + z_puissance) × erreur type ≈ 2,8 erreurs types).
- `puissance_prudente(effet, erreur_type)` : règle v2 des protocoles (au moins 80 % avec effet / 2 et dispersion × 1,5).
- `indices_bootstrap(T, bloc, n, rng, stationnaire)` : blocs fixes **circulaires** (Politis et Romano 1992 :
  débuts tirés dans [0, T), indices modulo T, chaque jour tiré aussi souvent) ou bootstrap stationnaire de
  Politis et Romano (1994), blocs de longueur géométrique de moyenne `bloc`.
- `indices_bootstrap_ancien` : l'ancien schéma à blocs fixes non circulaires d'E00/E04 (dernier jour jamais tiré,
  bords sous-pondérés : revue n°4, FAI-24). Gardé pour reproduire E12 et E14 tels que publiés et pour E35.
- `mde_bootstrap(r1, r2, metrique, ...)` : erreur type de l'écart metrique(r1) − metrique(r2) par
  bootstrap apparié (les deux séries reprennent les MÊMES jours), puis MDE.
"""
from statistics import NormalDist

import numpy as np


def facteur_mde(puissance: float = 0.80, niveau: float = 0.95) -> float:
    z = NormalDist().inv_cdf
    return z(1 - (1 - niveau) / 2) + z(puissance)


def mde_depuis_ic(largeur: float, puissance: float = 0.80, niveau: float = 0.95) -> float:
    erreur_type = largeur / (2 * NormalDist().inv_cdf(1 - (1 - niveau) / 2))
    return facteur_mde(puissance, niveau) * erreur_type


def puissance_prudente(effet: float, erreur_type: float, facteur_effet: float = 0.5, facteur_dispersion: float = 1.5,
                       niveau: float = 0.95) -> float:
    """Puissance d'un test bilatéral (côté de l'effet) après prudence : effet × 0,5, dispersion × 1,5 (règle v2,
    FAI-38 ; facteurs suivis dans docs/facteurs_prudence.md). Facteurs à 1 : puissance sans prudence."""
    n = NormalDist()
    return n.cdf(abs(effet) * facteur_effet / (erreur_type * facteur_dispersion) - n.inv_cdf(1 - (1 - niveau) / 2))


def indices_bootstrap(T: int, bloc: int, n: int, rng: np.random.Generator,
                      stationnaire: bool = False, longueur: int | None = None) -> np.ndarray:
    """Matrice (n, T) d'indices de jours. Blocs fixes : débuts tirés uniformément, blocs recollés.
    Stationnaire : à chaque jour, nouveau bloc avec probabilité 1 / bloc, sinon jour suivant (circulaire).
    `longueur` (les deux modes) fabrique des séries plus longues ou plus courtes que la source (défaut : T)."""
    L = T if longueur is None else longueur
    if not stationnaire:                  # blocs circulaires : aucun jour n'est désavantagé
        debuts = rng.integers(0, T, size=(n, -(-L // bloc)))
        return ((debuts[:, :, None] + np.arange(bloc)) % T).reshape(n, -1)[:, :L]
    idx = np.empty((n, L), dtype=int)
    idx[:, 0] = rng.integers(0, T, size=n)
    nouveau = rng.random((n, L)) < 1 / bloc
    sauts = rng.integers(0, T, size=(n, L))
    for t in range(1, L):
        idx[:, t] = np.where(nouveau[:, t], sauts[:, t], (idx[:, t - 1] + 1) % T)
    return idx


def indices_bootstrap_ancien(T: int, bloc: int, n: int, rng: np.random.Generator,
                             stationnaire: bool = False) -> np.ndarray:
    """Ancien schéma (E00/E04, E12, E14 publiés) : débuts dans [0, T − bloc), non circulaire. Ne plus l'utiliser
    pour une nouvelle expérience : le dernier jour n'est jamais tiré et les bords sont sous-pondérés (FAI-24)."""
    if stationnaire:
        return indices_bootstrap(T, bloc, n, rng, stationnaire=True)
    debuts = rng.integers(0, T - bloc, size=(n, T // bloc + 1))
    return (debuts[:, :, None] + np.arange(bloc)).reshape(n, -1)[:, :T]


def mde_bootstrap(r1, r2, metrique, bloc: int = 250, n: int = 1000, graine: int = 20261219,
                  stationnaire: bool = False, puissance: float = 0.80, ancien: bool = False) -> dict:
    """`metrique` prend une matrice (n, T) de rendements et rend un vecteur (n,).
    `ancien=True` : schéma non circulaire, seulement pour reproduire un MDE publié (E12)."""
    r1, r2 = np.asarray(r1, dtype=float), np.asarray(r2, dtype=float)
    tirage = indices_bootstrap_ancien if ancien else indices_bootstrap
    idx = tirage(len(r1), bloc, n, np.random.default_rng(graine), stationnaire)
    ecarts = metrique(r1[idx]) - metrique(r2[idx])
    erreur_type = float(np.std(ecarts, ddof=1))
    return {"ecart": float(metrique(r1[None, :])[0] - metrique(r2[None, :])[0]),
            "erreur_type": erreur_type, "mde": facteur_mde(puissance) * erreur_type}

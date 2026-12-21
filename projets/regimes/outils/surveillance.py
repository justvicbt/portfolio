"""Surveillance de la calibration du ciblage de volatilité par e-processus (NP-20, critère F4 v2).

Si le modèle de risque tient, z_t = w_t · r_t / (σ*/√252) (w_t : exposition appliquée au rendement r_t) a un carré
moyen borné. On teste H0 : E[z_t² | passé] ≤ M0 en pariant chaque jour :
    E_t = moyenne sur k de Π_{s ≤ t} (1 + λ_k (z_s² − M0)),   0 < λ_k < 1/M0,
mélange d'e-processus, donc e-processus. Sous H0, P(sup_t E_t ≥ 20) ≤ 1/20 (inégalité de Ville) : une alerte à
E_t ≥ 20 a au plus 5 % de chances d'être fausse, quel que soit l'horizon et le moment où l'on regarde.

Choix figés le 21/12/2026, sur l'entraînement 1990–2007 seulement (S&P 500) :
  - M0 = 1,3. Même calibré, E[z²] dépasse 1 (bruit de l'estimateur EWM : 1,10 par l'inégalité de Jensen, simulé) et
    atteint 1,27 dans la pire année d'entraînement (1997). L'alerte signale donc un risque persistant pire que tout
    ce qu'a connu l'entraînement, pas une simple année agitée.
  - mises λ_k = c_k / M0, c_k ∈ {0,02 ; 0,05 ; 0,1 ; 0,25 ; 0,5} ; seuil 20.
"""
import numpy as np

M0, SEUIL = 1.3, 20.0
MISES = tuple(c / M0 for c in (0.02, 0.05, 0.1, 0.25, 0.5))


def z_carre(position: np.ndarray, rendement: np.ndarray, cible: float) -> np.ndarray:
    """z_t² pour l'exposition appliquée au rendement du même jour."""
    return (np.asarray(position, dtype=float) * np.asarray(rendement, dtype=float) / (cible / np.sqrt(252))) ** 2


def e_processus(z2: np.ndarray, m0: float = M0, mises=MISES) -> np.ndarray:
    """Trajectoire E_t (mélange à poids égaux des mises fixes). Les jours sans donnée (NaN) ne parient pas."""
    z2 = np.nan_to_num(np.asarray(z2, dtype=float), nan=m0)
    log = np.cumsum(np.log1p(np.outer(z2 - m0, mises)), axis=0)       # (T, K), sommes de logs : pas de dépassement
    return np.exp(log).mean(axis=1)


def premiere_alerte(e: np.ndarray, seuil: float = SEUIL) -> int | None:
    """Indice du premier jour où E_t ≥ seuil (ou None)."""
    i = np.flatnonzero(np.asarray(e) >= seuil)
    return int(i[0]) if len(i) else None

"""Loi de la protection du ciblage de volatilité par épisode (DEC-01, H65). Formule FIGÉE avant toute lecture des
épisodes observés (FAI-34) ; aucun paramètre n'est ajusté sur des données de marché.

Modèle (dossier v2, DEC-01) : au début d'un épisode de T jours, la volatilité passe de σ0 à σ1. L'estimateur EWM des
rendements au carré (span 20, comme le ciblage du projet) suit avec un retard :
    σ_est²(k) = σ1² + (σ0² − σ1²)·(1 − a)^k,   a = 2/(span + 1),  constante de temps τ = −1/ln(1 − a) ≈ 10 jours,
k = nombre de jours de l'épisode déjà observés. Exposition décidée en k et appliquée au rendement de k + 2 (comme le
projet) : w = min(1, σ*/σ_est). Pour une baisse régulière, la perte du ciblage vaut la moyenne de w fois celle du
buy & hold, d'où la part de perte évitée
    S = 1 − (1/T)·Σ_{j=1..T} w_j,   w_j = min(1, σ*/σ_est(max(0, j − 2))).
Limites : T ≫ τ → S → 1 − min(1, σ*/σ1) ; σ1 = σ0 → S = 1 − min(1, σ*/σ0) (simple effet d'exposition).

Entrées (loi explicative, décision de Victor du 21/12/2026) : σ0 = volatilité EWM au pic ; σ1 = volatilité réalisée
de l'épisode, √(252 · moyenne des rendements au carré) ; T = nombre de jours de l'épisode ; σ* = cible d'entraînement.
Volatilités annualisées. Version composée (ajoutée sur simulé avant le gel, 21/12/2026) : la perte du buy & hold
sur l'épisode corrige l'approximation linéaire, qui surestimait S de 0,04 à 0,09 pour des pertes de 20 à 40 %.
Ignorés : coûts, bruit de l'estimateur (Jensen : exposition réelle un peu plus haute, S réalisée de 0,02 à 0,04 plus
basse), dérive dans les rendements au carré, forme non régulière de la baisse.
"""
import numpy as np

SPAN, DELAI = 20, 2
A = 2 / (SPAN + 1)
TAU = -1 / np.log(1 - A)


def expositions(sigma0: float, sigma1: float, T: int, cible: float, span: int = SPAN, delai: int = DELAI) -> np.ndarray:
    """Exposition appliquée à chacun des T jours de l'épisode."""
    a = 2 / (span + 1)
    k = np.maximum(0, np.arange(1, T + 1) - delai)
    sigma_est = np.sqrt(sigma1 ** 2 + (sigma0 ** 2 - sigma1 ** 2) * (1 - a) ** k)
    return np.minimum(1.0, cible / sigma_est)


def part_evitee_predite(sigma0: float, sigma1: float, T: int, cible: float, perte: float | None = None,
                        span: int = SPAN, delai: int = DELAI) -> float:
    """S = 1 − exposition moyenne w̄ (formule du dossier) ; avec `perte` (perte du buy & hold sur l'épisode, < 0),
    version composée : la stratégie perd (1 + perte)^w̄ − 1, d'où S = 1 − ((1 + perte)^w̄ − 1) / perte."""
    w = expositions(sigma0, sigma1, int(T), cible, span, delai).mean()
    if perte is None:
        return float(1 - w)
    return float(1 - ((1 + perte) ** w - 1) / perte)


# ---------- Version 2 (NP-43, figée le 21/12/2026 ; décision de Victor) ----------
# Deux mécanismes ont échoué à expliquer le biais de la v1 (Jensen, sur simulé ; rebonds liés à la volatilité, trop
# faibles : resultats/np43_mecanisme.md). La v2 garde le classement de la v1 et corrige seulement son niveau, par
# l'erreur moyenne (prédite − réalisée) mesurée sur les 33 épisodes de l'ENTRAÎNEMENT (pics de 1990–2007, perte du
# buy & hold d'au moins 10 %, 8 marchés). Elle ne sera évaluée qu'une fois, sur la réserve (test final unique) :
# jamais sur 2008–2026.
DELTA_V2 = 0.1121


def part_evitee_predite_v2(sigma0: float, sigma1: float, T: int, cible: float, perte: float) -> float:
    """Loi v2 = loi v1 composée − DELTA_V2."""
    return part_evitee_predite(sigma0, sigma1, T, cible, perte) - DELTA_V2

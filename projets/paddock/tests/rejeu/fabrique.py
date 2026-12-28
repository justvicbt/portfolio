"""Course fictive au résultat connu : 6 pilotes, 40 tours, usure, tendance et perte aux stands fixées."""
import numpy as np
import pandas as pd

from paddock.rejeu.course import Course
from paddock.rejeu.modele import Modele
from paddock.rejeu.moteur import Parametres, Transversaux

N, PENTE_M, PENTE_H, NIVEAU_H, TENDANCE = 40, 0.08, 0.04, 0.5, -0.05
ENTREE, SORTIE, AIR = 3.0, 17.0, 0.4
PILOTES = ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF"]


def course(ecart_grille=6.0, rythmes=None, arrets=None, neutre=None, bruit=0.0, duree_neutre=130.0) -> Course:
    """rythmes : s par tour en plus de 90 ; arrets : tour d'entrée ; neutre : {tour: état} pour tout le plateau.
    L'air sale s'ajoute à moins de 1,5 s de la voiture qui précède sur la ligne."""
    rythmes, arrets = rythmes or [0.0] * 6, arrets or [18 + i for i in range(6)]
    rng, neutre = np.random.default_rng(1), neutre or {}
    T = np.full((N + 1, 6), np.nan)
    gomme, age = np.full((N + 1, 6), None, object), np.full((N + 1, 6), np.nan)
    stands, etat = np.zeros((N + 1, 6), bool), np.full((N + 1, 6), "GREEN", object)
    gene, etat[0] = np.zeros((N + 1, 6), bool), ""
    depart = np.arange(6) * ecart_grille
    for n in range(1, N + 1):
        etat[n] = neutre.get(n, "GREEN")
        for j in range(6):
            vieux = n <= arrets[j]
            gomme[n, j], age[n, j] = ("MEDIUM", n - 1) if vieux else ("HARD", n - arrets[j] - 1)
            stands[n, j] = n in (arrets[j], arrets[j] + 1)
            t0 = depart[j] if n == 1 else T[n - 1, j]
            x = 90 + rythmes[j] + TENDANCE * n + bruit * rng.normal()
            x += PENTE_M * (n - 1) if vieux else NIVEAU_H + PENTE_H * (n - arrets[j] - 1)
            if stands[n, j]:
                x += ENTREE if n == arrets[j] else SORTIE
            elif n > 1:
                devant = [t0 - T[k, i] for k in range(1, n + 1) for i in range(6) if i != j and T[k, i] < t0 - 1e-6]
                gene[n, j] = min(devant, default=np.inf) < 1.5
                x += AIR * gene[n, j]
            T[n, j] = round(t0 + x, 6)
        if n in neutre:          # le plateau se regroupe, dans l'ordre
            ordre = np.argsort(T[n])
            T[n, ordre] = np.nanmin(T[n - 1]) + duree_neutre + np.arange(6)
    duree = np.full_like(T, np.nan)
    duree[2:] = np.diff(T[1:], axis=0)
    propre = ~stands & ~gene & (etat == "GREEN")
    propre[:2] = False
    lignes = [{"circuit": "Test", "session_key": 1, "year": 2025, "total_laps": N, "driver": PILOTES[j], "lap_number": n,
               "stint_number": 1 + int(gomme[n, j] == "HARD"), "compound": gomme[n, j], "tyre_age": age[n, j],
               "lap_time_s": duree[n, j], "fuel_corr_s": duree[n, j], "stint_id": f"{PILOTES[j]}-{gomme[n, j]}"}
              for n, j in zip(*np.nonzero(propre))]
    return Course(1, "Test", 2025, N, PILOTES, T, duree, etat, gomme, age, propre, stands,
                  {d: [(1, "MEDIUM", 0), (arrets[j] + 1, "HARD", 0)] for j, d in enumerate(PILOTES)}, {}, set(PILOTES),
                  pd.DataFrame(lignes))


def modele(rythmes=None) -> Modele:
    """Le modèle exact de la course, avec une petite covariance."""
    m = np.array([0, NIVEAU_H, PENTE_M, PENTE_H, TENDANCE])
    V = np.zeros((5, 5))
    V[1:, 1:] = np.diag([0.1, 0.005, 0.005, 0.002]) ** 2
    return Modele(["MEDIUM", "HARD"], m, V, [1, 2, 3, 4], 0.0,
                  {d: 90 + r for d, r in zip(PILOTES, rythmes or [0.0] * 6)}, np.array([0.01, 0.01]))


def parametres(rythmes=None, duel=(-1.0, 2.0, -5.0, -0.7), tau=0.3) -> Parametres:
    return Parametres(modele(rythmes), np.full(6, ENTREE + SORTIE), ENTREE / (ENTREE + SORTIE),
                      Transversaux(AIR, 0.66, 0.8, tau, np.array(duel, float), np.eye(4) * 1e-4))

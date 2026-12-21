"""NP-20 — E-processus de calibration : fausses alertes et délai de détection, sur simulé et sur l'entraînement.

Aucune donnée de test : mondes simulés, et S&P 500 1990–2007 (entraînement) pour un contrôle descriptif.
  1. monde calibré (volatilité constante au-dessus de la cible, rendements gaussiens) : fausses alertes ;
  2. monde à la frontière (z gaussien de variance exactement M0) : fausses alertes, borne de Ville ;
  3. volatilité sous-estimée de 30 % (l'exposition est calculée avec σ̂ / 1,3) : délai de détection ;
  4. monde GJR ajusté sur l'entraînement du S&P 500 (résidus rééchantillonnés), stratégie réelle : alertes ;
  5. S&P 500 1990–2007 : trajectoire de l'e-processus (descriptif, dans l'échantillon).

    python -m experiences.np20_simulation
"""
import numpy as np
import pandas as pd

from experiences import e21_choc_protection as e21
from experiences.e00_anticipation import DEBUT_TRAIN, FIN_TRAIN
from experiences.e04_reference import appliquer, cible_entrainement, poids_vol
from experiences.e09_replication import charger_marche
from outils.surveillance import M0, SEUIL, e_processus, premiere_alerte, z_carre
from veille.config import RACINE

RAPPORT = RACINE / "resultats" / "np20_surveillance.md"
GRAINE, HORIZON, N = 20261226, 2520, 1000            # 10 ans de séances, 1 000 trajectoires


def strategie_z2(r: np.ndarray, cible: float, sous_estimation: float = 1.0) -> np.ndarray:
    """z² de la stratégie (EWM span 20, position à t + 2) ; l'exposition utilise σ̂ / sous_estimation."""
    s = pd.Series(r)
    vol = np.sqrt(s.pow(2).ewm(span=20).mean() * 252) / sous_estimation
    pos = (cible / vol).clip(upper=1.0).shift(2).fillna(0.0).to_numpy()
    return z_carre(pos, r, cible)[60:]


def taux(alertes: list) -> float:
    return float(np.mean([a is not None for a in alertes]))


def main() -> None:
    rng = np.random.default_rng(GRAINE)
    cible = 0.1268
    lignes = []
    # 1. calibré : vol 20 % constante, au-dessus de la cible (exposition < 1 en permanence)
    al, moy = [], []
    for _ in range(N):
        z2 = strategie_z2(rng.normal(0, 0.20 / np.sqrt(252), HORIZON + 60), cible)
        moy.append(z2.mean()); al.append(premiere_alerte(e_processus(z2)))
    lignes.append(("Calibré (vol 20 % constante, gaussien)", float(np.mean(moy)), taux(al), "—"))
    print(f"  1/5 calibré : E[z²] {np.mean(moy):.3f}, fausses alertes {taux(al):.1%}", flush=True)
    # 2. frontière : z² de moyenne exactement M0
    al = [premiere_alerte(e_processus(M0 * rng.standard_normal(HORIZON) ** 2)) for _ in range(N)]
    lignes.append((f"Frontière (E[z²] = M0 = {M0})", M0, taux(al), "—"))
    print(f"  2/5 frontière : fausses alertes {taux(al):.1%} (borne de Ville 5 %)", flush=True)
    # 3. sous-estimation de 30 %
    al, moy = [], []
    for _ in range(N):
        z2 = strategie_z2(rng.normal(0, 0.20 / np.sqrt(252), HORIZON + 60), cible, sous_estimation=1.3)
        moy.append(z2.mean()); al.append(premiere_alerte(e_processus(z2)))
    d = np.array([a for a in al if a is not None])
    lignes.append(("Volatilité sous-estimée de 30 %", float(np.mean(moy)), taux(al),
                   f"médiane {np.median(d):.0f} séances ; 90 % avant {np.quantile(d, 0.9):.0f}" if len(d) else "jamais"))
    print(f"  3/5 sous-estimation : E[z²] {np.mean(moy):.3f}, détectée {taux(al):.1%}, délai médian "
          f"{np.median(d) if len(d) else float('nan'):.0f} séances", flush=True)
    # 4. monde GJR ajusté sur l'entraînement du S&P 500
    ret = charger_marche("SPX")["ret"].loc[:FIN_TRAIN]
    c_train = cible_entrainement(ret)
    par = e21.ajuster(ret.loc[DEBUT_TRAIN:FIN_TRAIN].to_numpy(), gjr=True)
    sims = e21.simuler(par, HORIZON + 60, 300, rng)
    al, moy = [], []
    for r in sims:
        z2 = strategie_z2(r, c_train)
        moy.append(z2.mean()); al.append(premiere_alerte(e_processus(z2)))
    lignes.append(("Monde GJR (entraînement du S&P 500, 300 trajectoires)", float(np.mean(moy)), taux(al), "—"))
    print(f"  4/5 GJR : E[z²] {np.mean(moy):.3f}, alertes {taux(al):.1%}", flush=True)
    # 5. entraînement réel (descriptif)
    r = ret.loc[DEBUT_TRAIN:FIN_TRAIN]
    pos = appliquer(poids_vol(ret, c_train), r)
    e = e_processus(z_carre(pos, r.values, c_train)[50:])
    idx = r.index[50:]
    a = premiere_alerte(e)
    print(f"  5/5 S&P 500 1990–2007 : E max {e.max():.2f} le {idx[e.argmax()].date()} ; alerte : "
          f"{idx[a].date() if a is not None else 'aucune'}", flush=True)
    t = pd.DataFrame(lignes, columns=["monde", "E[z²]", "part avec alerte (10 ans)", "délai de détection"])
    print(t.round(3).to_string(index=False))
    RAPPORT.write_text(f"""# NP-20 — Surveillance de la calibration par e-processus (simulé et entraînement)

*`python -m experiences.np20_simulation` · outil : `outils/surveillance.py` (M0 = {M0}, seuil {SEUIL:.0f}, figés sur
l'entraînement) · aucune donnée de test.*

## Principe
z_t = w_t·r_t / (σ*/√252). On parie chaque jour contre H0 : E[z_t²] ≤ M0. Sous H0, la probabilité d'atteindre un jour
E_t ≥ 20 est au plus de 5 % (inégalité de Ville), quel que soit l'horizon.

## Choix de M0 = 1,3 (sur l'entraînement)
Même calibré, E[z²] dépasse 1 : 1,10 avec une volatilité constante (bruit de l'estimateur, Jensen) ; sur le S&P 500
1990–2007, la moyenne annuelle va de 0,40 (1995) à 1,27 (1997). Avec M0 = 1 (proposition du dossier), l'alerte
sonnerait dans des années simplement agitées.

## Résultats (10 ans de séances par trajectoire)
| Monde | E[z²] | Part des trajectoires avec alerte | Délai de détection |
|---|---|---|---|
""" + "\n".join(f"| {m} | {z:.2f} | {p:.1%} | {dl} |" for m, z, p, dl in lignes) + f"""

S&P 500 1990–2007 (descriptif, dans l'échantillon) : e-valeur maximale {e.max():.2f} le {idx[e.argmax()].date()} ;
alerte : {idx[a].date() if a is not None else 'aucune'}.
""", encoding="utf-8")


if __name__ == "__main__":
    main()

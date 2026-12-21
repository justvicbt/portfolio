# NP-20 — Surveillance de la calibration par e-processus (simulé et entraînement)

*`python -m experiences.np20_simulation` · outil : `outils/surveillance.py` (M0 = 1.3, seuil 20, figés sur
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
| Calibré (vol 20 % constante, gaussien) | 1.10 | 0.0% | — |
| Frontière (E[z²] = M0 = 1.3) | 1.30 | 3.0% | — |
| Volatilité sous-estimée de 30 % | 1.80 | 100.0% | médiane 142 séances ; 90 % avant 212 |
| Monde GJR (entraînement du S&P 500, 300 trajectoires) | 0.87 | 0.0% | — |

S&P 500 1990–2007 (descriptif, dans l'échantillon) : e-valeur maximale 0.83 le 1990-03-14 ;
alerte : aucune.

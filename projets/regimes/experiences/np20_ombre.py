"""NP-20 — E-processus de calibration en OMBRE sur le forward E11 : lecture seule du journal et des clôtures d'E11,
rien n'est modifié (E11 n'est pas touché avant sa 40e séance). Écrit resultats/np20_ombre.md.

    python -m experiences.np20_ombre
"""
import pandas as pd

from experiences.e11_forward import CIBLE, JOURNAL, poids_forward, portefeuille
from experiences.e39_scenarios import DEMARRAGE_E11, historique
from outils.surveillance import M0, SEUIL, e_processus, z_carre
from veille.config import RACINE

RAPPORT = RACINE / "resultats" / "np20_ombre.md"


def main() -> None:
    journal = pd.read_csv(JOURNAL, parse_dates=["date"])
    close = historique()
    pf = portefeuille(poids_forward(close), close, DEMARRAGE_E11).iloc[1:]      # séances après le démarrage
    ret = close.pct_change().reindex(pf.index)
    e = e_processus(z_carre(pf["position"].to_numpy(), ret.to_numpy(), CIBLE)) if len(pf) else []
    derniere = f"{e[-1]:.2f}" if len(e) else "1,00 (aucune séance de rendement encore)"
    RAPPORT.write_text(f"""# NP-20 — E-processus de calibration en ombre sur E11

*Mis à jour le {pd.Timestamp.now():%d/%m/%Y %H:%M} par `python -m experiences.np20_ombre` ; lecture seule du journal
d'E11 ({len(journal)} séance(s) journalisée(s)) et de son dernier téléchargement. M0 = {M0}, seuil {SEUIL:.0f}.*

- Séances de rendement depuis le démarrage (18/12/2026) : {len(pf)}
- **E-valeur actuelle : {derniere}** ; alerte si elle atteint {SEUIL:.0f}.
- Rappel (simulation) : une sous-estimation de 30 % de la volatilité est détectée en 142 séances en médiane ; sur
  les 40 séances d'E11, une absence d'alerte est nécessaire mais ne prouve pas que le modèle est bien calibré.
""", encoding="utf-8")
    print(RAPPORT.read_text())


if __name__ == "__main__":
    main()

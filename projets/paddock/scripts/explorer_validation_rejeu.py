"""Calculs faits après avoir vu les résultats de la validation du rejeu : ils éclairent, ils ne prouvent rien.

    python scripts/explorer_validation_rejeu.py

Rien ici n'était prévu dans docs/rejeu/protocole.md et le verdict n'en dépend pas. Tout part du fichier cas par cas
versionné : la validation n'est pas relancée.
"""
import pandas as pd

from paddock.rejeu.calibration import RESULTATS
from paddock.rejeu.validation import VERDICT, Bootstrap, _a_l_horizon

REPARATION_S = 500           # erreur qu'aucun changement de pneus n'explique : Stroll à Melbourne, Albon à Barcelone


def ligne(nom: str, v: tuple[float, float, float]) -> None:
    print(f"  {nom:62s} {v[0]:7.2f}  [{v[1]:.2f} ; {v[2]:.2f}]")


def main() -> None:
    d = _a_l_horizon(pd.read_csv(RESULTATS / "validation_cas.csv"), VERDICT)
    neutralise = d[f"neutralisation_{VERDICT}"].astype(bool)
    dehors = d["dedans"] == 0
    print(f"{len(d)} cas à {VERDICT} tours, {dehors.sum()} hors de l'intervalle, dont {(dehors & neutralise).sum()} parmi les "
          f"{neutralise.sum()} cas neutralisés")
    reel = d[f"temps_reel_{VERDICT}"]
    ligne("part arrivée plus tôt que l'intervalle", Bootstrap(d["course"]).moyenne(reel < d[f"bas_{VERDICT}"]))
    ligne("part arrivée plus tard que l'intervalle", Bootstrap(d["course"]).moyenne(reel > d[f"haut_{VERDICT}"]))
    print("Dosage : pente du gain observé sur le gain annoncé")
    for nom, g in (("tous les cas (protocole)", d), ("sans les deux réparations", d[d["e_moteur"].abs() < REPARATION_S]),
                   ("sans neutralisation", d[~neutralise])):
        b = Bootstrap(g["course"])
        ligne(f"{nom}, {len(g)} cas", b.pente(g["annonce"], g["observe"]))
        ligne("    gain annoncé moins gain observé (s)", b.moyenne(g["annonce"] - g["observe"]))
    print("Part des places exactes")
    for nom in ("moteur", "repere1", "repere2"):
        g = d.dropna(subset=[f"p_{nom}"])
        ligne(nom, Bootstrap(g["course"]).moyenne(g[f"p_{nom}"] == 0))


if __name__ == "__main__":
    main()

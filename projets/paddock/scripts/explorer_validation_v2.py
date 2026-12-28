"""Compléments de la validation de la version 2 : résultats sans Spa 2023 et couverture par course.

    python scripts/explorer_validation_v2.py

Prévus dans docs/rejeu/protocole_v2.md, sans verdict. Tout part du fichier cas par cas versionné : la validation n'est
pas relancée.
"""
import pandas as pd

from paddock.rejeu.calibration import RESULTATS
from paddock.rejeu.validation import VERDICT, _a_l_horizon
from paddock.rejeu.validation_v2 import comparer, vue


def sans_spa(cas: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Les tableaux du protocole sans les cas de Spa 2023, et sans aucune décision."""
    t = comparer(cas[~((cas["circuit"] == "Spa-Francorchamps") & (cas["annee"] == 2023))])
    return {"conditions": t["verdict"].drop(columns="resultat"), "choix": t["choix"].drop(columns="version_du_site"),
            "dosage": t["dosage"], "situations": t["situations"]}


def par_course(cas: pd.DataFrame) -> pd.DataFrame:
    """Couverture de chaque course, avec le sens des cas manqués ; la plus basse d'abord."""
    lignes = []
    for version in (1, 2):
        d = _a_l_horizon(vue(cas, version), VERDICT)
        reel = d[f"temps_reel_{VERDICT}"]
        d = d.assign(plus_tot=reel < d[f"bas_{VERDICT}"], plus_tard=reel > d[f"haut_{VERDICT}"], erreur=d["e_moteur"].abs())
        lignes.append(d.groupby(["course", "niveau"], as_index=False).agg(
            cas=("dedans", "size"), couverture=("dedans", "mean"), arrives_plus_tot=("plus_tot", "sum"),
            arrives_plus_tard=("plus_tard", "sum"), erreur_moyenne_s=("erreur", "mean"),
            biais_median_s=("e_moteur", "median")).assign(version=version))
    return pd.concat(lignes).sort_values(["version", "couverture", "cas"], ascending=[False, True, False])


def main() -> None:
    cas = pd.read_csv(RESULTATS / "v2_validation_cas.csv")
    tables = {f"sans_spa_{nom}": t for nom, t in sans_spa(cas).items()} | {"courses": par_course(cas)}
    for nom, t in tables.items():
        t.to_csv(RESULTATS / f"v2_validation_{nom}.csv", index=False, float_format="%.4g")
        print(nom, t.round(3).to_string(index=False), sep="\n", end="\n\n")


if __name__ == "__main__":
    main()

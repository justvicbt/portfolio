"""MDE a posteriori des décisions d'E04, E09 et E10 (revue critique FAI-01) — EXPLORATOIRE.

Ne recalcule rien sur les données de test : lit seulement les IC déjà publiés et en déduit l'effet minimal
qu'il aurait fallu pour être détecté à 80 % de puissance (`outils.puissance.mde_depuis_ic`).

    python -m experiences.mde_a_posteriori
"""
import pandas as pd

from experiences.e00_anticipation import SORTIE
from outils.puissance import mde_depuis_ic

DECISIONS = (   # (expérience, variante, référence) : les comparaisons qui ont décidé
    ("E04", "4 · JM D+1", "3 · Ciblage de volatilité"),
    ("E04", "3 · Ciblage de volatilité", "0 · Buy & hold"),
    ("E09", "4 · JM D+1", "3 · Ciblage de volatilité"),
    ("E09", "3 · Ciblage de volatilité", "0 · Buy & hold"),
    ("E10", "7 · JM × ciblage de volatilité", "3 · Ciblage de volatilité"),
)


def tableau() -> pd.DataFrame:
    sources = {"E04": pd.read_csv(SORTIE / "e04_ecarts.csv").assign(marche="NDX"),
               "E09": pd.read_csv(SORTIE / "e09_ecarts.csv"),
               "E10": pd.read_csv(SORTIE / "e10_ecarts.csv")}
    lignes = []
    for exp, var, ref in DECISIONS:
        d = sources[exp].query("variante == @var and reference == @ref and cout_pb == 10")
        for l in d.itertuples():
            ldd, lsh = l.dd_ic_haut - l.dd_ic_bas, l.sh_ic_haut_20 - l.sh_ic_bas_20
            lignes.append({"experience": exp, "marche": l.marche, "comparaison": f"{var} − {ref}",
                           "ecart_dd_pt": 100 * l.ecart_dd, "largeur_ic_dd_pt": 100 * ldd,
                           "mde_dd_pt": 100 * mde_depuis_ic(ldd), "ecart_sharpe": l.ecart_sharpe,
                           "largeur_ic_sharpe": lsh, "mde_sharpe": mde_depuis_ic(lsh)})
    return pd.DataFrame(lignes)


def main() -> None:
    t = tableau()
    t.to_csv(SORTIE / "mde_a_posteriori.csv", index=False)
    lignes = ["| Exp. | Marché | Comparaison | Écart de drawdown | MDE drawdown | Écart de Sharpe | MDE Sharpe |",
              "|---|---|---|---|---|---|---|"]
    for l in t.itertuples():
        lignes.append(f"| {l.experience} | {l.marche} | {l.comparaison} | {l.ecart_dd_pt:+.1f} pt | {l.mde_dd_pt:.1f} pt "
                      f"| {l.ecart_sharpe:+.2f} | {l.mde_sharpe:.2f} |")
    g = t.groupby("comparaison", sort=False)
    resume = ["| Comparaison | MDE drawdown | MDE Sharpe |", "|---|---|---|"] + [
        f"| {c} | {d.mde_dd_pt.min():.0f} à {d.mde_dd_pt.max():.0f} pt | {d.mde_sharpe.min():.2f} à {d.mde_sharpe.max():.2f} |"
        for c, d in g]
    (SORTIE / "mde_a_posteriori.md").write_text(f"""# Effet minimal détectable a posteriori (E04, E09, E10) — exploratoire

Produit par `python -m experiences.mde_a_posteriori` (revue critique du 19/12/2026, FAI-01). **Rien n'est recalculé
sur les données de test** : le MDE est déduit de la largeur des IC à 95 % déjà publiés (erreur type ≈ largeur / 3,92,
MDE ≈ 2,8 erreurs types pour 80 % de puissance). C'est une approximation normale, et l'IC du drawdown (blocs de
250 jours) est lui-même indicatif. 10 pb, blocs de 20 jours pour le Sharpe.

**Lecture** : une comparaison ne pouvait conclure que si l'écart réel dépassait à peu près le MDE. Quand l'écart
observé est bien plus petit que le MDE, « réfutée » veut dire **absence de preuve**, pas absence d'effet.

{chr(10).join(lignes)}

**Fourchettes par comparaison** (min / max sur les marchés) :

{chr(10).join(resume)}
""", encoding="utf-8")
    print(t.round(2).to_string(index=False))


if __name__ == "__main__":
    main()

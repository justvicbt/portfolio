"""Dépendance entre les 8 marchés, mesurée correctement malgré les heures de clôture (revue n°2, FAI-14).

    python -m experiences.dependance_marches

EXPLORATOIRE, aucun essai compté : rendements d'indices déjà vus (1990–2026), aucune stratégie. Le Nikkei et le
Hang Seng ferment avant l'ouverture de New York : un choc américain du jour t n'y apparaît qu'en t+1, et la
corrélation du même jour est biaisée vers le bas (cotations non synchrones : Scholes et Williams 1977,
Lo et MacKinlay 1990, Burns, Engle et Mezrich 1998). Trois mesures :
  - quotidienne (même date) ;
  - corrigée des retards d'un jour : corrélation de long terme, matrice Γ0 + Γ1 + Γ1ᵀ (esprit de la correction
    par moyenne mobile d'ordre 1 de Burns-Engle-Mezrich, sans en reprendre l'estimation exacte) ;
  - sur 2 jours glissants, et hebdomadaire (vendredi à vendredi).
Puis le nombre effectif de marchés n_eff = n / (1 + (n − 1) ρ̄).
"""
import numpy as np
import pandas as pd

from experiences.e00_anticipation import SORTIE
from experiences.e09_replication import charger_marche

MARCHES = ("NDX", "SPX", "DAX", "N225", "FTSE", "HSI", "TSX", "SMI")
PERIODES = {"1990–2026": ("1990-01-01", "2026-12-16"), "entraînement 1990–2007": ("1990-01-01", "2007-12-31"),
            "test 2008–2026": ("2008-01-01", "2026-12-16")}


def closes(marches=MARCHES) -> dict[str, pd.Series]:
    return {m: charger_marche(m)["close"] for m in marches}


def rendements_quotidiens(c: dict[str, pd.Series], debut: str, fin: str) -> pd.DataFrame:
    """Rendements du même jour, sur les dates où tous les marchés ont coté."""
    r = pd.concat({m: s.loc[debut:fin].pct_change() for m, s in c.items()}, axis=1)
    return r.dropna()


def rendements_hebdo(c: dict[str, pd.Series], debut: str, fin: str) -> pd.DataFrame:
    """Vendredi à vendredi, sur la dernière clôture de chaque semaine pour chaque marché."""
    r = pd.concat({m: s.loc[debut:fin].resample("W-FRI").last().pct_change() for m, s in c.items()}, axis=1)
    return r.dropna()


def correlation_long_terme(r: pd.DataFrame) -> pd.DataFrame:
    """Corrélation tirée de la covariance de long terme avec un retard : Γ0 + Γ1 + Γ1ᵀ."""
    x = r.values - r.values.mean(axis=0)
    g0 = x.T @ x / len(x)
    g1 = x[1:].T @ x[:-1] / len(x)           # cov(r_t, r_{t-1})
    lr = g0 + g1 + g1.T
    d = np.sqrt(np.diag(lr))
    return pd.DataFrame(lr / np.outer(d, d), index=r.columns, columns=r.columns)


def moyenne_hors_diagonale(m: pd.DataFrame) -> float:
    v = m.values
    return float(v[np.triu_indices(len(v), 1)].mean())


def n_effectif(n: int, rho: float) -> float:
    return n / (1 + (n - 1) * rho)


def mesures(c: dict[str, pd.Series], debut: str, fin: str) -> dict[str, pd.DataFrame]:
    q = rendements_quotidiens(c, debut, fin)
    return {"quotidienne": q.corr(), "corrigée des retards (1 j)": correlation_long_terme(q),
            "2 jours glissants": q.rolling(2).sum().dropna().corr(), "hebdomadaire": rendements_hebdo(c, debut, fin).corr()}


def main() -> None:
    c = closes()
    lignes, matrices = [], {}
    for k, (nom, (debut, fin)) in enumerate(PERIODES.items(), 1):
        for mesure, m in mesures(c, debut, fin).items():
            rho = moyenne_hors_diagonale(m)
            lignes.append({"periode": nom, "mesure": mesure, "rho_moyen": rho, "n_eff": n_effectif(len(MARCHES), rho)})
            matrices[(nom, mesure)] = m
        print(f"{k}/{len(PERIODES)} périodes faites ({nom})", flush=True)
    t = pd.DataFrame(lignes)
    t.to_csv(SORTIE / "dependance_marches.csv", index=False)
    hebdo = matrices[("test 2008–2026", "hebdomadaire")].round(2)
    quot = matrices[("test 2008–2026", "quotidienne")].round(2)
    tab = ["| Période | Mesure | ρ moyen | n_eff (8 marchés) |", "|---|---|---|---|"]
    tab += [f"| {l.periode} | {l.mesure} | {l.rho_moyen:.2f} | {l.n_eff:.2f} |" for l in t.itertuples()]
    def md(m):
        return "\n".join(["| | " + " | ".join(m.columns) + " |", "|---" * (len(m.columns) + 1) + "|"]
                         + [f"| {i} | " + " | ".join(f"{v:.2f}" for v in m.loc[i]) + " |" for i in m.index])
    (SORTIE / "dependance_marches.md").write_text(f"""# Dépendance entre les 8 marchés (exploratoire, FAI-14)

Produit par `python -m experiences.dependance_marches`. **Exploratoire, aucun essai compté** : rendements d'indices
(prix, Yahoo), aucune stratégie. Le Nikkei et le Hang Seng ferment avant New York : la corrélation du même jour sous-estime
la dépendance (cotations non synchrones). La correction « 1 j » utilise la covariance de long terme Γ0 + Γ1 + Γ1ᵀ ;
elle suit l'idée de Burns, Engle et Mezrich (1998) sans en reprendre l'estimation exacte.

{chr(10).join(tab)}

**Corrélations hebdomadaires, test 2008–2026** :

{md(hebdo)}

**Corrélations du même jour, test 2008–2026 (pour comparaison)** :

{md(quot)}
""", encoding="utf-8")
    print(t.round(3).to_string(index=False))


if __name__ == "__main__":
    main()

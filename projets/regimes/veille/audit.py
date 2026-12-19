"""Audit statique des dépôts : chercher les failles classiques des backtests dans le code.

    python -m veille.audit [N]        (N = nombre de dépôts audités, défaut 60)

Sélection : tous les dépôts du thème détecteur qui parlent de marchés (description, sujets
ou nom), complétés par les plus étoilés des thèmes stratégies et validation. Les bibliothèques de la liste de référence
(hmmlearn, statsmodels...) ne sont pas auditées : ce sont des outils, pas des backtests.

Chaque règle est un SOUPÇON, pas une preuve : une expression régulière ne comprend pas le code.
Les soupçons forts sont vérifiés à la main (resultats/veille/audit_verifie.md).

Écrit resultats/veille/audit.csv (un dépôt par ligne, une colonne par règle) et audit.md.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

from .config import RACINE, RESULTATS

CLONES = RACINE / "data" / "repos"
MOTS_MARCHE = ("trading", "market", "stock", "crypto", "bitcoin", "finance", "financial", "portfolio",
               "backtest", "price", "forex", "futures", "equity", "quant", "invest", "asset")

# (code, gravité, description, motif qui déclenche, motif qui innocente au niveau du dépôt)
REGLES = [
    ("lissage_statsmodels", "forte",
     "Probabilités de régime lissées (utilisent toute la série, donc le futur)",
     r"smoothed_marginal_probabilities", None),
    ("hmm_predict_global", "forte",
     "HMM ajusté puis décodé (Viterbi/predict) sur la même série complète, sans boucle glissante",
     r"(GaussianHMM|GMMHMM|hmm\.\w+HMM)\b", r"(expanding|walk.?forward|rolling_?window|for\s+\w+\s+in\s+range\([^)]*len\()"),
    ("split_aleatoire", "forte",
     "train_test_split sans shuffle=False sur une série temporelle",
     r"train_test_split\((?![^)]*shuffle\s*=\s*False)", None),
    ("cluster_global", "moyenne",
     "Clustering (KMeans/GMM) ajusté sur tout l'historique puis utilisé comme signal",
     r"(KMeans|GaussianMixture)\(", r"(expanding|walk.?forward|rolling_?window)"),
    ("normalisation_globale", "moyenne",
     "Normalisation (scaler) ajustée sur tout l'échantillon",
     r"(StandardScaler|MinMaxScaler|RobustScaler)\(\)\s*\.fit_transform\(", None),
    ("decalage_negatif", "a_verifier",
     "shift(-k) : donnée future (légitime pour une cible, fuite si c'est une variable)",
     r"\.shift\(\s*-\s*\d", None),
    ("remplissage_arriere", "moyenne",
     "bfill : remplit le passé avec une valeur future",
     r"(bfill|backfill|method\s*=\s*['\"]b)", None),
    ("constituants_actuels", "moyenne",
     "Liste actuelle des constituants d'indice (biais du survivant)",
     r"List_of_S%26P_500_companies|sp500_tickers|get_sp500", None),
]

COUTS = r"(commission|slippage|transaction[_ ]?cost|fees?\b|trading[_ ]?cost|cost_bps|\bbps\b)"
TESTS = r"(^|/)(tests?/|test_\w+\.py$|\w+_test\.py$)"


def selection(n: int) -> pd.DataFrame:
    df = pd.read_csv(RESULTATS / "repos.csv").fillna("")
    texte = (df["depot"] + " " + df["description"] + " " + df["sujets"]).str.lower()
    marche = texte.map(lambda t: any(m in t for m in MOTS_MARCHE))
    cible = df["themes"].str.contains("detecteur|strategies|validation") & ~df["themes"].str.contains("reference")
    ok = df[marche & cible & ~df["archive"].astype(bool) & df["langage"].isin(["Python", "Jupyter Notebook", ""])]
    ok = ok.sort_values("etoiles", ascending=False)
    # Tous les dépôts « détecteur » (le cœur du projet), puis les plus étoilés des autres thèmes.
    detecteur = ok[ok["themes"].str.contains("detecteur")]
    autres = ok[~ok.index.isin(detecteur.index)].head(max(0, n - len(detecteur)))
    return pd.concat([detecteur, autres])


def cloner(depot: str) -> Path | None:
    dest = CLONES / depot.replace("/", "__")
    if (dest / ".git").exists():
        return dest
    CLONES.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:limit=5m",
                        f"https://github.com/{depot}", str(dest)],
                       capture_output=True, text=True, timeout=300)
    return dest if r.returncode == 0 else None


def code_de(chemin: Path) -> str:
    if chemin.suffix == ".ipynb":
        try:
            nb = json.loads(chemin.read_text(encoding="utf-8", errors="ignore"))
        except json.JSONDecodeError:
            return ""
        return "\n".join("".join(c.get("source", "")) for c in nb.get("cells", [])
                         if c.get("cell_type") == "code")
    return chemin.read_text(encoding="utf-8", errors="ignore")


def auditer(dossier: Path) -> dict:
    fichiers = [p for p in dossier.rglob("*") if p.suffix in (".py", ".ipynb") and ".git" not in p.parts
                and p.stat().st_size < 3_000_000]
    codes = {str(p.relative_to(dossier)): code_de(p) for p in fichiers}
    tout = "\n".join(codes.values())
    res = {"fichiers_code": len(codes), "lignes": tout.count("\n"),
           "tests": any(re.search(TESTS, f) for f in codes),
           "couts_modelises": bool(re.search(COUTS, tout, re.I)),
           "ci": (dossier / ".github" / "workflows").exists()}
    for code, _, _, motif, innocent in REGLES:
        touches = [f for f, c in codes.items() if re.search(motif, c)]
        if innocent and re.search(innocent, tout, re.I):
            touches = []
        res[code] = len(touches)
        res[f"{code}_fichiers"] = ";".join(touches[:5])
    return res


def ecrire_md(df: pd.DataFrame) -> None:
    regles = [r[0] for r in REGLES]
    n = len(df)
    lignes = ["# Audit statique des dépôts", "",
              f"{n} dépôts audités (clone + lecture des fichiers .py et .ipynb). Chaque règle est un "
              "soupçon trouvé par expression régulière ; les cas forts sont relus à la main dans "
              "`audit_verifie.md`.", "",
              "## Fréquence de chaque soupçon", "",
              "| Règle | Gravité | Ce que ça veut dire | Dépôts touchés |", "|---|---|---|---|"]
    for code, grav, desc, _, _ in REGLES:
        k = int((df[code] > 0).sum())
        lignes.append(f"| `{code}` | {grav} | {desc} | {k} / {n} ({k / n:.0%}) |")
    for code, desc in (("couts_modelises", "Coûts de transaction absents du code"),
                       ("tests", "Aucun test automatisé"), ("ci", "Aucune intégration continue")):
        k = int((~df[code]).sum())
        lignes.append(f"| `sans_{code}` | — | {desc} | {k} / {n} ({k / n:.0%}) |")
    lignes += ["", "## Détail par dépôt", "",
               "| Dépôt | Étoiles | Fichiers | Coûts | Tests | Soupçons |", "|---|---|---|---|---|---|"]
    for r in df.to_dict("records"):
        soup = ", ".join(f"{c} ({r[c]})" for c in regles if r[c] > 0) or "—"
        lignes.append(f"| [{r['depot']}](https://github.com/{r['depot']}) | {r['etoiles']} | "
                      f"{r['fichiers_code']} | {'oui' if r['couts_modelises'] else 'non'} | "
                      f"{'oui' if r['tests'] else 'non'} | {soup} |")
    (RESULTATS / "audit.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    lignes = []
    for r in selection(n).to_dict("records"):
        dossier = cloner(r["depot"])
        if not dossier:
            print(f"échec du clone : {r['depot']}")
            continue
        a = auditer(dossier)
        if a["fichiers_code"] == 0:
            continue
        lignes.append({"depot": r["depot"], "etoiles": r["etoiles"], "themes": r["themes"], **a})
        print(f"{r['depot']:60} {a['fichiers_code']:4} fichiers")
    df = pd.DataFrame(lignes)
    df.to_csv(RESULTATS / "audit.csv", index=False)
    ecrire_md(df)
    print(f"\n{len(df)} dépôts audités -> {RESULTATS / 'audit.md'}")


if __name__ == "__main__":
    main()

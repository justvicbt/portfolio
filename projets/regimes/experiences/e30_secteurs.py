"""E30, préparation : 49 secteurs américains de Kenneth French, chargeur gardé et deux filtres sur 1990–2007 (NP-56,
H67 v2). Règles et seuils écrits avant le téléchargement : docs/e30_preparation.md. 0 essai.

Le fichier commence en 1926 et recouvre la réserve 1926–1984 : la date est filtrée AVANT toute conversion d'un
rendement. L'après-2007 est refusé tant que l'étape A d'E30 n'est pas passée ET que Victor n'a pas validé l'étape B
(docs/protocoles/E30_vitesse_secteurs.md). Redistribution interdite par le site :
le zip reste dans data/ (non versionné), aucune série n'est écrite dans le dépôt.

    python -m experiences.e30_secteurs telecharger    # zip, empreinte, structure
    python -m experiences.e30_secteurs preliminaire   # filtres a) et b), entraînement seulement
"""
import hashlib
import io
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from scipy.stats import spearmanr

from experiences.dependance_marches import moyenne_hors_diagonale, n_effectif
from experiences.e00_anticipation import FIN_TRAIN, SORTIE
from experiences.e04_reference import FENETRE_VOL, volatilite_ewm
from experiences.e12_placebo_vol import rendements_nets
from outils.puissance import indices_bootstrap
from outils.risque import cdar
from veille.config import RACINE

URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/49_Industry_Portfolios_daily_CSV.zip"
DOSSIER = RACINE / "data" / "secteurs"
RAPPORT = RACINE / "resultats" / "donnees" / "secteurs_french.md"
DEBUT, FIN = pd.Timestamp("1990-01-01"), pd.Timestamp(FIN_TRAIN)
COUPURE = "1998-12-31"                                 # première moitié : levier et σ* ; seconde : valeur du timing
SEUIL_STABILITE, N_BOOT, BLOC, GRAINE = 0.5, 1000, 60, 20270201
MANQUANTS = (-99.99, -999.0)
MIN_EPISODES = 30                                      # protocole E30 : en dessous, étape non testable, donc non passée


# ---------- Chargeur gardé ----------

def statut_valide(etape: str) -> bool:
    """Vrai si la ligne de statut de CETTE étape porte la validation datée de Victor. Ligne entière exigée : une phrase du
    protocole qui cite le statut ne déverrouille rien."""
    p = RACINE / "docs" / "protocoles" / "E30_vitesse_secteurs.md"
    return p.exists() and bool(re.search(rf"^- \*\*Statut de l'étape {etape} : validé par Victor le \d\d/\d\d/\d{{4}}\.\*\*$", p.read_text(), re.M))


def passe(v) -> bool:
    """Règle commune aux deux étapes : assez d'épisodes, et ρ au-dessus du 95e centile des DEUX nuls."""
    return bool(v["episodes"] >= MIN_EPISODES and v["rho"] > v["garch_q95"] and v["rho"] > v["gjr_q95"])


def apres_2007_autorise() -> bool:
    """Étape A passée (recalculé depuis les chiffres de son verdict) ET étape B validée à part."""
    v = RACINE / "resultats" / "experiences" / "e30_a_verdict.csv"
    return v.exists() and passe(pd.read_csv(v).iloc[0]) and statut_valide("B")


def lire(texte: str, debut: pd.Timestamp = DEBUT, fin: pd.Timestamp = FIN) -> pd.DataFrame:
    """Rendements quotidiens (fractions) du tableau pondéré par la capitalisation, entre `debut` et `fin`."""
    debut, fin = pd.Timestamp(debut), pd.Timestamp(fin)
    if debut < DEBUT:
        raise ValueError("Refus : avant 1990, le fichier recouvre la réserve du test final.")
    if fin > FIN and not apres_2007_autorise():
        raise ValueError("Refus : l'après-2007 demande l'étape A d'E30 passée et l'étape B validée par Victor.")
    lignes = texte.splitlines()
    titres = [i for i, l in enumerate(lignes) if "value weighted returns" in l.lower()]
    if len(titres) != 1:
        raise ValueError(f"{len(titres)} tableau(x) pondéré(s) par la capitalisation, un seul attendu.")
    i = next(k for k in range(titres[0] + 1, len(lignes)) if lignes[k].strip())
    noms, bas, haut = [c.strip() for c in lignes[i].split(",")[1:]], f"{debut:%Y%m%d}", f"{fin:%Y%m%d}"
    dates, valeurs = [], []
    for l in lignes[i + 1:]:
        d = l.split(",", 1)[0].strip()
        if len(d) != 8 or not d.isdigit():
            break                                      # fin du tableau : le suivant n'est pas lu
        if bas <= d <= haut:                           # date comparée en texte, AVANT toute conversion
            dates.append(d)
            valeurs.append([float(c) for c in l.split(",")[1:]])
    r = pd.DataFrame(valeurs, index=pd.to_datetime(dates, format="%Y%m%d"), columns=noms)
    if r.empty or not r.index.is_monotonic_increasing or not r.index.is_unique:
        raise ValueError("Tableau vide, dates en désordre ou en double.")
    return r.mask(r.isin(MANQUANTS)) / 100


def texte_du_zip(octets: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(octets)) as z:
        nom, = z.namelist()
        return z.read(nom).decode("latin-1")


def charger(debut: pd.Timestamp = DEBUT, fin: pd.Timestamp = FIN) -> pd.DataFrame:
    zips = sorted(DOSSIER.glob("*.zip"))
    if len(zips) != 1:
        raise FileNotFoundError(f"{len(zips)} zip dans {DOSSIER}, un seul attendu.")
    return lire(texte_du_zip(zips[0].read_bytes()), debut, fin)


def univers(r: pd.DataFrame) -> list[str]:
    """Règle fixée d'avance : secteurs sans aucune valeur manquante sur 1990–2007."""
    return list(r.columns[r.loc[DEBUT:FIN].notna().all()])


# ---------- Mesures (matrices jours × secteurs) ----------

def levier(r: np.ndarray, h: int = FENETRE_VOL) -> np.ndarray:
    """L = −corr(r_t ; log(variance de t+1..t+h / variance de t−h..t−1)). Positif : la volatilité monte après une baisse."""
    c = np.vstack([np.zeros(r.shape[1]), np.cumsum(r ** 2, axis=0)])
    t = np.arange(h, len(r) - h)
    y = np.log((c[t + h + 1] - c[t + 1]) / (c[t] - c[t - h]))
    x, y = r[t] - r[t].mean(0), y - y.mean(0)
    return -(x * y).sum(0) / np.sqrt((x ** 2).sum(0) * (y ** 2).sum(0))


def valeur_timing(r: pd.DataFrame, cible: pd.Series, debut: pd.Timestamp) -> np.ndarray:
    """CDaR du ciblage (t + 2, 10 pb) − CDaR de l'exposition constante de même moyenne, à partir de `debut`."""
    pos = (cible / volatilite_ewm(r)).clip(upper=1.0).shift(2).fillna(0.0)
    f = r.index >= debut
    p, x, net = pos.to_numpy().T, r.to_numpy().T, rendements_nets(pos.to_numpy().T, r.to_numpy().T)
    return cdar(net[:, f]) - cdar(p[:, f].mean(1, keepdims=True) * x[:, f])      # position déjà ouverte avant `debut`


def rho(a: np.ndarray, b: np.ndarray) -> float:
    return float(spearmanr(a, b).statistic)


def decision(a: float, b: float) -> str:
    raisons = [m for m, echec in ((f"a) {a:.2f} < {SEUIL_STABILITE}", not a >= SEUIL_STABILITE), (f"b) {b:.2f} de mauvais signe", not b > 0))
               if echec]
    return "H67 v2 abandonnée sans essai : " + " ; ".join(raisons) if raisons else "H67 v2 passe les deux filtres (ce n'est pas une preuve)"


def preliminaire(r: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Filtres a) et b) et leurs IC descriptifs. `r` : univers retenu, 1990–2007."""
    un, deux = r.loc[:COUPURE], r.loc[pd.Timestamp(COUPURE) + pd.Timedelta(days=1):]
    cible = volatilite_ewm(un).median()
    l1, l2, v = levier(un.to_numpy()), levier(deux.to_numpy()), valeur_timing(r, cible, deux.index[0])
    rng, reps = np.random.default_rng(GRAINE), []
    i1, i2 = (indices_bootstrap(len(x), BLOC, N_BOOT, rng) for x in (un, deux))
    for a, b in zip(i1, i2):                           # mêmes jours pour tous les secteurs : chocs communs gardés
        x1, x2 = un.to_numpy()[a], deux.to_numpy()[b]
        y1 = levier(x1)
        reps.append((rho(y1, levier(x2)), rho(y1, valeur_timing(pd.DataFrame(x2, columns=r.columns), cible, 0))))
    q = np.quantile(reps, [0.025, 0.5, 0.975], axis=0)
    c = moyenne_hors_diagonale(r.corr())
    a, b = rho(l1, l2), rho(l1, v)
    return (pd.DataFrame({"secteur": r.columns, "levier_1990_1998": l1, "levier_1999_2007": l2, "valeur_timing_1999_2007": v}),
            {"secteurs": r.shape[1], "a_stabilite": a, "a_ic_bas": q[0, 0], "a_mediane_bootstrap": q[1, 0], "a_ic_haut": q[2, 0],
             "b_annonce": b, "b_ic_bas": q[0, 1], "b_mediane_bootstrap": q[1, 1], "b_ic_haut": q[2, 1],
             "correlation_moyenne": c, "secteurs_effectifs": n_effectif(r.shape[1], c), "decision": decision(a, b)})


# ---------- Commandes ----------

def telecharger() -> None:
    if list(DOSSIER.glob("*.zip")):
        sys.exit(f"Déjà téléchargé dans {DOSSIER} : rien n'est remplacé.")
    rep = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=120)
    rep.raise_for_status()
    r = lire(texte_du_zip(rep.content))                # vérifié avant d'être gardé
    DOSSIER.mkdir(parents=True, exist_ok=True)
    nom = f"49_Industry_Portfolios_daily_{pd.Timestamp.today():%Y-%m-%d}.zip"
    (DOSSIER / nom).write_bytes(rep.content)
    garde = univers(r)
    exclus = [f"{c} ({int(r[c].isna().sum())} jours)" for c in r.columns if c not in garde]
    RAPPORT.write_text(f"""# 49 secteurs américains quotidiens (Kenneth French) : provenance et structure

Produit par `python -m experiences.e30_secteurs telecharger` le {pd.Timestamp.today():%d/%m/%Y}. Règles : [`docs/e30_preparation.md`](../../docs/e30_preparation.md).

- **Source** : Kenneth R. French Data Library, *49 Industry Portfolios [Daily]* ({URL}). Copyright Eugene F. Fama et Kenneth R. French.
- **Conditions** : usage académique (statistiques, graphiques, figures) ; **aucune redistribution**. Le zip reste dans `data/secteurs/{nom}` (non versionné) et aucune série n'est écrite dans le dépôt.
- **SHA-256 du zip : `{hashlib.sha256(rep.content).hexdigest()}`**
- **Lu** : tableau pondéré par la capitalisation, 1990–2007 seulement. Les rendements d'avant 1990 (réserve) et d'après 2007 n'ont pas été convertis.

| Contrôle (1990–2007) | Valeur |
|---|---|
| Première et dernière séance | {r.index[0]:%Y-%m-%d}, {r.index[-1]:%Y-%m-%d} |
| Séances | {len(r)} |
| Secteurs dans le fichier | {r.shape[1]} |
| **Secteurs retenus** (aucune valeur manquante) | **{len(garde)}** |
| Écartés | {", ".join(exclus) or "aucun"} |
| Plus grand rendement quotidien en valeur absolue | {r.abs().max().max():.1%} |
""", encoding="utf-8")
    print(RAPPORT.read_text())


def main() -> None:
    commande = sys.argv[1] if len(sys.argv) > 1 else ""
    if commande == "telecharger":
        telecharger()
    elif commande == "preliminaire":
        r = charger()
        t, res = preliminaire(r[univers(r)])
        t.to_csv(SORTIE / "e30_preliminaire_secteurs.csv", index=False)
        pd.DataFrame([res]).to_csv(SORTIE / "e30_preliminaire.csv", index=False)
        print(t.describe().round(3).to_string())
        print("\n".join(f"{k} : {v if isinstance(v, (str, int)) else round(v, 3)}" for k, v in res.items()))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

"""NP-35 — Puissance du test final, calculée AVANT le préenregistrement unique (revue n°4, FAI-27). 0 essai.

Aucune donnée de la réserve n'est lue : ni les prix 1926–1984 (Fama-French), ni 1885–1925 (Schwert), ni le CAC 40.
Entrées :
  1. dates d'épisodes PUBLIÉES : Maheu, McCurdy et Song (2010), « Components of bull and bear markets: bull
     corrections and bear rallies », document de travail n°402 de l'université de Toronto, tableau 2 (pics et creux
     du marché américain 1885–2010, deux algorithmes : Bry-Boschan avec les paramètres de Pagan et Sossounov 2003,
     et Lunde-Timmermann 2004 à 20 %). Texte intégral lu le 21/12/2026. Gonzalez et al. (2005) n'est pas en accès
     libre. La transcription est contrôlée par les durées moyennes publiées dans le même texte (tests).
  2. rendements du S&P 500 d'ENTRAÎNEMENT seulement (1990–2007), rééchantillonnés par bootstrap stationnaire
     (blocs de 250 jours en moyenne) pour fabriquer des histoires de la longueur de la réserve.
  3. contrôle du simulateur par la loi du drawdown maximal d'un brownien (Magdon-Ismail, Atiya, Pratap et
     Abu-Mostafa 2004, éq. 6 et tableau de l'annexe B ; texte intégral lu le 21/12/2026).

Sortie : resultats/experiences/puissance_finale.csv. Le rapport resultats/puissance_finale.md (critère de FAI-27) est rédigé
à partir de ce CSV : à mettre à jour à la main après toute relance.

    python -m experiences.puissance_finale
"""
import time

import numpy as np
import pandas as pd

from experiences.e00_anticipation import DEBUT_TRAIN, FIN_TRAIN, SORTIE
from experiences.e04_reference import FENETRE_VOL, cible_entrainement
from experiences.e09_replication import charger_marche
from experiences.e12_placebo_vol import rendements_nets
from outils.puissance import facteur_mde, indices_bootstrap
from outils.risque import cdar

GRAINE = 20261221
N_HISTOIRES, PAQUET, BLOC_MOYEN = 400, 50, 250
JOURS_1926_1984 = 15821          # structure gelée par reserve_us.py (dates seulement)
JOURS_1885_1925 = 41 * 252       # approximation : le fichier de Schwert n'est pas encore téléchargé (R42)
TENDANCE_BAS = 0.3               # H55 v2 : exposition sous la moyenne exponentielle de 200 jours

# ---------- 1. Dates publiées (Maheu, McCurdy et Song 2010, tableau 2), année-mois ----------
# « 1985-02 » imprimé en tête du tableau est lu 1885-02 (premier creux, l'échantillon commence en 1885).
# 1961-12 n'est imprimé qu'une fois ; l'alternance pic-creux l'impose comme pic dans les deux colonnes.
BB_CREUX = ("1885-02 1888-06 1890-12 1893-08 1896-08 1898-03 1900-07 1903-10 1907-11 1910-08 1914-12 1917-12 "
            "1921-06 1932-06 1935-03 1938-04 1942-05 1943-12 1948-02 1949-06 1953-09 1957-12 1960-10 1962-07 "
            "1966-10 1970-06 1971-12 1974-10 1978-03 1980-04 1982-08 1984-08 1987-12 2002-10 2009-03").split()
BB_PICS = ("1886-12 1890-06 1892-03 1895-09 1897-09 1899-04 1902-09 1906-10 1909-08 1912-10 1916-11 1919-07 "
           "1929-09 1933-07 1937-03 1939-10 1943-07 1946-05 1948-06 1952-12 1956-07 1959-07 1961-12 1966-02 "
           "1968-12 1971-04 1973-01 1976-09 1978-09 1980-11 1983-06 1987-08 2000-03 2007-10 2010-01").split()
LT_CREUX = ("1885-04 1890-12 1893-08 1896-08 1903-10 1907-11 1914-12 1917-12 1921-06 1929-11 1932-06 1933-03 "
            "1933-10 1935-03 1938-04 1939-04 1940-06 1942-05 1948-02 1957-12 1962-07 1966-10 1970-06 1974-10 "
            "1982-08 1987-12 1990-10 2002-10 2009-03").split()
LT_PICS = ("1890-06 1892-03 1895-09 1902-09 1906-01 1909-08 1916-11 1919-07 1929-09 1930-04 1932-09 1933-07 "
           "1934-02 1937-03 1938-11 1939-10 1940-11 1946-05 1956-07 1961-12 1966-02 1968-12 1973-01 1980-11 "
           "1987-08 1990-06 2000-03 2007-10 2010-01").split()
DATATIONS = {"Bry-Boschan (Pagan-Sossounov)": (BB_CREUX, BB_PICS), "Lunde-Timmermann (20 %)": (LT_CREUX, LT_PICS)}
FENETRES = {"1926–1984": ("1926-07", "1984-12"), "1885–1925": ("1885-01", "1925-12")}

# Q_p(x) de Magdon-Ismail et al. (2004), annexe B (extrait), pour μ > 0 ; au-delà de 5 000 : ¼ log x + 0,49088.
QP_X = np.array([0.0005, 0.001, 0.005, 0.01, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 1.5, 2.5, 3.5, 4.5, 10, 20, 30, 40, 50,
                 150, 250, 350, 450, 1000, 2000, 3000, 4000, 5000])
QP_Y = np.array([0.019690, 0.027694, 0.060721, 0.084693, 0.179015, 0.243050, 0.325071, 0.382016, 0.426452, 0.463159,
                 0.668992, 0.775976, 0.849298, 0.905305, 1.088998, 1.253794, 1.351794, 1.421860, 1.476457, 1.747485,
                 1.874323, 1.958037, 2.020630, 2.219765, 2.392826, 2.494109, 2.565985, 2.621743])


def sequence(creux: list[str], pics: list[str]) -> list[tuple[str, str]]:
    """Tournants triés [(date, 'C' ou 'P')] ; lève une erreur si creux et pics n'alternent pas."""
    s = sorted([(d, "C") for d in creux] + [(d, "P") for d in pics])
    if any(a[1] == b[1] for a, b in zip(s, s[1:])):
        raise ValueError("creux et pics n'alternent pas")
    return s


def phases(creux, pics) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """(baisses pic → creux, hausses creux → pic)."""
    s = sequence(creux, pics)
    baisses = [(a[0], b[0]) for a, b in zip(s, s[1:]) if a[1] == "P"]
    hausses = [(a[0], b[0]) for a, b in zip(s, s[1:]) if a[1] == "C"]
    return baisses, hausses


def mois(a: str, b: str) -> int:
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:]) - int(a[5:])


def baisses_dans(creux, pics, debut: str, fin: str) -> list[tuple[str, str]]:
    """Marchés baissiers dont le pic ET le creux tombent dans [debut, fin]."""
    return [(p, c) for p, c in phases(creux, pics)[0] if debut <= p and c <= fin]


# ---------- 2. Puissance par épisode (H57 v2, H65) ----------

def spearman_lignes(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    rx, ry = x.argsort(1).argsort(1).astype(float), y.argsort(1).argsort(1).astype(float)
    rx -= rx.mean(1, keepdims=True); ry -= ry.mean(1, keepdims=True)
    return (rx * ry).sum(1) / np.sqrt((rx ** 2).sum(1) * (ry ** 2).sum(1))


def paires(n: int, r: float, reps: int, rng) -> tuple[np.ndarray, np.ndarray]:
    z = rng.standard_normal((reps, n))
    return z, r * z + np.sqrt(1 - r ** 2) * rng.standard_normal((reps, n))


def puissance_spearman(n: int, r: float, reps: int = 4000, graine: int = GRAINE) -> float:
    """Test unilatéral à 5 % de « Spearman > 0 » ; seuil tiré de la loi nulle simulée (n petit)."""
    rng = np.random.default_rng(graine)
    seuil = np.quantile(spearman_lignes(*paires(n, 0.0, 20000, rng)), 0.95)
    return float((spearman_lignes(*paires(n, r, reps, rng)) > seuil).mean())


def puissance_r2_oos(n: int, r: float, reps: int = 400, boot: int = 400, graine: int = GRAINE) -> float:
    """H65 : formule figée bien calibrée (prévision r·z), constante figée (0) ; « R² hors échantillon > 0 » si le 5e
    centile bootstrap (épisodes rééchantillonnés) est > 0. Optimiste : une formule réelle est moins bien calibrée."""
    rng = np.random.default_rng(graine)
    z, y = paires(n, r, reps, rng)
    e_f, e_c = (y - r * z) ** 2, y ** 2
    idx = rng.integers(0, n, size=(boot, n))
    r2 = 1 - e_f[:, idx].sum(2) / e_c[:, idx].sum(2)          # (reps, boot)
    return float((np.quantile(r2, 0.05, axis=1) > 0).mean())


def mde_correlation(n: int, puissance_fn, cible: float = 0.80) -> float:
    """Plus petite corrélation de Pearson (copule gaussienne) atteignant la puissance cible (grille de 0,01)."""
    for r in np.arange(0.05, 1.0, 0.01):
        if puissance_fn(n, r) >= cible:
            return float(r)
    return float("nan")


def spearman_de_pearson(r: float) -> float:
    return float(6 / np.pi * np.arcsin(r / 2))


# ---------- 3. Puissance sur toute la période (H49, H49 étendue, H55 v2) ----------

def positions(r: np.ndarray, cible: float) -> dict[str, np.ndarray]:
    """Positions (n, T) appliquées à t+2, comme E04/E12 : ciblage, et min(ciblage, tendance 200 j) pour H55 v2."""
    df = pd.DataFrame(r.T)
    vol = np.sqrt(df.pow(2).ewm(span=FENETRE_VOL).mean() * 252)
    w_vol = (cible / vol).clip(upper=1.0)
    prix = (1 + df).cumprod()
    w_tend = pd.DataFrame(np.where(prix > prix.ewm(span=200).mean(), 1.0, TENDANCE_BAS))
    decale = lambda w: w.shift(2).fillna(0.0).values.T
    return {"ciblage": decale(w_vol), "ciblage_tendance": decale(np.minimum(w_vol, w_tend))}


def simuler(ret_train: np.ndarray, cible: float, T: int, n: int = N_HISTOIRES, graine: int = GRAINE) -> pd.DataFrame:
    """Histoires de longueur T par bootstrap stationnaire de l'entraînement ; CDaR 95 % nette de 10 pb."""
    rng = np.random.default_rng(graine)
    lignes, t0 = [], time.time()
    for a in range(0, n, PAQUET):
        r = ret_train[indices_bootstrap(len(ret_train), BLOC_MOYEN, min(PAQUET, n - a), rng, stationnaire=True, longueur=T)]
        pos = positions(r, cible)
        c_bh = cdar(r)
        c_vol = cdar(rendements_nets(pos["ciblage"], r))
        c_vt = cdar(rendements_nets(pos["ciblage_tendance"], r))
        lignes.append(pd.DataFrame({"h49": c_vol - c_bh, "h55v2": c_vt - c_vol, "cdar_bh": c_bh}))
        k = a + len(r)
        print(f"  T = {T} : {k}/{n} histoires ({time.time() - t0:.0f} s, reste ~{(time.time() - t0) * (n - k) / k:.0f} s)",
              flush=True)
    return pd.concat(lignes, ignore_index=True)


def mdd_brownien(mu: float, sigma: float, T: int) -> float:
    """E[drawdown maximal] du log-prix d'un brownien de dérive mu > 0 (Magdon-Ismail et al. 2004, éq. 6)."""
    x = mu ** 2 * T / (2 * sigma ** 2)
    if x < QP_X[0]:
        qp = np.sqrt(np.pi / 8) * np.sqrt(2 * x)                     # limite x → 0+ (éq. 8)
    elif x > QP_X[-1]:
        qp = 0.25 * np.log(x) + 0.49088
    else:
        qp = np.interp(np.log(x), np.log(QP_X), QP_Y)
    return float(2 * sigma ** 2 / mu * qp)


def mdd_log(r: np.ndarray) -> np.ndarray:
    v = np.cumsum(r, axis=-1)
    return (np.maximum.accumulate(np.maximum(v, 0.0), axis=-1) - v).max(axis=-1)


# ---------- 4. Rapport ----------

def verdict(mde: float, effet: float) -> str:
    if not np.isfinite(effet) or effet <= 0:
        return "effet plausible nul ou inconnu : estimation seulement, phrase de P2 à réduire"
    return ("test confirmatoire possible (MDE ≤ 1,5 × effet)" if mde <= 1.5 * effet
            else "estimation seulement (MDE > 1,5 × effet) : phrase de P2 à réduire")


def main() -> None:
    debut = time.time()
    # 1. Épisodes
    ep = []
    for nom, (c, p) in DATATIONS.items():
        for f, (d, fin) in FENETRES.items():
            b = baisses_dans(c, p, d, fin)
            ep.append({"datation": nom, "fenetre": f, "baisses": len(b),
                       "liste": ", ".join(f"{x}→{y}" for x, y in b)})
    ep = pd.DataFrame(ep)
    print(ep[["datation", "fenetre", "baisses"]].to_string(index=False), flush=True)
    # 2. Par épisode
    tailles = sorted(set(ep.groupby("datation").baisses.sum()) | set(ep.query("fenetre == '1926–1984'").baisses))
    par_ep = []
    for k, n in enumerate(tailles, 1):
        r_s = mde_correlation(n, puissance_spearman)
        r_h = mde_correlation(n, puissance_r2_oos)
        par_ep.append({"episodes": n, "mde_spearman_h57": spearman_de_pearson(r_s), "mde_r_h65": r_h,
                       "mde_r2_h65": r_h ** 2})
        print(f"  par épisode {k}/{len(tailles)} : n = {n}, MDE Spearman {spearman_de_pearson(r_s):.2f}, "
              f"MDE r (H65) {r_h:.2f} ({time.time() - debut:.0f} s)", flush=True)
    par_ep = pd.DataFrame(par_ep)
    # 3. Toute la période (entraînement seulement)
    ret = charger_marche("SPX")["ret"].loc[:FIN_TRAIN]
    cible = cible_entrainement(ret)
    rt = ret.loc[DEBUT_TRAIN:FIN_TRAIN].values
    lr = np.log1p(rt)
    mu, sigma = float(lr.mean()), float(lr.std(ddof=1))
    pos_reel = positions(rt[None, :], cible)
    c_reel = {k: float(cdar(rendements_nets(v, rt[None, :]))[0]) for k, v in pos_reel.items()}
    reel = {"h49": c_reel["ciblage"] - cdar(rt), "h55v2": c_reel["ciblage_tendance"] - c_reel["ciblage"]}
    periode = []
    for f, T in (("1926–1984", JOURS_1926_1984), ("1885–1925", JOURS_1885_1925)):
        s = simuler(rt, cible, T)
        bh_mdd = mdd_log(np.log1p(rt[indices_bootstrap(len(rt), BLOC_MOYEN, 200, np.random.default_rng(GRAINE),
                                                       stationnaire=True, longueur=T)]))
        for h, col in (("H49" if f == "1926–1984" else "H49 étendue", "h49"), ("H55 v2", "h55v2")):
            effet, et = float(s[col].mean()), float(s[col].std(ddof=1))
            mde = facteur_mde() * et
            periode.append({"hypothese": h, "fenetre": f, "jours": T, "effet_plausible_pt": 100 * effet,
                            "effet_entrainement_reel_pt": 100 * reel[col],
                            "verdict_effet_reel": verdict(mde, reel[col]),
                            "ecart_type_pt": 100 * et, "mde_pt": 100 * mde, "verdict": verdict(mde, effet),
                            "mdd_log_bh_simule": float(bh_mdd.mean()), "mdd_log_brownien": mdd_brownien(mu, sigma, T)})
    periode = pd.DataFrame(periode)
    print(periode.round(3).to_string(index=False))
    SORTIE.mkdir(parents=True, exist_ok=True)
    pd.concat([ep.assign(partie="episodes"), par_ep.assign(partie="par_episode"), periode.assign(partie="periode")]
              ).to_csv(SORTIE / "puissance_finale.csv", index=False)
    print(f"Fini en {time.time() - debut:.0f} s ; μ = {mu:.6f}, σ = {sigma:.5f}, cible = {cible:.4f}")


if __name__ == "__main__":
    main()

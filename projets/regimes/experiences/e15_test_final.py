"""E15 — Test final, lu UNE SEULE FOIS : H86 (principale), H84 (secondaire) et H49 (descriptive) sur la réserve américaine 1885–1984 ; H86 sur
le CAC 40 en secondaire. Règles : docs/osf_brouillon.md et docs/protocoles/E15_test_final.md.

Verrou : refuse de lire un rendement de réserve sans (1) la validation datée de Victor, (2) l'adresse du dépôt OSF, (3) un code commité et
identique au commit cité dans E15 et sur OSF, et (4) si une lecture a déjà eu lieu. Reproduction d'E48, empreintes, structure et format des
fichiers sont contrôlés AVANT la lecture. Le résultat principal est enregistré avant tout secondaire.

    python -m experiences.e15_test_final repetition   # fausses réserves simulées, aucune réserve lue
    python -m experiences.e15_test_final format       # format des trois fichiers, sur le texte brut : ni conversion, ni affichage de valeur
    python -m experiences.e15_test_final              # lancement (après validation et dépôt)
    python -m experiences.e15_test_final reprise      # après une panne technique : même commit, mêmes empreintes, mêmes graines
"""
import hashlib
import io
import re
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd

from experiences import e21_choc_protection as e21
from experiences import e45_intervalle_final as e45
from experiences import e46_timing_vitesse as e46
from experiences import e48_timing_moyen as e48
from experiences import marches, reserve_schwert, reserve_us
from experiences import simulateur_final as final
from experiences.e00_anticipation import COUT, FIN_TRAIN, SORTIE
from experiences.e04_reference import FENETRE_VOL, cible_entrainement
from experiences.e49_replication_indices import TRANCHES
from outils.puissance import indices_bootstrap
from veille.config import RACINE

PROTOCOLE = RACINE / "docs" / "protocoles" / "E15_test_final.md"
LECTURE = SORTIE / "e15_lecture.txt"                   # écrit juste avant la seule lecture
ZIPS = {"US 1885–1925": (reserve_schwert.DOSSIER / "schwert_stkdatd_2026-12-21.zip", "34841bb769160902e088b3cfe4ed34704cd1190db2811024f8f01fce03f71289"),
        "US 1926–1984": (reserve_us.DOSSIER / "F-F_Research_Data_Factors_daily_2026-12-19.zip", "22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa")}
CAC = (marches.DOSSIER / "CAC.csv", "1160f19e2e16f5f46208fbe1c6137d6e1b654947b544c10e5cbba1f52b2dce06")
STRUCTURE = {"US 1885–1925": (12155, "1885-02-17", "1925-12-31"), "US 1926–1984": (15821, "1926-07-01", "1984-12-31")}
FENETRE_CAC = "CAC 2008–2026"
FERMETURE = (pd.Timestamp("1914-07-31"), pd.Timestamp("1914-12-12"))       # dernier mois coté avant la fermeture, réouverture
CRISE_1929 = (pd.Timestamp("1929-10-01"), pd.Timestamp("1932-12-31"))      # creux retirés dans la robustesse
N_SIMULATIONS, LOT, PROCESSUS, GRAINE, N_BOOT, MIN_EPISODES = 5000, 100, 6, 20271201, 10000, 3
FRAIS = (2, 3)
CODE = ("experiences", "outils", "veille", "resultats/experiences/e45c_*choix.csv")           # ce que le commit cité doit contenir à l'identique
BORNES = {"alpha": (1e-6, 0.5), "beta": (0.3, 0.999), "gamma": (0.0, 0.5)}                     # celles de l'ajustement (e21.ajuster)
PUISSANCE = "avec 27 % de puissance à −0,05, ce résultat ne réfute pas H86"


# ---------- Verrou, lecture unique et reprise ----------

def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=RACINE, capture_output=True, text=True)


def commits_cites() -> tuple[str, str]:
    """(commit cité dans E15, commit cité avec le dépôt OSF), vides s'ils manquent. Lignes entières exigées : citer un statut dans une phrase
    ne déverrouille rien."""
    t = PROTOCOLE.read_text() if PROTOCOLE.exists() else ""
    code = re.search(r"^- \*\*Code : commit `([0-9a-f]{7,40})`\.\*\*$", t, re.M)
    osf = re.search(r"^- \*\*Dépôt OSF : https://osf\.io/[a-z0-9]{5,}, le \d\d/\d\d/\d{4}, commit `([0-9a-f]{7,40})`\.\*\*$", t, re.M)
    return code[1] if code else "", osf[1] if osf else ""


def identite() -> list[str]:
    """Ce qui doit être identique pour une reprise."""
    return [f"commit : {commits_cites()[0]}", f"empreintes : {' ; '.join(e for _, e in (*ZIPS.values(), CAC))}", f"graines : {GRAINE}, {N_SIMULATIONS} histoires par nul, lots de {LOT}, {N_BOOT} tirages"]


def refus(reprise: bool = False) -> list[str]:
    """Raisons de ne pas lire la réserve."""
    t = PROTOCOLE.read_text() if PROTOCOLE.exists() else ""
    code, osf = commits_cites()
    statut, ecart = git("status", "--porcelain", "--", *CODE, "docs/protocoles/E15_test_final.md"), git("diff", "--quiet", code or "HEAD", "--", *CODE)
    raisons = [r for r, vrai in (
        ("protocole E15 non validé par Victor", not re.search(r"^- \*\*Statut : validé par Victor le \d\d/\d\d/\d{4}\.\*\*$", t, re.M)),
        ("dépôt OSF absent, ou sans commit", not osf), ("commit du code absent d'E15", not code), ("E15 et OSF citent deux commits différents", bool(code and osf and code != osf)),
        ("code ou protocole non commité", statut.returncode != 0 or bool(statut.stdout.strip())), ("le code lancé n'est pas celui du commit cité", ecart.returncode != 0)) if vrai]
    lu = LECTURE.read_text().splitlines() if LECTURE.exists() else None
    if lu is None:
        return raisons + (["aucune lecture à reprendre"] if reprise else [])
    if not reprise:
        return raisons + ["la réserve a déjà été lue : reprise après panne technique, ou avenant écrit"]
    if any(l.endswith("terminé sans erreur") for l in lu):
        return raisons + ["le test final est terminé : toute relance demande un avenant écrit"]
    return raisons + ([] if lu[1:4] == identite() else ["commit, empreintes ou graines différents de la première lecture : avenant écrit requis"])


def noter(evenement: str) -> None:
    with LECTURE.open("a") as f:
        f.write(f"{pd.Timestamp.now():%d/%m/%Y %H:%M:%S} — {evenement}\n")


# ---------- Lecture (jamais appelée avant le verrou) ----------

def octets(chemin, empreinte: str) -> bytes:
    b = chemin.read_bytes()
    if hashlib.sha256(b).hexdigest() != empreinte:
        raise RuntimeError(f"Garde-fou : empreinte de {chemin.name} différente. Arrêt, avenant écrit requis.")
    return b


def textes_bruts() -> dict[str, str]:
    """Texte des trois fichiers, empreintes contrôlées. Rien n'est converti en nombre."""
    out = {}
    for nom, (chemin, empreinte) in ZIPS.items():
        with zipfile.ZipFile(io.BytesIO(octets(chemin, empreinte))) as z:
            out[nom] = z.read(z.namelist()[0]).decode("latin-1")
    return out | {FENETRE_CAC: octets(*CAC).decode("utf-8")}


def controler_format(textes: dict[str, str]) -> dict[str, bool]:
    """{contrôle: réussi}, sur le texte brut : nombre de lignes et de champs, motif des nombres, en-têtes. Aucune conversion, aucune valeur rendue."""
    s = [l for l in reserve_schwert.lignes_de_donnees(textes["US 1885–1925"]) if l[0] <= f"{reserve_schwert.FIN_RESERVE:%Y%m%d}"]
    brut = textes["US 1926–1984"]
    f = [[c.strip() for c in l] for l in reserve_us.lignes_de_donnees(brut) if l[0].strip() <= f"{reserve_us.FIN_RESERVE:%Y%m%d}"]
    entetes = [[c.strip() for c in l.split(",")][1:5] for l in brut.splitlines() if "Mkt-RF" in l]
    c = textes[FENETRE_CAC].splitlines()
    motif = lambda m, champs: all(re.fullmatch(m, x) for x in champs)
    return {"Schwert, nombre de lignes": len(s) == STRUCTURE["US 1885–1925"][0], "Schwert, 4 champs par ligne": all(len(l) == 4 for l in s),
            "Schwert, 7 décimales et partie entière nulle": motif(r"-?0?\.\d{7}", (x for l in s for x in l[1:])),
            "French, nombre de lignes": len(f) == STRUCTURE["US 1926–1984"][0], "French, en-tête Mkt-RF, SMB, HML, RF": entetes == [["Mkt-RF", "SMB", "HML", "RF"]],
            "French, 5 champs par ligne": all(len(l) == 5 for l in f), "French, pourcentages à deux chiffres au plus": motif(r"-?\d{0,2}\.\d+", (x for l in f for x in l[1:])),
            "CAC 40, en-tête date,close": c[0].strip() == "date,close", "CAC 40, date et clôture positive ou vide": motif(r"\d{4}-\d\d-\d\d,(\d{3,5}(\.\d+)?)?", (l.strip() for l in c[1:]))}


def lire_schwert(texte: str) -> pd.Series:
    """Rendement total quotidien (premier champ après la date, en fraction : format F10.7) ; les jours après 1925 ne sont pas convertis."""
    l = [c for c in reserve_schwert.lignes_de_donnees(texte) if c[0] <= f"{reserve_schwert.FIN_RESERVE:%Y%m%d}"]
    return pd.Series([float(c[1]) for c in l], index=pd.to_datetime([c[0] for c in l], format="%Y%m%d"))


def lire_french(texte: str) -> pd.Series:
    """Marché = (Mkt-RF + RF) / 100 ; les jours après 1984 ne sont pas convertis."""
    l = [c for c in reserve_us.lignes_de_donnees(texte) if c[0].strip() <= f"{reserve_us.FIN_RESERVE:%Y%m%d}"]
    return pd.Series([(float(c[1]) + float(c[4])) / 100 for c in l], index=pd.to_datetime([c[0].strip() for c in l], format="%Y%m%d"))


def controler(nom: str, r: pd.Series) -> pd.Series:
    """Structure gelée retrouvée, et unité plausible (une fraction, pas un pourcentage). N'affiche aucune valeur."""
    n, debut, fin = STRUCTURE[nom]
    if len(r) != n or r.index[0] != pd.Timestamp(debut) or r.index[-1] != pd.Timestamp(fin) or not r.index.is_monotonic_increasing or not r.index.is_unique or r.isna().any():
        raise RuntimeError(f"Garde-fou : structure de {nom} différente de celle gelée. Arrêt, avenant écrit requis.")
    if not 0.0005 < r.abs().median() < 0.02 or r.min() <= -0.5 or r.max() >= 0.5:
        raise RuntimeError(f"Garde-fou : unité des rendements de {nom} inattendue. Arrêt, avenant écrit requis.")
    return r


def lire_reserve(textes: dict[str, str]) -> tuple[dict[str, pd.Series], pd.Series]:
    """(fenêtres américaines, CAC 40 depuis 1990)."""
    us = {nom: controler(nom, lire(textes[nom])) for nom, lire in zip(ZIPS, (lire_schwert, lire_french))}
    cac = pd.read_csv(io.StringIO(textes[FENETRE_CAC]), parse_dates=["date"], index_col="date")["close"].dropna().pct_change().dropna()
    return us, cac.loc[e21.DEBUT:e46.FIN]


# ---------- Mesures ----------

def episodes(monde: dict[str, tuple[pd.Series, float]]) -> pd.DataFrame:
    """Épisodes d'E48 dans chaque fenêtre, datée séparément, avec l'effet du timing à frais × 2 et × 3. CAC 40 : daté sur la série entière
    depuis 1990, seuls les creux après 2007 sont gardés (règle d'E30, FAI-47)."""
    ep = pd.concat([e46.episodes(r, c, m) for m, (r, c) in monde.items()], ignore_index=True)
    ep = ep[(ep.marche != FENETRE_CAC) | (ep.creux > FIN_TRAIN)].reset_index(drop=True) if len(ep) else ep
    ep = e48.completer(ep, monde)
    if ep.empty:
        return ep
    out = pd.DataFrame(index=ep.index, columns=[f"effet_frais_x{k}" for k in FRAIS], dtype=float)
    for m, g in ep.groupby("marche"):
        r, cible = monde[m]
        pos = (cible / np.sqrt(r.pow(2).ewm(span=FENETRE_VOL).mean() * 252)).clip(upper=1.0).shift(2).fillna(0.0)
        change, pos, x = pos.diff().abs().fillna(pos.abs()).to_numpy(), pos.to_numpy(), r.to_numpy()
        for e in g.itertuples():
            a, b = r.index.searchsorted([e.pic, e.creux], side="right")
            out.loc[e.Index] = [1 - (np.prod(1 + pos[a:b] * x[a:b] - k * COUT * change[a:b]) - 1) / e.perte_bh - e.s_exposition for k in FRAIS]
    return ep.join(out)


def mesures(ep: pd.DataFrame, fenetres: tuple) -> dict:
    """Toutes les mesures déclarées, observées ou simulées. Les filtres de robustesse s'appliquent de la même façon aux histoires simulées."""
    if ep.empty:
        return {"episodes": 0}
    x, total = ep.effet_timing, ep.effet_timing + ep.effet_entre
    tranche = {k: (ep.perte >= a) & (ep.perte < b) for k, (a, b) in TRANCHES.items()}
    fermeture = (ep.pic <= FERMETURE[0]) & (ep.creux >= FERMETURE[1])
    return {"moyenne": x.mean(), "moyenne_sans_frais": ep.effet_sans_frais.mean(), "rho": x.corr(ep.vitesse, method="spearman") if len(ep) >= 3 else np.nan, "episodes": len(ep),
            "ecart_exposition_moyenne": total.mean(), **{f"timing_perte_{k}": x[f].mean() for k, f in tranche.items()}, **{f"ecart_perte_{k}": total[f].mean() for k, f in tranche.items()},
            **{f"episodes_perte_{k}": int(f.sum()) for k, f in tranche.items()}, **{f"robustesse_frais_x{k}": ep[f"effet_frais_x{k}"].mean() for k in FRAIS},
            **({"robustesse_sans_fermeture_1914": x[~fermeture].mean(), "robustesse_sans_1929_1932": x[~ep.creux.between(*CRISE_1929)].mean(),
                **{f"robustesse_{f}": x[ep.marche == f].mean() if (ep.marche == f).sum() >= MIN_EPISODES else np.nan for f in fenetres}} if len(fenetres) > 1 else {})}         # propres aux États-Unis


# ---------- Nuls ----------

def ajuster(r: np.ndarray, gjr: bool) -> dict:
    """Ajustement du simulateur final ; `a_la_borne` signale un paramètre collé à sa borne, sans rien arrêter."""
    p = final.ajuster(r, gjr)
    if not np.isfinite([p[k] for k in ("mu", "omega", "alpha", "beta", "gamma")]).all() or not np.isfinite(p["residus"]).all():
        raise RuntimeError("Ajustement GARCH ou GJR sans solution finie.")
    colle = [k for k, (a, b) in BORNES.items() if (k != "gamma" or gjr) and min(p[k] - a, b - p[k]) < 1e-4]
    return {**p, "a_la_borne": " ".join(colle + (["persistance"] if p["alpha"] + p["beta"] + p["gamma"] / 2 > 0.9985 else []))}


def lot(par: dict[str, dict], jours: dict[str, pd.DatetimeIndex], cibles: dict[str, float], n: int, graine: tuple) -> list[dict]:
    rng = np.random.default_rng(graine)
    x = {f: final.simuler(p, len(jours[f]), n, rng) for f, p in par.items()}
    return [mesures(episodes({f: (pd.Series(v[k], index=jours[f]), cibles[f]) for f, v in x.items()}), tuple(par)) for k in range(n)]


def nuls(monde: dict[str, tuple[pd.Series, float]], ajustement: dict[str, np.ndarray], n: int, graine: tuple, ex: ProcessPoolExecutor) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    """({nul: mesures par histoire}, paramètres ajustés), aux dates réelles de chaque fenêtre. `ajustement` : rendements sur lesquels GARCH et
    GJR sont ajustés."""
    jours, cibles = {f: r.index for f, (r, _) in monde.items()}, {f: c for f, (_, c) in monde.items()}
    f, lignes = {}, []
    for k, gjr in (("garch", False), ("gjr", True)):
        par = {m: ajuster(x, gjr) for m, x in ajustement.items()}
        lignes += [{"nul": k, "fenetre": m, **{x: v for x, v in p.items() if x != "residus"}} for m, p in par.items()]
        f[k] = [ex.submit(lot, par, jours, cibles, min(LOT, n - i), (*graine, int(gjr), i)) for i in range(0, n, LOT)]
    return {k: pd.DataFrame([h for x in v for h in x.result()]) for k, v in f.items()}, pd.DataFrame(lignes)


# ---------- Intervalles et verdicts ----------

def intervalle_moyenne(x: np.ndarray, famille: str, facteur: float) -> tuple[float, float]:
    x, rng = np.asarray(x, dtype=float), np.random.default_rng(GRAINE)
    if len(x) < MIN_EPISODES:
        return np.nan, np.nan
    d = pd.DataFrame([{"n": len(x), "erreur_type": x.std(ddof=1) / np.sqrt(len(x)), **e45.bornes(x[rng.integers(0, len(x), size=(N_BOOT, len(x)))].mean(1), x.mean(), "blocs")}])
    lo, hi = e45.intervalle(d, famille, facteur)
    return float(lo[0]), float(hi[0])


def regle(obs: dict, sims: dict[str, pd.DataFrame]) -> bool:
    """Effet moyen négatif ET sous le 5e centile des deux nuls, avec et sans frais."""
    return all(obs[x] < min(0.0, s[x].quantile(e48.NIVEAU)) for x in ("moyenne", "moyenne_sans_frais") for s in sims.values())


def verdict(obs: dict, sims: dict[str, pd.DataFrame], bas: float, haut: float) -> str:
    if regle(obs, sims):
        return "H86 soutenue par la réserve" if haut < 0 else "H86 en partie soutenue : un coût n'est pas établi"
    if obs["moyenne"] > 0 and bas > 0:
        return "H86 contredite par la réserve"
    return f"H86 non soutenue : {PUISSANCE}"


def verdict_h84(rho: float, sims: dict[str, pd.DataFrame]) -> str:
    return "H84 au-dessus des deux nuls" if all(rho > s.rho.quantile(1 - e48.NIVEAU) for s in sims.values()) else "H84 pas au-dessus des deux nuls"


def h49(r: pd.Series, cible: float, famille: str, facteur: float) -> dict:
    """Écart de CDaR (ciblage − buy & hold), avec l'intervalle recalibré. Descriptif, sans verdict."""
    (a, b), T, rng = e45.series(r.to_numpy()[None, :], cible)["H49"], len(r), np.random.default_rng(GRAINE)
    point, d = float((e45.cdar(a) - e45.cdar(b))[0]), {}
    for nom, bloc, stationnaire in (("blocs", e45.BLOC, False), ("stationnaire", e45.BLOC_MOYEN, True)):
        idx = [indices_bootstrap(T, bloc, 200, rng, stationnaire=stationnaire) for _ in range(10)]
        d |= e45.bornes(np.concatenate([e45.cdar(a[0][i]) - e45.cdar(b[0][i]) for i in idx]), point, nom)
    lo, hi = e45.intervalle(pd.DataFrame([d]), famille, facteur) if famille in e45.CHEMIN else ([np.nan], [np.nan])
    return {"cdar_ciblage": float(e45.cdar(a)[0]), "cdar_buy_hold": float(e45.cdar(b)[0]), "ecart": point, "ic_bas": float(lo[0]), "ic_haut": float(hi[0])}


# ---------- Analyse complète, commune au lancement et à la répétition ----------

def intervalles_retenus() -> dict:
    """Intervalles calibrés par E45c : {mesure: (famille, facteur)}. « aucun » si un contrôle a échoué sans repli."""
    a, c, h, k = (pd.read_csv(RACINE / "resultats" / "experiences" / f"e45c_{f}.csv") for f in ("avenant_choix", "choix", "h49_choix", "cac_choix"))
    v = lambda t, m, f: next(((x.famille, float(x.facteur)) if x.statut == "retenu" else ("aucun", np.nan)) for x in t.itertuples() if x.hypothese == m and x.fenetre == f)
    return {"H86 US": v(a, "H86", "US 1885–1984"), "H86 CAC": v(k, "H86", FENETRE_CAC), "H84": v(c, "H84", "épisodes US 1885–1984"), **{f"H49 {f}": v(h, "H49", f) for f in ZIPS}}


def tableau(obs: dict, sims: dict[str, pd.DataFrame], analyse: str) -> pd.DataFrame:
    return pd.DataFrame([{"analyse": analyse, "mesure": x, "observe": v, **{f"{k}_moyenne": s[x].mean() for k, s in sims.items()}, **{f"{k}_q05": s[x].quantile(e48.NIVEAU) for k, s in sims.items()},
                          **{f"{k}_q95": s[x].quantile(1 - e48.NIVEAU) for k, s in sims.items()}, **{f"{k}_p_bas": e48.p_negatif(v, s[x]) for k, s in sims.items()}} for x, v in obs.items()])


def principal(us: dict[str, pd.Series], cible: float, n: int, ex: ProcessPoolExecutor, retenus: dict) -> dict[str, pd.DataFrame]:
    """Résultat principal, {fichier: tableau} : épisodes, nuls ajustés sur la réserve (D19), verdicts de H86 et de H84."""
    monde = {f: (r, cible) for f, r in us.items()}
    ep = episodes(monde)
    if ep.empty:
        raise RuntimeError("Aucun épisode dans la réserve américaine : avenant écrit requis.")
    obs, (sims, par) = mesures(ep, tuple(us)), nuls(monde, {f: r.to_numpy() for f, r in us.items()}, n, (GRAINE, 1), ex)
    lo, hi = intervalle_moyenne(ep.effet_timing, *retenus["H86 US"])
    rlo, rhi = (float(x[0]) for x in e45.intervalle(pd.DataFrame({"point": [obs["rho"]], "n": [len(ep)]}), *retenus["H84"])) if len(ep) > 3 else (np.nan, np.nan)
    n_f = ep.groupby("marche").size().reindex(list(us), fill_value=0)
    return {"episodes": ep, "nuls": tableau(obs, sims, "US, nuls ajustés sur la réserve"), "ajustements": par, "verdict": pd.DataFrame([{
        "H86": verdict(obs, sims, lo, hi), "effet_moyen": obs["moyenne"], "ic_bas": lo, "ic_haut": hi, "effet_sans_frais": obs["moyenne_sans_frais"], "episodes": len(ep), "H84": verdict_h84(obs["rho"], sims),
        "rho": obs["rho"], "rho_ic_bas": rlo, "rho_ic_haut": rhi, "fenetres_non_rapportees_seules": " ; ".join(n_f.index[n_f < MIN_EPISODES]),
        "ajustements_a_la_borne": " ; ".join(f"{x.nul} {x.fenetre} ({x.a_la_borne})" for x in par.itertuples() if x.a_la_borne)}])}


def secondaires(us: dict[str, pd.Series], cac: pd.Series, spx: np.ndarray, cible: float, n: int, retenus: dict) -> dict:
    """{nom: calcul}, chaque calcul rendant {fichier: tableau}. Indépendants : une erreur dans l'un n'arrête pas les autres."""
    monde, m_cac = {f: (r, cible) for f, r in us.items()}, {FENETRE_CAC: (cac, cible_entrainement(cac.loc[:FIN_TRAIN]))}

    def parametres_1990(ex):
        sims, par = nuls(monde, {f: spx for f in us}, n, (GRAINE, 2), ex)
        return {"nuls_1990_2007": tableau(mesures(episodes(monde), tuple(us)), sims, "US, paramètres 1990–2007"), "ajustements_1990_2007": par}

    def cac_40(ex):
        ep = episodes(m_cac)
        if ep.empty:
            raise RuntimeError("aucun épisode")
        o, (sims, par) = mesures(ep, (FENETRE_CAC,)), nuls(m_cac, {FENETRE_CAC: cac.to_numpy()}, n, (GRAINE, 3), ex)
        lo, hi = intervalle_moyenne(ep.effet_timing, *retenus["H86 CAC"])
        return {"cac_episodes": ep, "cac_nuls": tableau(o, sims, f"{FENETRE_CAC}, nuls ajustés sur sa série"), "cac_ajustements": par,
                "cac_resume": pd.DataFrame([{"effet_moyen": o["moyenne"], "ic_bas": lo, "ic_haut": hi, "effet_sans_frais": o["moyenne_sans_frais"], "episodes": len(ep), "sigma_cible": m_cac[FENETRE_CAC][1]}])}

    def cac_1990(ex):
        sims, par = nuls(m_cac, {FENETRE_CAC: cac.loc[:FIN_TRAIN].to_numpy()}, n, (GRAINE, 4), ex)
        return {"cac_nuls_1990_2007": tableau(mesures(episodes(m_cac), (FENETRE_CAC,)), sims, f"{FENETRE_CAC}, paramètres 1990–2007"), "cac_ajustements_1990_2007": par}

    return {"H49": lambda ex: {"h49": pd.DataFrame([{"fenetre": f, **h49(r, cible, *retenus[f"H49 {f}"])} for f, r in us.items()])},
            "CAC 40": cac_40, "paramètres 1990–2007": parametres_1990, "CAC 40, paramètres 1990–2007": cac_1990}


def enregistrer(tables: dict[str, pd.DataFrame]) -> None:
    for nom, t in tables.items():
        t.to_csv(SORTIE / f"e15_{nom}.csv", index=False)


# ---------- Répétition sur fausses réserves ----------

def fausse_reserve(biais: float, graine: tuple) -> tuple[dict[str, pd.Series], pd.Series]:
    """Rendements du GJR 1990–2007 aux longueurs réelles. `biais` ajoute, chaque jour, biais × (exposition moyenne − exposition du jour) :
    positif, le marché monte quand le ciblage est peu investi (le timing coûte) ; négatif, l'inverse."""
    rng, us = np.random.default_rng(graine), {}
    for nom, (T, debut, fin) in STRUCTURE.items():
        a, b = pd.Timestamp(debut), pd.Timestamp(fin)
        x, cible = e45.simuler("GJR corrigé", "SPX", T, 1, rng)
        jours, x = a + pd.to_timedelta(np.linspace(0, (b - a).days, T).astype(int), unit="D"), pd.Series(x[0])
        pos = (cible / np.sqrt(x.pow(2).ewm(span=FENETRE_VOL).mean() * 252)).clip(upper=1.0).shift(2).fillna(1.0)
        us[nom] = pd.Series((x + biais * (pos.mean() - pos)).to_numpy(), index=jours)
    j = pd.bdate_range("1990-03-02", e46.FIN)
    return us, pd.Series(e45.simuler("GJR corrigé", "DAX", len(j), 1, rng)[0][0], index=j)


def repetition(par_monde: int = 40, n: int = 300) -> None:
    """Le code du lancement, sur des réserves inventées : verdicts attendus dans trois mondes."""
    cible = e45.entrainement("SPX")[1]
    retenus, lignes, t0, i = intervalles_retenus(), [], time.time(), 0
    with ProcessPoolExecutor(max_workers=PROCESSUS) as ex:
        for m, (nom, biais) in enumerate((("aucun effet", 0.0), ("le timing coûte", 0.010), ("le timing aide", -0.010))):
            for k in range(par_monde):
                us, _ = fausse_reserve(biais, (GRAINE, 9, m, k))
                i += 1
                try:
                    v = principal(us, cible, n, ex, retenus)["verdict"].iloc[0]
                except RuntimeError as e:
                    v = {"H86": f"arrêt : {e}", "effet_moyen": np.nan}
                lignes.append({"monde": nom, "verdict": v["H86"].split(" :")[0], "effet_moyen": v["effet_moyen"]})
                if i % 10 == 0:
                    print(f"  répétition : {i}/{3 * par_monde} ({time.time() - t0:.0f} s, reste ~{(time.time() - t0) / i * (3 * par_monde - i):.0f} s)", flush=True)
    d = pd.DataFrame(lignes)
    t = d.groupby(["monde", "verdict"], sort=False).agg(fausses_reserves=("verdict", "size"), effet_moyen=("effet_moyen", "mean")).reset_index()
    t.to_csv(SORTIE / "e15_repetition.csv", index=False)
    print(t.round(3).to_string(index=False))


# ---------- Lancement ----------

def garde_fou_e48() -> None:
    """Avant toute lecture : le code redonne l'effet moyen publié d'E48 sur les sept indices déjà vus."""
    d = {m: s for m, s in e21.donnees(e46.FIN).items() if m != e46.DOUBLON}
    e48.verifier("effet moyen d'E48", episodes(d).effet_timing.mean(), pd.read_csv(SORTIE / "e48_verdict.csv").moyenne[0])


def meme_principal(tables: dict[str, pd.DataFrame]) -> None:
    """Reprise : le résultat principal déjà enregistré doit être retrouvé (1e-9)."""
    for nom, x in tables.items():
        chemin = SORTIE / f"e15_{nom}.csv"
        if chemin.exists():
            pd.testing.assert_frame_equal(pd.read_csv(chemin), pd.read_csv(io.StringIO(x.to_csv(index=False))), rtol=1e-9, atol=1e-12, obj=f"résultat principal, {nom}")


def lancer(reprise: bool) -> None:
    if raisons := refus(reprise):
        sys.exit("Test final refusé, aucune réserve lue : " + " ; ".join(raisons) + ".")
    retenus, (spx, cible, *_) = intervalles_retenus(), e45.entrainement("SPX")
    garde_fou_e48()
    textes = textes_bruts()                            # empreintes, puis format sur le texte brut : un échec ici ne consomme pas la lecture
    if echecs := [k for k, ok in controler_format(textes).items() if not ok]:
        sys.exit("Test final refusé, aucun rendement lu : format inattendu (" + " ; ".join(echecs) + ").")
    if reprise:
        noter("reprise après une panne technique")
    else:
        LECTURE.write_text("\n".join(["Test final E15 : une seule lecture de la réserve.", *identite()]) + "\n")
        noter("réserve lue")
    us, cac = lire_reserve(textes)
    with ProcessPoolExecutor(max_workers=PROCESSUS) as ex:
        tables = principal(us, cible, N_SIMULATIONS, ex, retenus)
    if reprise:
        meme_principal(tables)
    enregistrer(tables)
    noter("résultat principal enregistré")
    print(tables["verdict"].T.to_string()); print(tables["nuls"].round(4).to_string(index=False), flush=True)
    erreurs = []
    for nom, calcul in secondaires(us, cac, spx, cible, N_SIMULATIONS, retenus).items():
        try:
            with ProcessPoolExecutor(max_workers=PROCESSUS) as ex:      # un groupe de processus par secondaire : une panne ne contamine pas le suivant
                tables = calcul(ex)
            enregistrer(tables)
            print(f"\n{nom}"); print("\n".join(x.round(4).to_string(index=False) for k, x in tables.items() if "episodes" not in k), flush=True)
        except Exception as e:
            erreurs.append(nom); noter(f"ERREUR dans un secondaire, {nom} : {type(e).__name__}, {e}")
            print(f"\nERREUR dans un secondaire, {nom} : {type(e).__name__}, {e}", flush=True)
    noter("terminé avec erreurs : " + " ; ".join(erreurs) if erreurs else "terminé sans erreur")


def main() -> None:
    commande = sys.argv[1] if len(sys.argv) > 1 else ""
    if commande == "repetition":
        repetition()
    elif commande == "format":
        print("\n".join(f"{'conforme ' if ok else 'ÉCHEC    '} {k}" for k, ok in controler_format(textes_bruts()).items()))
    elif commande in ("", "reprise"):
        lancer(commande == "reprise")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

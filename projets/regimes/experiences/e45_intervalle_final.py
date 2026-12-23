"""E45 — Quel intervalle de confiance pour le test final ? Couverture sur données SIMULÉES (NP-54, FAI-48). 0 essai.
Protocole : docs/protocoles/E45_intervalle_final.md (lancement REFUSÉ tant que la ligne de statut porte « en attente
de la validation »).

Mondes : GARCH, GJR (E21) et bootstrap stationnaire (blocs de 250 jours) des rendements d'ENTRAÎNEMENT 1990–2007.
Longueurs : celles des réserves (structure gelée, aucun rendement lu). Vraie valeur d'un monde = moyenne de la
statistique sur toutes ses histoires de même longueur. Couverture = part des histoires dont l'intervalle la contient.
Choix, un par hypothèse ET par fenêtre : (famille, facteur d'élargissement) le plus court dont la couverture atteint 90 %
dans tous ses mondes, sur la première moitié des histoires ; contrôle sur la seconde.

    python -m experiences.e45_intervalle_final essai   # 4 histoires par cellule : durée seulement, aucune couverture
    python -m experiences.e45_intervalle_final         # lancement (après validation)
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr, t as student

from experiences import e21_choc_protection as e21
from experiences import e46_timing_vitesse as e46
from experiences import simulateur_final as final
from experiences.e00_anticipation import DEBUT_TRAIN, FIN_TRAIN, SORTIE
from experiences.e12_placebo_vol import rendements_nets
from experiences.puissance_finale import BLOC_MOYEN, JOURS_1885_1925, JOURS_1926_1984, positions
from outils.puissance import indices_bootstrap
from outils.risque import _k, drawdowns

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E45_intervalle_final.md"
GRAINE, N, LOT, N_BOOT, BLOC, Z = 20270101, 1000, 25, 400, 60, 1.959964
SEUIL, FACTEURS = 0.90, (1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0)
JOURS_CAC = 4850                                       # 2008–2026, ordre de grandeur ; le fichier du CAC n'est pas lu
FENETRES = {"US 1926–1984": ("SPX", JOURS_1926_1984), "US 1885–1925": ("SPX", JOURS_1885_1925),
            "CAC 2008–2026": ("DAX", JOURS_CAC)}       # marché dont l'entraînement sert de modèle
MONDES = ("GARCH", "GJR", "bootstrap")
RHO_FORT, EPISODES_FORT = 0.5, 31                      # monde où la relation d'H84 existe (31 épisodes : NP-35)
CHEMIN, CORRELATION = ("percentile", "stationnaire", "centre"), ("percentile", "fisher")


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


# ---------- Mondes ----------

@lru_cache(maxsize=None)
def entrainement(marche: str) -> tuple[np.ndarray, float, dict, dict]:
    ret, cible = e21.donnees(FIN_TRAIN)[marche]
    r = ret.loc[DEBUT_TRAIN:FIN_TRAIN].to_numpy()
    return r, cible, e21.ajuster(r, False), e21.ajuster(r, True)


@lru_cache(maxsize=None)
def entrainement_corrige(marche: str) -> tuple[dict, dict]:
    r = entrainement(marche)[0]
    return final.ajuster(r, False), final.ajuster(r, True)


def simuler(monde: str, marche: str, T: int, n: int, rng) -> tuple[np.ndarray, float]:
    """Les mondes « … corrigé » viennent du simulateur du test final (E45c) ; les autres restent ceux d'E45."""
    r, cible, garch, gjr = entrainement(marche)
    if monde.endswith("corrigé"):
        garch, gjr = entrainement_corrige(marche)
        return final.simuler(garch if monde.startswith("GARCH") else gjr, T, n, rng, 1.5 if "agité" in monde else 1.0), cible
    if monde == "bootstrap":
        return r[indices_bootstrap(len(r), BLOC_MOYEN, n, rng, stationnaire=True, longueur=T)], cible
    x = e21.simuler(garch if monde == "GARCH" else gjr, T, n, rng)
    return (1.5 * x if monde == "GJR agité" else x), cible     # « agité » : volatilité × 1,5, σ* inchangé (contrôle)


# ---------- Mesures de chemin : H49 (ciblage − buy & hold), H55 v2 (deux vitesses − ciblage réduit) ----------

def cdar(r: np.ndarray) -> np.ndarray:
    """outils.risque.cdar à 95 %, par tri partiel (trois fois plus rapide ; égalité testée)."""
    k = _k(r.shape[-1], 0.95)
    return np.partition(drawdowns(r), k - 1, axis=-1)[:, :k].mean(axis=-1)


def series(r: np.ndarray, cible: float) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """{hypothèse: (rendements nets de la règle, de sa référence)}, matrices (histoires, jours)."""
    p = positions(r, cible)
    vol, deux = rendements_nets(p["ciblage"], r), rendements_nets(p["ciblage_tendance"], r)
    k = p["ciblage_tendance"].mean(1, keepdims=True) / p["ciblage"].mean(1, keepdims=True)      # exposition égale (E44)
    return {"H49": (vol, r), "H55 v2": (deux, k * vol)}


def bornes(rep: np.ndarray, point: float, prefixe: str) -> dict:
    lo, hi = np.quantile(rep, [0.025, 0.975])
    return {f"{prefixe}_bas": lo, f"{prefixe}_haut": hi, f"{prefixe}_et": rep.std(ddof=1), "point": point}


def lot_chemin(monde: str, fenetre: str, n: int, graine: tuple, hypotheses: tuple = ("H49", "H55 v2")) -> list[dict]:
    marche, T = FENETRES[fenetre]
    rng, lignes = np.random.default_rng(graine), []
    s = series(*simuler(monde, marche, T, n, rng))
    for i in range(n):
        idx = {"blocs": indices_bootstrap(T, BLOC, N_BOOT, rng),
               "stationnaire": indices_bootstrap(T, BLOC_MOYEN, N_BOOT, rng, stationnaire=True)}
        for h in hypotheses:
            a, b = s[h]
            point = float((cdar(a[i:i + 1]) - cdar(b[i:i + 1]))[0])
            ligne = {"hypothese": h, "monde": monde, "fenetre": fenetre}
            for nom, x in idx.items():
                ligne.update(bornes(cdar(a[i][x]) - cdar(b[i][x]), point, nom))
            lignes.append(ligne)
    return lignes


def graine_bootstrap(graine: int) -> tuple[int, int]:
    """Distincte de celle d'e21.mondes (graine + gjr) : sinon le bootstrap reprendrait les tirages du monde simulé."""
    return graine, 1


def lot_conjoint(gjr: bool, n: int, graine: int) -> list[dict]:
    """Contrôle des intervalles déjà publiés : écart moyen sur 7 marchés liés, 2008–2026, blocs de 60 jours."""
    d = {m: x for m, x in e21.donnees(FIN_TRAIN).items() if m != e46.DOUBLON}
    sims = e21.mondes(d, gjr, n, graine, pd.bdate_range("2008-01-01", periods=JOURS_CAC))
    rng, lignes, s = np.random.default_rng(graine_bootstrap(graine)), [], []
    for r, _, cible in sims.values():
        p = positions(r, cible)
        vol = rendements_nets(p["ciblage"], r)
        s.append({"ciblage − buy & hold": (vol, r), "deux vitesses − ciblage": (rendements_nets(p["ciblage_tendance"], r), vol)})
    for i in range(n):
        x = indices_bootstrap(JOURS_CAC, BLOC, N_BOOT, rng)
        for h in s[0]:
            ecart = lambda f: np.mean([cdar(f(m[h][0][i])) - cdar(f(m[h][1][i])) for m in s], axis=0)
            lignes.append({"hypothese": h, "monde": "GJR" if gjr else "GARCH", "fenetre": "7 marchés 2008–2026",
                           **bornes(ecart(lambda v: v[x]), float(ecart(lambda v: v[None, :])[0]), "blocs")})
    return lignes


# ---------- Corrélation par épisode : H84 ----------

def rho_bootstrap(x: np.ndarray, y: np.ndarray, rng) -> np.ndarray:
    """Spearman sur des épisodes rééchantillonnés (ex æquo au rang moyen)."""
    idx = rng.integers(0, len(x), size=(N_BOOT, len(x)))
    a, b = rankdata(x[idx], axis=1), rankdata(y[idx], axis=1)
    a, b = a - a.mean(1, keepdims=True), b - b.mean(1, keepdims=True)
    return (a * b).sum(1) / np.sqrt((a ** 2).sum(1) * (b ** 2).sum(1))


def ligne_rho(x, y, monde: str, rng) -> dict:
    return {"hypothese": "H84", "monde": monde, "fenetre": "épisodes US 1885–1984", "n": len(x),
            **bornes(rho_bootstrap(np.asarray(x), np.asarray(y), rng), float(spearmanr(x, y).statistic), "blocs")}


def lot_rho(monde: str, n: int, graine: tuple) -> list[dict]:
    rng = np.random.default_rng(graine)
    if monde == "relation forte":
        z = rng.standard_normal((n, EPISODES_FORT))
        r = 2 * np.sin(np.pi * RHO_FORT / 6)                                   # Pearson donnant ce Spearman
        y = r * z + np.sqrt(1 - r ** 2) * rng.standard_normal(z.shape)
        return [ligne_rho(a, b, monde, rng) for a, b in zip(z, y)]
    parts = []
    for debut, fin, T in (("1885-02-17", "1925-12-31", JOURS_1885_1925), ("1926-07-01", "1984-12-31", JOURS_1926_1984)):
        a, b = pd.Timestamp(debut), pd.Timestamp(fin)
        jours = a + pd.to_timedelta(np.linspace(0, (b - a).days, T).astype(int), unit="D")      # même nombre de séances
        parts.append((*simuler(monde, "SPX", T, n, rng), jours))
    lignes = []
    for i in range(n):
        ep = pd.concat([e46.episodes(pd.Series(r[i], index=j), c, "US") for r, c, j in parts], ignore_index=True)
        lignes.append(ligne_rho(ep.vitesse, ep.effet_timing, monde, rng))
    return lignes


# ---------- Intervalles, couverture, choix ----------

def intervalle(d: pd.DataFrame, famille: str, c: float) -> tuple[pd.Series, pd.Series]:
    """Élargi d'un facteur c : autour de son propre centre (percentiles), de l'estimation (centre), ou en z (Fisher)."""
    if famille in ("percentile", "stationnaire"):
        q = "blocs" if famille == "percentile" else "stationnaire"
        m, l = (d[f"{q}_haut"] + d[f"{q}_bas"]) / 2, (d[f"{q}_haut"] - d[f"{q}_bas"]) / 2
        return m - c * l, m + c * l
    if famille == "centre":
        return d.point - c * Z * d.blocs_et, d.point + c * Z * d.blocs_et
    if famille == "basique":                           # rapporté, jamais éligible (FAI-48)
        return 2 * d.point - d.blocs_haut, 2 * d.point - d.blocs_bas
    if famille == "student":                           # moyenne de n épisodes (E45b)
        e = c * student.ppf(0.975, d.n - 1) * d.erreur_type
        return d.point - e, d.point + e
    z, e = np.arctanh(d.point), c * Z * np.sqrt((1 + d.point ** 2 / 2) / (d.n - 3))              # Bonett et Wright 2000
    return np.tanh(z - e), np.tanh(z + e)


def couvertures(d: pd.DataFrame, familles: tuple, facteurs=FACTEURS) -> pd.DataFrame:
    """Une ligne par cellule (hypothèse, monde, fenêtre), famille et facteur ; moitiés « choix » et « contrôle »."""
    lignes = []
    for cle, g in d.groupby(["hypothese", "monde", "fenetre"], sort=False):
        vrai, moitie = g.point.mean(), np.arange(len(g)) < len(g) // 2
        for f in familles:
            for c in facteurs:
                lo, hi = intervalle(g, f, c)
                ok = ((lo <= vrai) & (vrai <= hi)).to_numpy()
                lignes.append({**dict(zip(("hypothese", "monde", "fenetre"), cle)), "famille": f, "facteur": c, "histoires": len(g),
                               "vraie_valeur": vrai, "ecart_type_vrai": g.point.std(), "ecart_type_bootstrap": g.blocs_et.mean(),
                               "couverture_choix": ok[moitie].mean(), "couverture_controle": ok[~moitie].mean(),
                               "largeur": (hi - lo).mean(), "exclut_zero": ((lo > 0) | (hi < 0)).mean()})
    return pd.DataFrame(lignes)


def choisir(t: pd.DataFrame) -> dict:
    """Le plus court (largeur relative au percentile simple, en moyenne sur les mondes) couvrant au moins 90 % partout."""
    cellule = ["hypothese", "monde", "fenetre"]
    ref = t[(t.famille == "percentile") & (t.facteur == 1)].set_index(cellule).largeur
    t = t.assign(relative=t.largeur.to_numpy() / ref.loc[pd.MultiIndex.from_frame(t[cellule])].to_numpy())
    b = t.groupby(["famille", "facteur"]).agg(pire_choix=("couverture_choix", "min"), pire_controle=("couverture_controle", "min"),
                                              largeur_relative=("relative", "mean")).reset_index()
    ok = b[b.pire_choix >= SEUIL]
    if ok.empty:
        return {"famille": "aucune", "facteur": np.nan, "statut": "aucun intervalle de la grille : avenant requis"}
    v = ok.loc[ok.largeur_relative.idxmin()].to_dict()
    tolerance = SEUIL - 2 * np.sqrt(SEUIL * (1 - SEUIL) / (t.histoires.min() / 2))
    return {**v, "statut": "retenu" if v["pire_controle"] >= tolerance else "échec du contrôle : avenant requis"}


def choix_par_mesure(t: pd.DataFrame) -> pd.DataFrame:
    """Un choix par hypothèse et par fenêtre, avec le nom à citer dans le préenregistrement."""
    lignes = []
    for (h, f), g in t.groupby(["hypothese", "fenetre"], sort=False):
        v = choisir(g)
        nom = (f"intervalle à couverture simulée d'au moins 90 % ({v['famille']} ×{v['facteur']:g})".replace(".", ",")
               if v["statut"] == "retenu" else "")
        lignes.append({"hypothese": h, "fenetre": f, **v, "nom": nom})
    return pd.DataFrame(lignes)


def taches(n: int) -> list[tuple]:
    """(fonction, arguments) ; une graine distincte par lot."""
    lots, out = [min(LOT, n - a) for a in range(0, n, LOT)], []
    cellules = [(lot_chemin, (m, f)) for f in FENETRES for m in MONDES] + [(lot_chemin, ("GJR agité", "US 1926–1984"))] + \
               [(lot_rho, (m,)) for m in (*MONDES, "relation forte")]
    for k, (f, a) in enumerate(cellules):
        out += [(f, (*a, m, (GRAINE, k, i))) for i, m in enumerate(lots)]
    return out + [(lot_conjoint, (g, m, GRAINE + 1000 * (1 + g) + 2 * i)) for g in (False, True) for i, m in enumerate(lots)]


def lancer(n: int) -> pd.DataFrame:
    t0, tout = time.time(), taches(n)
    with ProcessPoolExecutor(max_workers=4) as ex:
        f = [ex.submit(g, *a) for g, a in tout]
        for i, x in enumerate(as_completed(f), 1):
            x.result()
            if i % 20 == 0 or i == len(f):
                print(f"  lot {i}/{len(f)} ({time.time() - t0:.0f} s, reste ~{(time.time() - t0) / i * (len(f) - i):.0f} s)", flush=True)
        return pd.DataFrame([l for x in f for l in x.result()])


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "essai":
        t0 = time.time()
        d = lancer(4)
        s = time.time() - t0
        print(f"{len(d)} lignes, valeurs manquantes : {int(d[['point', 'blocs_bas', 'blocs_et']].isna().sum().sum())} ; {s:.0f} s "
              f"pour 4 histoires par cellule, soit au plus ~{s * N / 4 / 60:.0f} min pour {N} (ajustements GARCH compris)")
        return
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E45 non validé : lancement refusé (voir docs/protocoles/E45_intervalle_final.md).")
    d = lancer(N)
    lie = d.monde != "GJR agité"
    chemin = couvertures(d[lie & d.fenetre.isin(FENETRES)], CHEMIN)
    rho = couvertures(d[d.hypothese == "H84"], CORRELATION)
    controle = pd.concat([couvertures(d[~lie], CHEMIN),
                          couvertures(d[(d.hypothese != "H84")], ("basique",), (1.0,)),
                          couvertures(d[d.fenetre == "7 marchés 2008–2026"], ("percentile",), (1.0, 1.5))])
    choix = choix_par_mesure(pd.concat([chemin, rho]))
    pd.concat([chemin.assign(role="choix"), rho.assign(role="choix"), controle.assign(role="contrôle déclaré")]).to_csv(
        SORTIE / "e45_couverture.csv", index=False)
    choix.to_csv(SORTIE / "e45_choix.csv", index=False)
    for t in (chemin, rho, controle):
        print(t[t.facteur.isin((1.0, 1.5, 2.0))].drop(columns=["histoires"]).round(3).to_string(index=False))
    print(choix.round(3).to_string(index=False))


if __name__ == "__main__":
    main()

"""E13 — Rendement total et cash rémunéré : une conclusion s'inverse-t-elle ? (revue critique FAI-02, NP-14, H56)

Protocole : docs/protocoles/E13_rendement_total.md. Le lancement est REFUSÉ tant que la ligne de statut du
protocole porte « en attente de la validation ».

Positions inchangées (calculées sur les indices de prix, comme E04/E09/E10). Seuls les rendements appliqués
changent : rendement total pour la part investie (S&P 500 : ^SP500TR ; Nasdaq-100 : indice de prix, faute de
série en rendement total) et taux sans risque quotidien (Kenneth French, RF, 1985 et après) pour la part en cash.

    python -m experiences.e13_rendement_total controle   # structure des données (aucune performance)
    python -m experiences.e13_rendement_total             # lancement (après validation)
"""
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from experiences.e00_anticipation import COUT, DEBUT_TEST, FIN_TEST, FIN_TRAIN, SORTIE, ic_ecart_sharpe
from experiences.e03_placebo import GRAINE, metriques
from experiences.e04_reference import BLOCS_SHARPE, appliquer, charger_prix, ic_ecart_drawdown
from experiences.e09_replication import FIN_E09, JM, VOL, charger_marche, poids, verdict_h9
from experiences.e10_jm_vol import JMVOL
from experiences.e12_placebo_vol import ALPHA, BLOC_PLACEBO, N_PLACEBOS, SEUIL_RANG, part_battue, placebos
from experiences.marches import EN_TETES, lire_yahoo, url
from outils.risque import cdar
from veille.config import RACINE
from veille.http import obtenir

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E13_rendement_total.md"
RESERVE = RACINE / "data" / "reserve"
DEBUT_RF = "19850101"                  # avant : réserve du test final (E15), jamais lue ici
BH = "0 · Buy & hold"
STRATEGIES = (VOL, JM, JMVOL)
COMPARAISONS = ((JM, VOL, "H9"), (JMVOL, VOL, "H47"), (VOL, BH, "vol − buy & hold"))
TR = {"SPX": "^SP500TR"}               # pas de Nasdaq-100 en rendement total gratuit (^NDXT est un autre indice)


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


# ---------- Données ----------

def lignes_rf(texte: str) -> list[tuple[str, str]]:
    """(date, RF) pour les dates ≥ 1985 SEULEMENT : les lignes antérieures sont écartées avant toute conversion."""
    sortie = []
    for l in texte.splitlines():
        champs = l.split(",")
        if l[:8].strip().isdigit() and len(champs) >= 5 and l[:8] >= DEBUT_RF:
            sortie.append((l[:8], champs[4].strip()))
    return sortie


def charger_rf() -> pd.Series:
    """Rendement quotidien du cash (bons du Trésor US à 1 mois, en fraction), 1985 et après."""
    fichier = sorted(RESERVE.glob("F-F_Research_Data_Factors_daily_*.zip"))[-1]
    with zipfile.ZipFile(fichier) as z:
        texte = z.read(z.namelist()[0]).decode("latin-1")
    l = lignes_rf(texte)
    return pd.Series([float(v) / 100 for _, v in l], index=pd.to_datetime([d for d, _ in l], format="%Y%m%d"))


def rendement_actif(code: str, dates: pd.DatetimeIndex, ret_prix: pd.Series) -> pd.Series:
    if code not in TR:
        return ret_prix.reindex(dates)
    close = lire_yahoo(obtenir(url(TR[code]), pause=2.0, en_tetes=EN_TETES))["close"].dropna()
    return close.pct_change().reindex(dates)


def cash_aligne(rf: pd.Series, dates: pd.DatetimeIndex) -> tuple[pd.Series, int]:
    """RF sur les dates du marché ; trous et fin de série remplis par le dernier taux connu (causal)."""
    aligne = rf.reindex(rf.index.union(dates)).ffill().reindex(dates)
    return aligne, int((~dates.isin(rf.index)).sum())


def donnees_marche(code: str) -> tuple[pd.DataFrame, str]:
    return (charger_prix(), FIN_TEST) if code == "NDX" else (charger_marche(code), FIN_E09)


# ---------- Calculs ----------

def rendements_avec_cash(pos, r_actif, rf, cout: float = COUT) -> np.ndarray:
    """pos × rendement de l'actif + (1 − pos) × rendement du cash − |Δpos| × coût ; ligne par ligne si matrice."""
    pos = np.atleast_2d(pos)
    return pos * r_actif + (1 - pos) * rf - np.abs(np.diff(pos, axis=1, prepend=0.0)) * cout


def statut_ic(bas: float, haut: float) -> str:
    return "> 0" if bas > 0 else "< 0" if haut < 0 else "contient 0"


def ligne_ecart(r1, r2) -> dict:
    l = {}
    l["ecart_dd"], l["dd_ic_bas"], l["dd_ic_haut"] = ic_ecart_drawdown(r1, r2)
    for bloc in BLOCS_SHARPE:
        s = ic_ecart_sharpe(pd.Series(r1), pd.Series(r2), bloc=bloc, graine=GRAINE)
        l["ecart_sharpe"], l[f"sh_ic_bas_{bloc}"], l[f"sh_ic_haut_{bloc}"] = s
    return l


def reference_publiee(code: str, a: str, b: str) -> pd.Series:
    if (a, b) == (JMVOL, VOL):
        d = pd.read_csv(SORTIE / "e10_ecarts.csv").query("marche == @code")
    elif code == "NDX":
        d = pd.read_csv(SORTIE / "e04_ecarts.csv")
    else:
        d = pd.read_csv(SORTIE / "e09_ecarts.csv").query("marche == @code")
    return d.query("variante == @a and reference == @b and cout_pb == 10").iloc[0]


def comparer(code: str, nom: str, a: str, b: str, nouveau: dict, ancien: pd.Series) -> list[dict]:
    """Une ligne par contrôle : statut de l'IC de drawdown, de Sharpe (20 j) et, pour H9/H47, le verdict."""
    ctl = [("IC drawdown", statut_ic(ancien.dd_ic_bas, ancien.dd_ic_haut), statut_ic(nouveau["dd_ic_bas"], nouveau["dd_ic_haut"])),
           ("IC Sharpe (20 j)", statut_ic(ancien.sh_ic_bas_20, ancien.sh_ic_haut_20),
            statut_ic(nouveau["sh_ic_bas_20"], nouveau["sh_ic_haut_20"]))]
    if nom in ("H9", "H47"):
        ctl.append(("verdict " + nom, verdict_h9(ancien), verdict_h9(pd.Series(nouveau))))
    return [{"marche": code, "comparaison": f"{a} − {b}", "controle": c, "avant": av, "apres": ap, "change": av != ap}
            for c, av, ap in ctl]


def verdict_h56(controles: pd.DataFrame) -> str:
    return "réfutée" if controles["change"].any() else "non réfutée"


def evaluer(code: str, rf: pd.Series) -> tuple[list, list, list]:
    prix, fin = donnees_marche(code)
    r = prix["ret"].loc[DEBUT_TEST:fin]
    dates = r.index
    w = poids(prix, fin)
    pos = {BH: np.ones(len(r)), **{n: appliquer(w[n], r) for n in STRATEGIES}}
    actif = rendement_actif(code, dates, prix["ret"])
    cash, prolonges = cash_aligne(rf, dates)
    if actif.isna().any():
        raise ValueError(f"{code} : {int(actif.isna().sum())} dates sans rendement de l'actif")
    garde_fou(code, pos, r)
    series = {n: rendements_avec_cash(p, actif.values, cash.values)[0] for n, p in pos.items()}
    metr = [{"marche": code, "variante": n, **{k: float(v[0]) for k, v in metriques(s[None, :], dates).items()},
             "cash_prolonge_jours": prolonges, "actif": TR.get(code, "indice de prix")} for n, s in series.items()]
    controles, ecarts = [], []
    for a, b, nom in COMPARAISONS:
        nouveau = ligne_ecart(series[a], series[b])
        ecarts.append({"marche": code, "comparaison": nom, "variante": a, "reference": b, **nouveau})
        controles += comparer(code, nom, a, b, nouveau, reference_publiee(code, a, b))
    plac = rendements_avec_cash(placebos(pos[VOL], N_PLACEBOS, BLOC_PLACEBO, np.random.default_rng(GRAINE)),
                                actif.values, cash.values)
    part = part_battue(cdar(series[VOL], ALPHA), cdar(plac, ALPHA))
    avant = bool(pd.read_csv(SORTIE / "e12_rangs.csv").set_index("marche").loc[code, "soutient"])
    controles.append({"marche": code, "comparaison": "ciblage contre ses placebos (E12)", "controle": "soutient H48",
                      "avant": str(avant), "apres": str(part >= SEUIL_RANG), "change": avant != (part >= SEUIL_RANG),
                      "part_battue": part})
    return metr, ecarts, controles


def garde_fou(code: str, pos: dict, r: pd.Series) -> None:
    """Sans dividendes et avec un cash à 0 %, la chaîne redonne les chiffres publiés par E04 ou E09 (1e-9)."""
    pub = pd.read_csv(SORTIE / ("e04_reference.csv" if code == "NDX" else "e09_metriques.csv"))
    if code != "NDX":
        pub = pub.query("marche == @code")
    pub = pub.query("cout_pb == 10").set_index("variante")
    for n, p in pos.items():
        m = metriques(rendements_avec_cash(p, r.values, 0.0), r.index)
        for cle in ("drawdown_max", "sharpe"):
            assert abs(m[cle][0] - pub.loc[n, cle]) < 1e-9, f"garde-fou {code} : {n} {cle}"


def controle_donnees() -> None:
    """Structure seulement, plus la cohérence TR / prix sur l'ENTRAÎNEMENT (pas de performance sur le test)."""
    rf = charger_rf()
    print(f"RF : {rf.index[0].date()} → {rf.index[-1].date()} ({len(rf)} jours, 1985 et après)")
    for code in ("NDX", "SPX"):
        prix, fin = donnees_marche(code)
        dates = prix["ret"].loc[DEBUT_TEST:fin].index
        actif = rendement_actif(code, dates, prix["ret"])
        _, prolonges = cash_aligne(rf, dates)
        print(f"{code} : {len(dates)} séances de test, {int(actif.isna().sum())} sans rendement de l'actif, "
              f"{prolonges} avec le cash prolongé ({TR.get(code, 'indice de prix')})")
        if code in TR:
            ent = prix["ret"].loc[:FIN_TRAIN].index
            tr = rendement_actif(code, ent, prix["ret"]).dropna()
            p = prix["ret"].reindex(tr.index)
            print(f"   entraînement {tr.index[0].date()} → {tr.index[-1].date()} : corrélation {np.corrcoef(tr, p)[0, 1]:.6f}, "
                  f"dividende implicite {252 * (tr - p).mean():.2%} par an")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "controle":
        controle_donnees()
        return
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E13 non validé : lancement refusé (voir docs/protocoles/E13_rendement_total.md).")
    rf = charger_rf()
    metr, ecarts, controles = [], [], []
    for k, code in enumerate(("NDX", "SPX"), 1):
        m, e, c = evaluer(code, rf)
        metr += m
        ecarts += e
        controles += c
        print(f"{k}/2 marchés faits ({code})", flush=True)
    metr, ecarts, controles = pd.DataFrame(metr), pd.DataFrame(ecarts), pd.DataFrame(controles)
    metr.to_csv(SORTIE / "e13_metriques.csv", index=False)
    ecarts.to_csv(SORTIE / "e13_ecarts.csv", index=False)
    controles.to_csv(SORTIE / "e13_controles.csv", index=False)
    v = verdict_h56(controles)
    pd.DataFrame([{"controles": len(controles), "changements": int(controles["change"].sum()), "verdict": v}]).to_csv(
        SORTIE / "e13_verdict.csv", index=False)
    print(controles.to_string(index=False))
    print(f"PRINCIPAL H56 : {int(controles['change'].sum())} changement(s) sur {len(controles)} contrôles → {v}")


if __name__ == "__main__":
    main()

"""E11 — Forward test du ciblage de volatilité sur le S&P 500 (H45 : signal en direct = signal recalculé).

Protocole : docs/protocoles/E11_forward_vol_spx.md. Le script REFUSE de tourner tant que la ligne de statut
du protocole n'est pas validée.

    python -m experiences.e11_forward enveloppe   # enveloppe sur 1990–2007 (aucune donnée récente)
    python -m experiences.e11_forward demarrer    # une seule fois, après validation : crée le journal
    python -m experiences.e11_forward jour        # chaque matin : télécharge, journalise, contrôle

Code de retour : 0 si tout va bien, 2 si un critère d'arrêt du protocole est atteint.
"""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, time as heure
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from experiences.e00_anticipation import COUT, DEBUT_TRAIN, FIN_TRAIN
from experiences.e03_placebo import rendements
from experiences.e04_reference import appliquer, cible_entrainement, drawdown_max, poids_vol
from experiences.marches import DEBUT, EN_TETES, lire_yahoo
from veille.config import RACINE

PROTOCOLE = RACINE / "docs" / "protocoles" / "E11_forward_vol_spx.md"
SYMBOLE = "^GSPC"
CIBLE = 0.12676217727911626          # σ* fixé dans le protocole (médiane d'entraînement 1990–2007, E09)
TOLERANCE_CIBLE, TOLERANCE_POIDS = 1e-12, 1e-9
SEANCES, RATTRAPEES_MAX, SEUIL_ARRET = 40, 4, -0.090
BLOC, CHEMINS, GRAINE_ENVELOPPE = 20, 10_000, 20261219
NEW_YORK, CLOTURE = "America/New_York", heure(16, 0)
BRUTS = RACINE / "data" / "forward"
DOSSIER = RACINE / "resultats" / "forward"
JOURNAL, ETAT = DOSSIER / "journal_signaux.csv", DOSSIER / "etat.md"
COLONNES = ["date", "close", "poids", "calcule_le", "limite", "en_direct", "version", "brut", "empreinte"]


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


# ---------- Calculs purs (testés sur données simulées) ----------

def rendements_close(close: pd.Series) -> pd.Series:
    """Comme e09.charger_marche : nulls retirés, rendement simple."""
    return close.dropna().pct_change().dropna()


def poids_forward(close: pd.Series) -> pd.Series:
    return poids_vol(rendements_close(close), CIBLE)


def limite_en_direct(date: pd.Timestamp) -> pd.Timestamp:
    """Clôture (16 h New York) de la séance suivante. Les fériés US ne sont pas retirés : règle plus stricte."""
    suivante = (pd.Timestamp(date) + pd.offsets.BDay(1)).normalize()
    return pd.Timestamp.combine(suivante.date(), CLOTURE).tz_localize(NEW_YORK)


def nouvelles_lignes(journal: pd.DataFrame, close: pd.Series, poids: pd.Series, maintenant: pd.Timestamp,
                     version: str, brut: str, empreinte: str, debut: pd.Timestamp | None = None) -> pd.DataFrame:
    """Séances non encore journalisées (au plus SEANCES au total) ; « en direct » si avant la limite."""
    dernier = pd.Timestamp(journal["date"].max()) if len(journal) else pd.Timestamp(debut) - pd.Timedelta(days=1)
    dates = [d for d in poids.dropna().index if d > dernier][: SEANCES - len(journal)]
    lignes = [{"date": d, "close": float(close.loc[d]), "poids": float(poids.loc[d]),
               "calcule_le": maintenant.isoformat(), "limite": limite_en_direct(d).isoformat(),
               "en_direct": bool(maintenant < limite_en_direct(d)), "version": version, "brut": brut,
               "empreinte": empreinte} for d in dates]
    return pd.DataFrame(lignes, columns=COLONNES)


def controler(journal: pd.DataFrame, poids: pd.Series, close: pd.Series, anciens: dict[str, pd.Series]) -> pd.DataFrame:
    """H45 : chaque poids journalisé contre le poids recalculé. Écart expliqué seulement si une clôture
    jusqu'à cette date a changé entre le fichier brut de la ligne et le téléchargement actuel."""
    sortie = []
    for l in journal.itertuples():
        d = pd.Timestamp(l.date)
        ecart = abs(l.poids - poids.get(d, np.nan))
        statut = "ok"
        if not ecart <= TOLERANCE_POIDS:                 # NaN compris : poids disparu = écart
            ancien = anciens.get(l.brut)
            if ancien is None:
                statut = "non expliqué"
            else:
                a, n = ancien.dropna().loc[:d], close.dropna().loc[:d]
                revise = not a.index.equals(n.index) or not np.allclose(a.values, n.values, rtol=0, atol=1e-9)
                statut = "expliqué (révision des données)" if revise else "non expliqué"
        sortie.append({"date": d, "ecart": ecart, "statut": statut})
    return pd.DataFrame(sortie, columns=["date", "ecart", "statut"])


def portefeuille(poids: pd.Series, close: pd.Series, debut: pd.Timestamp) -> pd.DataFrame:
    """Portefeuille papier : cash avant le début, poids de t appliqué au rendement de t+2, 10 pb sur |Δ|."""
    ret = rendements_close(close).loc[debut:]
    w = poids.where(poids.index >= debut, 0.0)
    pos = appliquer(w, ret)
    net = rendements(pos, ret.values, COUT)[0]
    valeur = 100 * np.cumprod(1 + net)
    dd = valeur / np.maximum.accumulate(np.maximum(valeur, 100)) - 1
    return pd.DataFrame({"position": pos, "net": net, "valeur": valeur, "drawdown": dd}, index=ret.index)


def enveloppe(ret: pd.Series, horizon: int = SEANCES) -> dict:
    """Distribution du forward sur `horizon` séances, par blocs des rendements nets d'entraînement."""
    r = ret.loc[DEBUT_TRAIN:FIN_TRAIN]
    w = poids_vol(ret.loc[:FIN_TRAIN], cible_entrainement(ret))
    rr = rendements(appliquer(w, r), r.values, COUT)[0]
    rng = np.random.default_rng(GRAINE_ENVELOPPE)
    chemins = np.empty((CHEMINS, horizon))
    for i in range(CHEMINS):
        debuts = rng.integers(0, len(rr) - BLOC, size=-(-horizon // BLOC))
        chemins[i] = np.concatenate([rr[d:d + BLOC] for d in debuts])[:horizon]
    dd, total = drawdown_max(chemins), np.prod(1 + chemins, axis=1) - 1
    return {"dd_median": float(np.median(dd)), "dd_pire_1_sur_20": float(np.quantile(dd, 0.05)),
            "dd_pire_1_sur_100": float(np.quantile(dd, 0.01)), "rendement_median": float(np.median(total)),
            "part_perdante": float((total < 0).mean())}


# ---------- Entrées / sorties ----------

def telecharger(maintenant: pd.Timestamp) -> tuple[pd.Series, str, str]:
    s = SYMBOLE.replace("^", "%5E")
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{s}"
           f"?period1={DEBUT}&period2={int(maintenant.timestamp())}&interval=1d")
    r = requests.get(url, headers=EN_TETES, timeout=60)
    r.raise_for_status()
    BRUTS.mkdir(parents=True, exist_ok=True)
    brut = f"{maintenant.strftime('%Y-%m-%d_%H%M%S')}.json"
    (BRUTS / brut).write_bytes(r.content)
    return lire_yahoo(r.json())["close"], brut, hashlib.sha256(r.content).hexdigest()[:16]


def lire_brut(nom: str) -> pd.Series | None:
    chemin = BRUTS / nom
    if not chemin.exists():
        return None
    return lire_yahoo(json.loads(chemin.read_text()))["close"]


def version_code() -> str:
    def git(*args):
        return subprocess.run(["git", *args], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    return git("rev-parse", "--short", "HEAD") + ("+modifié" if git("status", "--porcelain", "--", "experiences") else "")


def lire_journal() -> pd.DataFrame:
    if not JOURNAL.exists():
        return pd.DataFrame(columns=COLONNES)
    return pd.read_csv(JOURNAL, parse_dates=["date"])


def executer(demarrage: bool) -> int:
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E11 non validé : forward refusé (voir docs/protocoles/E11_forward_vol_spx.md).")
    journal = lire_journal()
    if demarrage and len(journal):
        sys.exit("Le journal existe déjà : le forward a démarré. Utiliser « jour ».")
    if not demarrage and not len(journal):
        sys.exit("Pas de journal : lancer d'abord « demarrer ».")
    maintenant = pd.Timestamp(datetime.now().astimezone())
    close, brut, empreinte = telecharger(maintenant)
    ecart_cible = abs(cible_entrainement(rendements_close(close)) - CIBLE)
    if ecart_cible > TOLERANCE_CIBLE:
        sys.exit(f"ARRÊT : la cible recalculée diffère de {ecart_cible:.2e} (révision des données 1990–2007 ?).")
    poids = poids_forward(close)
    debut = poids.dropna().index[-1] if demarrage else None     # démarrage : la dernière clôture connue
    ajout = nouvelles_lignes(journal, close, poids, maintenant, version_code(), brut, empreinte, debut=debut)
    journal = pd.concat([journal, ajout], ignore_index=True) if len(journal) else ajout
    DOSSIER.mkdir(parents=True, exist_ok=True)
    journal.to_csv(JOURNAL, index=False)

    anciens = {b: lire_brut(b) for b in journal["brut"].unique()}
    controle = controler(journal, poids, close, anciens)
    pf = portefeuille(poids, close, pd.Timestamp(journal["date"].min()))
    non_expliques = int((controle["statut"] == "non expliqué").sum())
    rattrapees = int((~journal["en_direct"].astype(bool)).sum())
    dd = float(pf["drawdown"].min()) if len(pf) else 0.0
    arrets = []
    if non_expliques:
        arrets.append(f"H45 réfutée : {non_expliques} écart(s) non expliqué(s)")
    if dd < SEUIL_ARRET:
        arrets.append(f"arrêt de sécurité : drawdown {dd:.1%} < {SEUIL_ARRET:.1%}")
    if rattrapees > RATTRAPEES_MAX:
        arrets.append(f"pipeline non fiable : {rattrapees} séances rattrapées > {RATTRAPEES_MAX}")
    ecrire_etat(journal, controle, pf, arrets, maintenant)
    print(f"{len(journal)}/{SEANCES} séances journalisées (+{len(ajout)}), rattrapées {rattrapees}, "
          f"écarts non expliqués {non_expliques}, drawdown {dd:.2%}"
          + (f", valeur {pf['valeur'].iloc[-1]:.2f}" if len(pf) else ""))
    for a in arrets:
        print("ARRÊT :", a)
    return 2 if arrets else 0


def ecrire_etat(journal, controle, pf, arrets, maintenant) -> None:
    lignes = [f"# E11 — état du forward test ({maintenant:%d/%m/%Y %H:%M})", "",
              f"- Séances journalisées : {len(journal)} / {SEANCES}",
              f"- En direct : {int(journal['en_direct'].astype(bool).sum())} ; rattrapées : "
              f"{int((~journal['en_direct'].astype(bool)).sum())} (maximum {RATTRAPEES_MAX})",
              f"- Écarts : {controle['statut'].value_counts().to_dict()}",
              f"- Portefeuille papier : {pf['valeur'].iloc[-1]:.2f} ; drawdown max {pf['drawdown'].min():.2%} "
              f"(arrêt à {SEUIL_ARRET:.1%})" if len(pf) else "- Portefeuille papier : pas encore de rendement",
              f"- Arrêts : {'; '.join(arrets) if arrets else 'aucun'}"]
    ETAT.write_text("\n".join(lignes) + "\n", encoding="utf-8")


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "enveloppe":
        from experiences.e09_replication import charger_marche
        for cle, v in enveloppe(charger_marche("SPX")["ret"]).items():
            print(f"{cle} : {v:.4f}")
    elif mode in ("demarrer", "jour"):
        sys.exit(executer(demarrage=mode == "demarrer"))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

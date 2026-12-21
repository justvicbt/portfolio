"""E24 — L'outil anti-anticipation voit-il une fuite de fuseau horaire ? (NP-21, H61). Données simulées, 0 essai.

Protocole : docs/protocoles/E24_fuseaux_outil.md. Le lancement est REFUSÉ tant que la ligne de statut du protocole
porte « en attente de la validation ».

Corpus « M3 » (alignement calendaire) : trois marchés simulés (Tokyo, Londres, New York) avec transmission de la
clôture américaine vers le lendemain, 20 graines, 6 cas (3 fuites, 3 propres), passés à l'outil par dates
(`verifier_anticipation`) et à l'outil horodaté (`verifier_horodate`). Secondaire : les 9 cas simulés d'E08 (un seul
marché) passés aux deux outils, pour vérifier que l'horodaté ne change aucun verdict quand il n'y a qu'une horloge.

    python -m experiences.e24_fuseaux_outil
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from experiences.e00_anticipation import SORTIE
from experiences.e08_harnais import CAS_SIMULES, CHAUFFE_SIMULE, marche_simule as marche_e08
from outils.anticipation import verifier_anticipation, verifier_horodate

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E24_fuseaux_outil.md"
N_GRAINES, N_JOURS, CHAUFFE = 20, 700, 250
TOKYO, LONDRES, NEW_YORK = ("Asia/Tokyo", "15:00"), ("Europe/London", "16:30"), ("America/New_York", "16:00")
FERMETURES = {"ret_jp": TOKYO, "ret_uk": LONDRES, "ret_us": NEW_YORK}


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def trois_marches(graine: int, n: int = N_JOURS) -> pd.DataFrame:
    """New York mène : Tokyo et Londres reprennent 30 % de sa veille ; Londres suit aussi Tokyo du jour.
    Volatilité par régimes persistants, commune aux trois marchés."""
    rng = np.random.default_rng(5000 + graine)
    vol = np.where(np.cumsum(rng.random(n) < 0.01) % 2 == 0, 0.008, 0.025)
    us = rng.normal(0.0003, 1, n) * vol
    veille = np.r_[0.0, us[:-1]]
    jp = 0.3 * veille + rng.normal(0, 1, n) * vol
    uk = 0.3 * veille + 0.2 * jp + rng.normal(0, 1, n) * vol
    return pd.DataFrame({"ret_jp": jp, "ret_uk": uk, "ret_us": us}, index=pd.bdate_range("2000-01-03", periods=n))


def vol_ewm(x: pd.Series) -> pd.Series:
    return np.sqrt(x.pow(2).ewm(span=20).mean() * 252)


CAS = {
    # n° : (libellé, marché de décision, fuite attendue, calcul)
    "M3a": ("Tokyo lit la moyenne 5 j de New York du même jour", TOKYO, True,
            lambda d: d["ret_us"].rolling(5).mean()),
    "M3b": ("Londres lit le rendement de New York du même jour", LONDRES, True, lambda d: d["ret_us"]),
    "M3c": ("Tokyo : volatilité mondiale (moyenne des 3 marchés du même jour)", TOKYO, True,
            lambda d: vol_ewm(d[["ret_jp", "ret_uk", "ret_us"]].mean(axis=1))),
    "P1": ("Tokyo lit New York de la veille", TOKYO, False, lambda d: d["ret_us"].shift(1).rolling(5).mean()),
    "P2": ("New York lit Tokyo du même jour (clôture antérieure)", NEW_YORK, False,
           lambda d: d["ret_jp"].rolling(5).mean()),
    "P3": ("Londres : volatilité de Tokyo et Londres du même jour", LONDRES, False,
           lambda d: vol_ewm(d[["ret_jp", "ret_uk"]].mean(axis=1))),
}


def lancer(cas, libelle, decision, attendu, calcul, donnees, fermetures, graine, chauffe) -> list[dict]:
    lignes = []
    outils = (("dates", lambda: verifier_anticipation(calcul, donnees, chauffe=chauffe, graine=graine,
                                                      arret_premiere_fuite=True)),
              ("horodate", lambda: verifier_horodate(calcul, donnees, fermetures, decision, chauffe=chauffe,
                                                     graine=graine, arret_premiere_fuite=True)))
    for nom, f in outils:
        r = f()
        lignes.append({"cas": cas, "libelle": libelle, "graine": graine, "outil": nom, "fuite_attendue": attendu,
                       "fuite_vue": r.fuite, "correct": r.fuite == attendu, "dates_testees": r.dates_testees,
                       "modes": ",".join(sorted(set(r.modes))), "erreurs": len(r.erreurs)})
    return lignes


def decider(t: pd.DataFrame) -> str:
    m3, propres = t[t.fuite_attendue], t[~t.fuite_attendue]
    vu_dates = int(m3.query("outil == 'dates'").fuite_vue.sum())
    vu_horo = int(m3.query("outil == 'horodate'").fuite_vue.sum())
    fausses = int(propres.fuite_vue.sum())
    n = len(m3) // 2
    if vu_dates >= n / 2:
        return f"H61 contredite : l'outil par dates voit la fuite {vu_dates} fois sur {n}"
    if vu_dates == 0 and vu_horo == n and fausses == 0:
        return f"H61 démontrée : outil par dates 0/{n}, outil horodaté {n}/{n}, 0 fausse alerte sur {len(propres)}"
    return (f"H61 non démontrée : outil par dates {vu_dates}/{n}, horodaté {vu_horo}/{n}, "
            f"{fausses} fausse(s) alerte(s) sur {len(propres)}")


def main() -> None:
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E24 non validé : lancement refusé (voir docs/protocoles/E24_fuseaux_outil.md).")
    lignes, debut = [], time.time()
    for g in range(N_GRAINES):
        d = trois_marches(g)
        for cid, (lib, dec, att, calc) in CAS.items():
            lignes += lancer(cid, lib, dec, att, calc, d, FERMETURES, g, CHAUFFE)
        print(f"  graine {g + 1}/{N_GRAINES} ({time.time() - debut:.0f} s, reste ~"
              f"{(time.time() - debut) / (g + 1) * (N_GRAINES - g - 1):.0f} s)", flush=True)
    t = pd.DataFrame(lignes)
    t.to_csv(SORTIE / "e24_corpus.csv", index=False)
    print(pd.pivot_table(t, index=["cas", "libelle"], columns="outil", values="fuite_vue", aggfunc="mean").to_string())
    # Secondaire : un seul marché (corpus simulé d'E08), l'horodaté doit rendre les mêmes verdicts que les dates
    sec = []
    for g in range(N_GRAINES):
        d = marche_e08(g)
        for cid, (lib, att, calc) in CAS_SIMULES.items():
            sec += lancer(cid, lib, NEW_YORK, att, calc, d, {}, g, CHAUFFE_SIMULE)
    s = pd.DataFrame(sec)
    s.to_csv(SORTIE / "e24_e08_une_horloge.csv", index=False)
    accord = (s.pivot_table(index=["cas", "graine"], columns="outil", values="fuite_vue").pipe(
        lambda p: (p["dates"] == p["horodate"]).mean()))
    print(f"Secondaire (E08, une horloge) : accord des deux outils = {accord:.3f}")
    print(decider(t))


if __name__ == "__main__":
    main()

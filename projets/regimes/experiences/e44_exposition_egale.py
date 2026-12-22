"""E44 — Deux vitesses et Wang-Yan battent-elles le ciblage à EXPOSITION ÉGALE ? (NP-52, H82, revue n°5, FAI-49)
Protocole : docs/protocoles/E44_exposition_egale.md (lancement REFUSÉ tant que la ligne de statut porte « en attente
de la validation »).

Contrôle : k × ciblage, un k par marché tel que l'exposition moyenne de la fenêtre égale celle de la variante. k lit
toute la fenêtre : c'est un comparateur, pas une stratégie. Rendement net du contrôle = k × rendement net du ciblage
(positions et coûts sont proportionnels). Positions et rendements : code d'E20 et d'E22, inchangé.
Principal (H82) : écart moyen sur 7 marchés de CDaR 95 % (deux vitesses − contrôle). Secondaire : Wang-Yan.

    python -m experiences.e44_exposition_egale puissance   # entraînement seulement
    python -m experiences.e44_exposition_egale             # lancement (après validation)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from experiences import e20_deux_vitesses as e20
from experiences import e22_variantes as e22
from experiences.e00_anticipation import DEBUT_TEST, DEBUT_TRAIN, FIN_TRAIN, SORTIE
from outils.puissance import facteur_mde, puissance_prudente

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E44_exposition_egale.md"
MARCHES, FIN = e22.MARCHES, "2026-12-16"
WANG = e22.VARIANTES[0]


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def panneaux(debut: str, fin: str) -> dict[str, dict[str, pd.DataFrame]]:
    """Par variante : rendements nets et expositions (jours × 7 marchés) de la variante et du ciblage d'origine."""
    s = e20.series(debut, fin)
    expo = {}
    for m in MARCHES:
        prix, _ = e20.donnees_marche(m)
        ret = prix["ret"].dropna().loc[:fin]
        expo[m] = [p.loc[debut:fin] for p in e20.positions(ret, s[m]["cible"])]
    union = lambda d: pd.concat(d, axis=1, sort=True).fillna(0.0)
    p22 = e22.panneau(debut, fin)
    return {"deux vitesses": {"var": union({m: s[m]["deux"] for m in MARCHES}), "std": union({m: s[m]["vol"] for m in MARCHES}),
                              "expo_var": union({m: expo[m][1] for m in MARCHES}), "expo_std": union({m: expo[m][0] for m in MARCHES})},
            "Wang-Yan": {"var": p22[WANG], "std": p22["standard"], "expo_var": p22[WANG + " | exposition"],
                         "expo_std": p22["standard | exposition"]}}


def facteurs(p: dict) -> np.ndarray:
    """k par marché : exposition moyenne de la variante / exposition moyenne du ciblage."""
    return (p["expo_var"].mean() / p["expo_std"].mean()).to_numpy()


def comparer(p: dict, n: int) -> dict:
    var, std, k = p["var"].to_numpy(), p["std"].to_numpy(), facteurs(p)
    rep = e22.bootstrap(var, k * std, n)
    lo, hi = np.quantile(rep, [0.025, 0.975])
    return {"ecart_cdar": e22.ecart_moyen(var, k * std), "ic_bas": lo, "ic_haut": hi, "erreur_type": float(rep.std()),
            "ecart_cdar_brut": e22.ecart_moyen(var, std), "gain_prudence_seule": e22.ecart_moyen(k * std, std),
            "exposition_variante": float(p["expo_var"].to_numpy().mean()), "exposition_ciblage": float(p["expo_std"].to_numpy().mean()),
            "k_min": float(k.min()), "k_max": float(k.max()),
            "rendement_annuel": float(252 * (var - k * std).mean()), "rendement_annuel_brut": float(252 * (var - std).mean())}


def verdict(bas: float, haut: float) -> str:
    if bas > 0:
        return "démontrée"
    if haut < 0:
        return "contredite"
    return f"non démontrée, effet inférieur à {100 * haut:.1f} pt"


def garde_fou(res: dict) -> None:
    """Les écarts bruts (sans contrôle) doivent redonner E20 et E22 publiés (tolérance 1e-9)."""
    e22_pub = pd.read_csv(SORTIE / "e22_variantes.csv").set_index("variante")
    publies = {"deux vitesses": float(pd.read_csv(SORTIE / "e20_verdict.csv").ecart_cdar.iloc[0]),
               "Wang-Yan": float(e22_pub.loc[WANG, "ecart_cdar_moyen"])}
    for nom, v in publies.items():
        if abs(res[nom]["ecart_cdar_brut"] - v) > 1e-9:
            raise RuntimeError(f"Garde-fou : {nom} ne redonne pas l'écart publié. Arrêt, avenant écrit requis.")


def main() -> None:
    puissance = len(sys.argv) > 1 and sys.argv[1] == "puissance"
    if not puissance and not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E44 non validé : lancement refusé (voir docs/protocoles/E44_exposition_egale.md).")
    p = panneaux(*((DEBUT_TRAIN, FIN_TRAIN) if puissance else (DEBUT_TEST, FIN)))
    res = {nom: comparer(x, 500 if puissance else e22.N_BOOT) for nom, x in p.items()}
    if puissance:
        for nom, r in res.items():
            print(f"ENTRAÎNEMENT, {nom} : " + ", ".join(f"{k} {v:+.4f}" for k, v in r.items()))
            print(f"   MDE {100 * facteur_mde() * r['erreur_type']:.1f} pt ; puissance avant prudence "
                  f"{puissance_prudente(r['ecart_cdar'], r['erreur_type'], 1, 1):.0%}, après {puissance_prudente(r['ecart_cdar'], r['erreur_type']):.0%}")
        return
    garde_fou(res)
    t = pd.DataFrame([{"variante": nom, **r, "verdict": verdict(r["ic_bas"], r["ic_haut"])} for nom, r in res.items()])
    t.to_csv(SORTIE / "e44_exposition_egale.csv", index=False)
    print(t.round(4).T.to_string())


if __name__ == "__main__":
    main()

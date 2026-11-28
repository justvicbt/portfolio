"""Phase 5t, étape 1 : les réglages que choisit la v4c « achat » v3 sont-ils encore les bons, maintenant que la table
joue avec le Hard v3 et qu'elle lit avec le nouveau modèle ?

Je prends une table sur cinq parmi les 188 tables d'entraînement de la v4c (figgie.adapt, V4C_RECIPE), avec deux
changements seulement : le Hard de la phase 5c y est remplacé par le Hard v3, et les réglages sont joués par un
lecteur du site qui a la lecture de la phase 5s et le poids de majorité à l'achat seulement de la phase 5n, comme
v4c_achat_v3. Chaque table est mesurée comme à l'entraînement (40 donnes, parties de 3 manches, 6 réglages). Puis le
modèle actuel (modeles/adaptation_v4c.json) choisit un réglage à partir de 3 manches vues au réglage de départ,
comme dans la validation croisée de figgie.adapt. Regret = gain du meilleur réglage de la table - gain du réglage
choisi. Le meilleur est le plus haut de 6 gains mesurés avec du bruit : il est un peu gonflé, et le regret aussi.

Règle d'arrêt fixée dans le plan : regret moyen sous 1 $ par manche -> réentraîner ne peut presque rien rapporter.
Repère : en phase 5m, sur ses propres tables (validation croisée), le modèle avait un regret de 13,77 - 12,37 = 1,40 $.

Usage (depuis projets/bot-figgie) : PYTHONPATH=. python3 resultats/phase5t/regret.py
"""
import json
import statistics
import sys
import time
from multiprocessing import Pool

import figgie.adapt as adapt
from figgie.bots import MODELS_DIR, SiteReaderBot
from figgie.evaluate import CANDIDATES, mean_ci

ARMS = [(6, 3, 6, 3), (8, 1, 8, 1), (10, 3, 10, 3), (12, 3, 12, 3), (8, 1, 3, 1), (12, 3, 4, 1)]
DEALS, ROUNDS, EVERY = 40, 3, 5

# Les deux changements, faits au chargement du module pour qu'ils valent aussi dans les processus du Pool.
_version_bot = adapt.version_bot
adapt.version_bot = lambda name: CANDIDATES["hard_simule_v3"] if name == "hard_simule" else _version_bot(name)
adapt.SiteReaderBot = type("LecteurV3", (SiteReaderBot,), {"signals_file": "signaux_site_v3.json",
                                                           "majority_time": (240.0, 0.5), "majority_on_sell": False})


def main():
    jobs = [(i, seed, DEALS, ROUNDS, previous, ARMS, kind, None)
            for kind, seed, n, previous in adapt.V4C_RECIPE for i in range(n)][::EVERY]
    model = adapt.Neighbors.from_dict(json.loads((MODELS_DIR / "adaptation_v4c.json").read_text()))
    default = adapt.arm_key(adapt.DEFAULT_ARM_V3)
    rows, start = [], time.time()
    with Pool() as pool:
        for done, t in enumerate(pool.imap_unordered(adapt._table_v3, jobs), 1):
            seen = [f for a, f, _c in t["samples"] if a == default][:3]
            share = t["gains"][default]["share_strong"]
            row = {"fixe": 0.0, "choisi": 0.0, "meilleur": 0.0}
            for c, w in ((0.0, 1 - share), (1.0, share)):
                by_arm = {a: g[str(c)] for a, g in t["gains"].items()}
                row["fixe"] += w * by_arm[default]
                row["choisi"] += w * by_arm[model.best_many([{**f, "main": c} for f in seen])]
                row["meilleur"] += w * max(by_arm.values())
            rows.append((t["names"], row))
            el = time.time() - start
            print(f"{done}/{len(jobs)} tables, {el / 60:.0f} min écoulées, fin dans ~{el / done * (len(jobs) - done) / 60:.0f} min",
                  file=sys.stderr, flush=True)
    print(f"{len(rows)} tables d'entraînement de la v4c (une sur {EVERY}), Hard v3, lecteur de la 5s, {DEALS} donnes, "
          f"parties de {ROUNDS} manches ; gain moyen par manche")
    for k in ("fixe", "choisi", "meilleur"):
        print(f"  {k:9s} {statistics.fmean(r[k] for _n, r in rows):+7.2f}")
    m, lo, hi = mean_ci([r["meilleur"] - r["choisi"] for _n, r in rows])
    print(f"  regret (meilleur - choisi) {m:+.2f} [{lo:+.2f} ; {hi:+.2f}]")
    m, lo, hi = mean_ci([r["choisi"] - r["fixe"] for _n, r in rows])
    print(f"  choisi - fixe              {m:+.2f} [{lo:+.2f} ; {hi:+.2f}]")
    print(f"Règle d'arrêt (regret moyen sous 1 $) : {'ARRÊT' if statistics.fmean(r['meilleur'] - r['choisi'] for _n, r in rows) < 1 else 'on continue'}")


if __name__ == "__main__":
    main()

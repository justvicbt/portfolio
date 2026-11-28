"""Phase 5u : la recherche au hasard avec worth_power n'a pas retrouvé le Hard v3 (espace 4 fois plus grand, même nombre
de tirages). Ici, je pars du Hard v3 et je ne fais varier que worth_power, goal_worth et base (80 réglages), mesurés
comme à la revérification de figgie.calibrate : 90 manches, graine 32, parts d'offres prises et consensus compris.

Usage (depuis projets/bot-figgie) : PYTHONPATH=. python3 resultats/phase5u/autour_v3.py
"""
import itertools
from multiprocessing import Pool

from figgie.bots import HardBotV3
from figgie.calibrate import CHECK_SEED, _score, measures
from figgie.exploit import _map
from figgie.reel import load_rasmus

KEYS = ("base", "goal_worth", "margin", "margin_power", "pace", "noise", "open_ask", "read", "hint_time", "hint_power")

if __name__ == "__main__":
    real = measures(load_rasmus())
    v3 = {k: getattr(HardBotV3, k) for k in KEYS}
    grid = [{**v3, "worth_power": w, "goal_worth": g, "base": b}
            for w, g, b in itertools.product([1, 1.5, 2, 3], [12, 16, 20, 25, 30], [0, 1, 2, 3])]
    with Pool() as pool:
        scored = sorted(_map(pool, _score, [(p, 90, CHECK_SEED, real, True, True, True) for p in grid], "grille"),
                        key=lambda x: x[0])
    print(f"{len(grid)} réglages autour du Hard v3, 90 manches (graine {CHECK_SEED})")
    for d, p in scored[:8]:
        print(f"  écart {d:7.2f}  worth_power {p['worth_power']}, goal_worth {p['goal_worth']}, base {p['base']}")
    for w in (1, 1.5, 2, 3):
        d, p = min((x for x in scored if x[1]["worth_power"] == w), key=lambda x: x[0])
        print(f"  meilleur à worth_power {w} : écart {d:.2f} (goal_worth {p['goal_worth']}, base {p['base']})")

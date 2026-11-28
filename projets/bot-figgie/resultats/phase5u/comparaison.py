"""Phase 5u : le Hard v3 et le réglage retenu, mesurés sur des manches qu'aucune recherche n'a vues.

Le réglage retenu est le meilleur des 80 de autour_v3.py (le Hard v3, avec worth_power 1,5, goal_worth 20 et base 1),
choisi sur la graine 32 : son écart sur cette graine est un peu flatteur.
Ici, les deux réglages jouent les mêmes 600 manches entre 4 Hard (graine 33, règle du site), et l'écart au site est
détaillé mesure par mesure, chaque terme étant sa part de la somme (figgie.calibrate.distance, parts d'offres prises et
consensus compris).

Usage (depuis projets/bot-figgie) : PYTHONPATH=. python3 resultats/phase5u/comparaison.py [GRAINE]  (33 par défaut)
"""
import sys
from multiprocessing import Pool

from figgie.bots import HardBotV3
from figgie.calibrate import CONSENSUS_SCALE, LIFT_SCALE, MINUTE_SCALE, SCALES, distance, measures, hard_bot
from figgie.engine import play_round
from figgie.reel import load_rasmus, simulated_round

ROUNDS = 600
KEYS = ("base", "goal_worth", "margin", "margin_power", "pace", "noise", "open_ask", "read", "hint_time", "hint_power")


def one(job):
    params, seed, g = job
    return simulated_round(play_round([hard_bot(params, hint=True)] * 4, seed=seed * 1_000_000 + g, single_quote=True))


def terms(sim, real):
    out = {k: ((sim[k] - real[k]) / scale) ** 2 for k, scale in SCALES.items()}
    out.update({f"prise {k}": ((sim["lift"][k] - real["lift"][k]) / LIFT_SCALE) ** 2 for k in real["lift"]})
    out["consensus"] = sum(((a - b) / CONSENSUS_SCALE) ** 2 for a, b in zip(sim["consensus"], real["consensus"]))
    out["by_minute"] = (sum(abs(a - b) for a, b in zip(sim["by_minute"], real["by_minute"])) / MINUTE_SCALE) ** 2
    return out


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 33
    real = measures(load_rasmus())
    v3 = {k: getattr(HardBotV3, k) for k in KEYS}
    v4 = {**v3, "worth_power": 1.5, "goal_worth": 20, "base": 1}
    results = {}
    with Pool() as pool:
        for name, params in (("Hard v3", v3), ("retenu", v4)):
            sim = measures(pool.map(one, [(params, seed, g) for g in range(ROUNDS)]))
            results[name] = (sim, terms(sim, real), distance(sim, real, lift=True, consensus=True))
    print(f"{ROUNDS} manches entre 4 Hard (graine {seed}), règle du site. Retenu : {v4}")
    print(f"{'mesure':24s} {'figgie.com':>10s} {'Hard v3':>10s} {'retenu':>10s}   part de l'écart : Hard v3 / retenu")
    fmt = lambda v: "/".join(f"{x:.2f}" for x in v) if isinstance(v, list) else f"{v:.2f}"
    rows = [(k, real[k], [results[n][0][k] for n in results]) for k in SCALES]
    rows += [(f"prise {k}", real["lift"][k], [results[n][0]["lift"][k] for n in results]) for k in real["lift"]]
    rows += [("consensus", real["consensus"], [results[n][0]["consensus"] for n in results]),
             ("by_minute", real["by_minute"], [results[n][0]["by_minute"] for n in results])]
    for k, r, (a, b) in rows:
        print(f"{k:24s} {fmt(r):>10s} {fmt(a):>10s} {fmt(b):>10s}   {results['Hard v3'][1][k]:6.2f} / {results['retenu'][1][k]:6.2f}")
    print(f"{'écart total':24s} {'':10s} {results['Hard v3'][2]:10.2f} {results['retenu'][2]:10.2f}")
    assert all(abs(sum(results[n][1].values()) - results[n][2]) < 1e-9 for n in results)  # le détail redonne la somme
    print(f"Règle d'arrêt (l'écart du réglage retenu doit passer sous celui du Hard v3) : "
          f"{'on continue' if results['retenu'][2] < results['Hard v3'][2] else 'ARRÊT'}")


if __name__ == "__main__":
    main()

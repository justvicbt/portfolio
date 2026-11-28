"""Phase 5v : le bot figé et les bots de référence précédents, rejoués sur le papier sur les 60 vraies manches, majorité
estimée comprise (figgie.reel --paper --majority). Les intervalles de chaque bot se recouvrent : ici, l'écart avec le
bot figé est mesuré manche par manche, sur les mêmes mains possibles des autres, ce qui l'apparie.

Usage (depuis projets/bot-figgie) : PYTHONPATH=. python3 resultats/phase5v/ecarts_papier.py
"""
from figgie.evaluate import mean_ci
from figgie.reel import load_rasmus, paper_report

FROZEN = "v4c_achat_v4"
OTHERS = ("v4c_achat_v3", "v4c_achat", "marginal", "bayesien")


def main():
    rounds = load_rasmus()
    report = paper_report([FROZEN, *OTHERS], rounds, majority=True)
    print(f"{len(rounds)} vraies manches rejouées sur le papier, majorité estimée. Écart {FROZEN} moins l'autre bot, "
          "en dollars par manche [IC 95 %], apparié manche par manche :")
    for name in OTHERS:
        gaps = [a - b for a, b in zip(report[FROZEN][0], report[name][0])]
        m, lo, hi = mean_ci(gaps)
        print(f"  {FROZEN} - {name:14s} {m:+7.2f} [{lo:+.2f} ; {hi:+.2f}]")


if __name__ == "__main__":
    main()

"""Phase 5t : sur les 188 tables réentraînées (Hard v3, lecteur de la 5s), le réglage choisi par l'ancien modèle
(modeles/adaptation_v4c.json, appris sans ces tables) et par le nouveau (validation croisée, chaque table jugée par un
modèle construit sur les 187 autres). Gain moyen par manche, mains fortes et plates pondérées comme elles arrivent.

Usage (depuis projets/bot-figgie) : PYTHONPATH=. python3 resultats/phase5t/ancien_modele.py
"""
import json
import statistics

from figgie.adapt import DEFAULT_ARM_V3, Neighbors, arm_key, v3_cross_validation
from figgie.bots import MODELS_DIR
from figgie.evaluate import mean_ci

tables = json.loads(open("resultats/phase5t/entrainement_v4c_v3.json").read())["tables"]
old = Neighbors.from_dict(json.loads((MODELS_DIR / "adaptation_v4c.json").read_text()))
default = arm_key(DEFAULT_ARM_V3)
scores = v3_cross_validation(tables)
scores["ancien"] = []
for t in tables:
    seen = [f for a, f, _c in t["samples"] if a == default][:3]
    share = t["gains"][default]["share_strong"]
    scores["ancien"].append(sum(w * t["gains"][old.best_many([{**f, "main": c} for f in seen])][str(c)]
                                for c, w in ((0.0, 1 - share), (1.0, share))))
print(f"{len(tables)} tables de la v4c, Hard v3, lecteur de la 5s ; gain moyen par manche")
for k in ("fixe", "ancien", "choisi", "meilleur"):
    print(f"  {k:9s} {statistics.fmean(scores[k]):+7.2f}")
m, lo, hi = mean_ci([n - o for n, o in zip(scores["choisi"], scores["ancien"])])
print(f"  nouveau (validation croisée) - ancien {m:+.2f} [{lo:+.2f} ; {hi:+.2f}]")

# Phase 5t: learning the v4c's settings again with the Hard v3 and the new reading

*Version française : [phase5t.fr.md](phase5t.fr.md)*

During a game, the v4c chooses its setting (the spread between its buy and sell prices, the margin, and their end-of-round versions) by comparing the table with 188 training tables, learned again in phase 5m. Those tables were played with three ingredients that have changed since: phase 5c's simulated Hard bot, the old site reading, and a card value without phase 5n's majority weight on buying. In this phase, I replay the same 188 tables with phase 5r's Hard v3 and with the reader of `v4c_achat_v3`, the reference bot since phase 5s, then learn the settings again on these measurements.

Result: the new bot, `v4c_achat_v4`, passes the entry rule in the reduced and in the full tournament, with 4 and with 5 players. At the same table as `v4c_achat_v3`, it ties with 4 players (+$0.47 [-0.12; +1.07], gap reference minus candidate) and makes $5.75 per round more with 5 players. It becomes the reference bot. These gains are measured against simulated bots, not on the site.

## The diagnostic: are the current settings still the right ones?

Learning again costs about five hours of computing. Before that, I wanted to know whether it could bring anything. I took one table in five out of the 188, so 38 tables, with only two changes: phase 5c's Hard bot is replaced by the Hard v3, and the settings are played by a reader that reads and weighs the majority like `v4c_achat_v3`. Each table is measured as in training: 40 deals, games of 3 rounds, the same 6 settings. The current model then chooses a setting from 3 rounds seen at the starting setting, as the bot does in a game.

The stopping rule was set in the plan: if the chosen setting lost less than $1 per round on average against each table's best setting, learning again could bring almost nothing, and I would stop.

| 38 tables, mean gain per round | |
|---|---|
| fixed setting (the starting one) | $12.54 |
| setting chosen by the current model | $15.37 |
| best setting of each table | $18.77 |
| regret (best minus chosen) | $3.40 [2.20; 4.59] |

A table's best setting is the highest of 6 gains measured with noise: it is a little inflated, and so is the regret. In phase 5m, with the same number of deals, the model had a regret of $1.40 on its own tables. Here it is more than twice as large, and the stopping rule did not apply. The diagnostic took 57 min on 10 cores (`resultats/phase5t/regret.txt`).

## The replayed tables

`figgie.adapt --v4t` gets three options: `--signals`, the reading of the player of the settings; `--buy-only`, the majority weight on buying only; and `--hard`, the simulated Hard bot that takes the place of phase 5c's, at the same seats. With any of them, `--out` is required, so that an existing model is never overwritten. The new model goes into `modeles/adaptation_v4c_v3.json`, and no existing bot changes.

A single seam, written with TDD: a new function `table_players` gives the seed, the opponents and the player of each training table. The test checks that the 188 tables are the same as in phase 5m, with the Hard bot replaced (94 seats), and that the requested reader plays. It failed before the code. It catches four deliberate mistakes: ignoring the requested Hard bot, ignoring the requested reading, losing the majority weight when a reading is given, and returning phase 5c's Hard bot when the Hard v3 is requested. On two tables, the new code gives back exactly the diagnostic's gains.

## The criterion

I set it in the plan: in cross-validation, each table judged by a model built on the other 187, the chosen setting's gain minus the fixed setting's must have an interval entirely above 0.

| Cross-validation, mean gain per round | phase 5m (5c Hard, old reading) | phase 5t (Hard v3, 5s reading) |
|---|---|---|
| fixed setting | $9.76 | $10.02 |
| chosen setting | $12.37 | $14.94 |
| best setting | $13.77 | $16.47 |
| chosen minus fixed | +$2.61 [+2.08; +3.13] | **+$4.92 [+3.84; +6.00]** |

The criterion is met. On these same 188 tables, which it has never seen, the old model makes $13.34 per round: the new one makes $1.61 [1.11; 2.10] more (`resultats/phase5t/ancien_modele.txt`). Both measurements are made on the training tables themselves. Only the tournament says whether the advantage holds elsewhere. Learning again took 5 h 03 on 10 cores.

## The reduced tournament

The candidate `v4c_achat_v4` is `v4c_achat_v3` with this single change: the new settings file. It played phase 5s's reduced tournament (10 rounds, 100 deals, site rule, Hard v3 at the mixed table), with `v4c_achat_v3` added to the references. It passes the entry rule at both sizes. Against `v4c_achat_v3`, it is a tie with 4 players, +$0.60 [-0.39; +1.60], and a win with 5, -$6.14 [-7.13; -5.14]. The rule refuses a candidate only if one reference's interval lies entirely above 0: a tie does not refuse it. The tournament took 3 h 14.

## The full tournament

As in phase 5s: seed 1, 300 deals of 10 rounds, site rule, and all of phase 5s's references at the mixed table, plus `v4c_achat_v3`, so 22 references. The Hard v3 fills the mixed table. The tournament took 12 h 07 on 10 cores.

The entry rule passes with 4 and with 5 players. With 5 players, the 22 references all have their whole interval below 0. With 4 players, so do 21, and `v4c_achat_v3`'s interval contains 0. The closest ones, as the gap reference minus candidate, in dollars per round:

| Reference | 4 p. | 5 p. |
|---|---|---|
| `v4c_achat_v3` (reference until now) | +0.47 [-0.12; +1.07] | **-5.75 [-6.29; -5.22]** |
| "buying" v4c | -10.48 [-11.08; -9.87] | -15.35 [-15.89; -14.81] |
| quiet v4c | -12.89 [-13.59; -12.19] | -16.47 [-17.03; -15.90] |
| selling v4c | -14.47 [-15.14; -13.81] | -18.19 [-18.77; -17.62] |
| timed v4c | -14.54 [-15.12; -13.96] | -17.74 [-18.33; -17.16] |
| v4c | -16.35 [-17.11; -15.58] | -15.39 [-16.08; -14.71] |
| v4b | -18.08 [-18.96; -17.20] | -15.36 [-16.02; -14.71] |
| reading exploiter | -47.38 [-48.39; -46.38] | -42.38 [-43.19; -41.57] |

Against three copies of one opponent, compared with `v4c_achat_v3` in phase 5s's full tournament, on the same deals (the two measurements are not paired, so I give no interval for the gap):

| Opponent | v4c_achat_v4, 4 p. | v4c_achat_v3, 4 p. | v4c_achat_v4, 5 p. | v4c_achat_v3, 5 p. |
|---|---|---|---|---|
| Hard v3 | +55.37 | +54.52 | +50.67 | +50.41 |
| heuristic | +45.05 | +41.26 | +42.28 | +38.51 |
| sniper | +32.95 | +32.24 | +31.80 | +30.05 |
| bayesian | +32.08 | +32.18 | +33.25 | +33.87 |
| marginal | +12.34 [+11.84; +12.85] | +13.43 [+12.85; +14.00] | +9.99 | +10.03 |
| recalibrated Hard (5j) | +14.79 | +13.83 | +11.96 | +11.80 |
| phase 5c Hard | +35.82 | +33.78 | +32.65 | +32.39 |

The gain rises most against the heuristic bot (+$3.8 at both sizes). Against marginal bots with 4 players, it drops by about $1.1. All the numbers are in `resultats/phase5t/tournoi_complet.md`.

## Does the bot progress?

Yes with 5 players, and with 4 players it does not measurably step back. `v4c_achat_v4` passes the entry rule at both sizes, in the reduced tournament as in the full one. At the same table as `v4c_achat_v3`, it makes $5.75 per round more with 5 players, and ties with 4 players. Against each opponent on its own, it makes as much or more within $0.7, except against marginal bots with 4 players (-$1.1). I promote it: it becomes the reference bot, in place of `v4c_achat_v3`.

The gain is therefore with 5 players, while the only real data come from a 4-player table. I have not looked at why the new model helps with 5 players and not with 4.

## Limits

The training tables, the tournament and the mixed table all play with the Hard v3. The bot therefore learns its settings again against the very opponent that then judges it. The Hard v3 overpays for non-goal cards (phase 5s), and part of the gains probably comes from there.

The training tables keep the previous versions of the adaptive bot (v3, round-1 v4, v4b) as they were: the v4 versions read with the old reading. I only changed the Hard bot and the player of the settings.

The Hard v3 and the reading come from a single real 4-player table, against Rasmus's bot, over 60 rounds. Nothing says the site behaves the same way with 5 players, the size where the new bot wins.

Everything is still measured on paper or against simulated bots. These numbers are not real gains on figgie.com.

## Reproduce

```bash
cd projets/bot-figgie
python3 -m unittest                                                  # the 150 tests, about 7 s
PYTHONPATH=. python3 resultats/phase5t/regret.py
python3 -m figgie.adapt --v4t 240,0.5 --buy-only --signals signaux_site_v3.json --hard hard_simule_v3 \
  --deals 40 --rounds 3 --arms 6,3,6,3 8,1,8,1 10,3,10,3 12,3,12,3 8,1,3,1 12,3,4,1 \
  --out modeles/adaptation_v4c_v3.json --report resultats/phase5t/entrainement_v4c_v3.json
PYTHONPATH=. python3 resultats/phase5t/ancien_modele.py
python3 -m figgie.tournoi --site --candidates v4c_achat_v4 --rounds 10 --deals 100 --no-tables --filler hard_simule_v3 \
  --opponents heuristique sniper bayesien marginal hard_simule hard_simule_v2 hard_simule_v3 --references \
  --mixed v4c_achat_v3 v4c_achat hard_simule_v2 bayesien marginal adaptatif_v3 adaptatif_v4b adaptatif_v4c \
          v4c_calme_60 v4c_vente_60 exploiteur exploiteur_lecteur vendeur parieur v4c_temps \
  --out resultats/phase5t/tournoi_reduit.json
python3 -m figgie.tournoi --site --candidates v4c_achat_v4 --rounds 10 --deals 300 --no-tables --filler hard_simule_v3 \
  --opponents heuristique sniper bayesien marginal hard_simule hard_simule_v2 hard_simule_v3 --references \
  --mixed v4c_achat_v3 v4c_achat hard_simule heuristique sniper bayesien marginal adaptatif_v3 adaptatif_v4b exploiteur \
          exploiteur_lecteur imitateur fondamentaliste fondamentaliste_35 vendeur mante parieur hard_simule_v2 \
          adaptatif_v4c v4c_calme_60 v4c_vente_60 v4c_temps \
  --out resultats/phase5t/tournoi_complet.json
```

On 10 cores, the diagnostic takes 57 min, learning again 5 h 03, the reduced tournament 3 h 14 and the full tournament 12 h 07. The outputs are in `resultats/phase5t/`. To get this phase's exact code back: `git checkout phase5t-figgie`.

# Phase 5u: a Hard v4, with a value that gives less to unlikely suits

*Version française : [phase5u.fr.md](phase5u.fr.md)*

The Hard v3 is the simulated bot that has imitated the site since phase 5r. It fills the mixed table of the tournaments and plays at phase 5t's training tables. It has a flaw noted as early as phase 5r: it takes too many non-goal offers at $4-6. On the site, 6% of these offers are taken, against 14% for the Hard v3. In this phase, I give the Hard a shape parameter for its card value, then calibrate it again on the real table.

Result: the calibrated Hard no longer takes too many offers at $4-6, but on rounds no search has seen, it is not closer to the site overall. The stopping rule applies: the Hard v3 stays the one at the mixed table. I still used this Hard for a robustness test, and that is the phase's important result. When it fills the mixed table, `v4c_achat_v4` still passes the entry rule. Its $6.14 per round lead over `v4c_achat_v3` with 5 players, however, disappears: -$0.55 [-1.44; +0.33]. These numbers are measured against simulated bots, not on the site.

## The shape parameter

The Hard gives each suit the value base + goal_worth × P, where P is the probability that the suit is the goal. A suit at 30% is therefore still worth 1 + 16 × 0.3 = $5.80 with the Hard v3's settings, and it still takes sell offers at $4 or $5 on that suit. I add an exponent γ (`worth_power`): the value becomes base + goal_worth × P^γ. At γ = 1, it is exactly the Hard v3. Above 1, an unlikely suit is worth less, and a sure suit (P = 1) keeps its value.

A single seam, written with TDD: the Hard's card value. The test checks four things. At γ = 1, the values are the Hard v3's. At γ = 2, each value is base + goal_worth × P². An unlikely suit loses more than a dollar. And the goal, once the hint is sure, keeps its full value. It failed before the code. It catches three deliberate mistakes: ignoring the exponent, applying it to the whole value instead of P alone, and applying it to P × goal_worth. `figgie.calibrate` gets the `--shape` option, which adds γ ∈ {1; 1.5; 2; 3} to the Hard v3's search space.

## The random search

As in phase 5r: 3000 settings drawn at random, each measured over 30 rounds between 4 Hard bots (seed 31, site rule), then the 10 best checked again over 90 other rounds (seed 32). The gap to the site is the sum of the scaled gaps, with the share of offers taken by price band and the consensus. The search took 4 min.

The best setting has a gap of 29.47, worse than the Hard v3's (23.48 on the same seed 32). It trades far too little: 4.65 trades per pair of players, against 9.44 on the site. The space with γ is 4 times larger, and 3000 draws did not find a setting as good as the Hard v3 (`resultats/phase5u/calibration_hard_v4.md`).

## Around the Hard v3

So I started again from the Hard v3, varying only γ, goal_worth and base: γ ∈ {1; 1.5; 2; 3}, goal_worth ∈ {12; 16; 20; 25; 30}, base ∈ {0; 1; 2; 3}, so 80 settings, measured as in the second check (90 rounds, seed 32).

| Best setting at each γ (seed 32) | gap to the site |
|---|---|
| γ = 1 (the Hard v3: goal_worth 16, base 1) | 23.48 |
| **γ = 1.5 (goal_worth 20, base 1)** | **19.43** |
| γ = 2 (goal_worth 25, base 2) | 21.21 |
| γ = 3 (goal_worth 30, base 3) | 51.61 |

The γ = 1.5 setting is the best of the 80, but it is chosen on this very seed: its gap there is a little flattering (`resultats/phase5u/autour_v3.txt`).

## On rounds never seen

The stopping rule was set in the plan: the chosen setting must have a smaller gap than the Hard v3 on rounds no search has seen. Both settings played the same 600 rounds between 4 Hard bots, on four seeds.

| Seed (600 rounds) | Hard v3 | γ = 1.5 |
|---|---|---|
| 33 | 22.90 | 22.16 |
| 34 | 22.31 | 22.65 |
| 35 | 22.61 | 22.82 |
| 36 | 23.07 | 23.42 |
| mean | 22.72 | 22.76 |

The new setting goes below the Hard v3 on seed 33 only, and not on the other three. On average, the two are even. The stopping rule applies: the Hard v3 stays the Hard of the mixed table.

The measure-by-measure breakdown, on seed 33, shows where the gain is lost (`resultats/phase5u/comparaison.txt`):

| Measure | figgie.com | Hard v3 | γ = 1.5 |
|---|---|---|---|
| share of non-goal offers taken at $4-6 | 0.06 | 0.14 | **0.07** |
| trades per pair of players | 9.44 | 6.02 | 7.04 |
| best non-goal bid | $5 | $4 | $3 |
| share of goal offers taken at $7-10 | 0.12 | 0.09 | 0.06 |

The targeted flaw is fixed, and the Hard trades a little more. But it bids less for non-goal cards, and it buys the goal less at $7-10. With γ = 1.5 and goal_worth 20, a suit at 50% is worth $8.07 instead of $9: the exponent also lowers fairly likely suits, which are often the goal. Overall, what the Hard gains on one side, it loses on the other.

## The robustness test

The γ = 1.5 Hard does not replace the Hard v3, but it can answer a question left open in phase 5t. Does part of `v4c_achat_v4`'s gains come from the Hard v3 overpaying for non-goal cards? I replayed phase 5t's reduced tournament with two changes: this Hard fills the mixed table, and it is added to the single opponents. Same deals, same command, and nothing is promoted or replaced. The tournament took 3 h 10 on 10 cores. The `HardBotShaped` class (name `hard_simule_forme`) only serves this test.

`v4c_achat_v4` passes the entry rule with 4 and with 5 players. All the references have their whole interval below 0, except `v4c_achat_v3`, whose interval contains 0 at both sizes. As the gap reference minus candidate, in dollars per round:

| Reference | 4 p., Hard v3 (5t) | 4 p., γ Hard | 5 p., Hard v3 (5t) | 5 p., γ Hard |
|---|---|---|---|---|
| `v4c_achat_v3` | +0.60 [-0.39; +1.60] | -0.26 [-1.26; +0.73] | -6.14 [-7.13; -5.14] | **-0.55 [-1.44; +0.33]** |
| "buying" v4c | -10.77 [-11.79; -9.74] | -4.74 [-5.76; -3.72] | -15.62 [-16.49; -14.75] | -8.07 [-8.97; -7.17] |
| quiet v4c | -13.27 [-14.56; -11.97] | -8.52 [-9.65; -7.39] | -16.30 [-17.21; -15.39] | -11.09 [-12.11; -10.07] |
| timed v4c | -14.54 [-15.52; -13.57] | -7.75 [-8.86; -6.64] | -18.09 [-19.11; -17.07] | -12.71 [-13.62; -11.80] |
| v4c | -16.70 [-17.99; -15.40] | -11.35 [-12.63; -10.06] | -14.86 [-16.02; -13.71] | -9.98 [-11.03; -8.94] |

Against three copies of the same Hard, the candidate makes +$43.62 [+42.02; +45.22] per round against the γ Hard with 4 players, against +$55.77 against the Hard v3. With 5 players, it is +$42.74 [+41.33; +44.15] against +$50.03. The other single opponents give exactly phase 5t's numbers: only the mixed table changes with the Hard that fills it.

With a Hard that no longer overpays for non-goal cards at $4-6, `v4c_achat_v4`'s lead over the other v4c bots shrinks by 30 to 56%. Against `v4c_achat_v3`, its lead with 5 players disappears. Phase 5t's gain with 5 players therefore depends on the Hard that fills the mixed table. Only this Hard changes between the two tournaments, but I do not know which of its differences from the Hard v3 matters most.

## Does the bot progress?

There is no new candidate in this phase, so no progress to measure. The Hard v4 does not replace the Hard v3, and `v4c_achat_v4` stays the reference bot: it passes the entry rule with both Hard bots, and at the mixed table it never does worse than `v4c_achat_v3`. But the robustness test changes how phase 5t reads. With this Hard, `v4c_achat_v4` and `v4c_achat_v3` tie at both sizes, and phase 5t's advantage with 5 players is not robust.

## Limits

The γ Hard is not closer to the site than the Hard v3. The robustness test therefore changes the opponent without moving to a more faithful one. It shows that phase 5t's gain depends on the Hard, not which of the two results is the right one.

I only played the reduced tournament, 100 deals, and not the full one.

The Hard and its shape come from a single real 4-player table, against Rasmus's bot, over 60 rounds.

Everything is still measured on paper or against simulated bots. These numbers are not real gains on figgie.com.

## Reproduce

```bash
cd projets/bot-figgie
python3 -m unittest                                                  # the 151 tests, about 7 s
python3 -m figgie.calibrate --settings 3000 --rounds 30 --keep 10 --lift --consensus --hint --shape \
  --out resultats/phase5u/calibration_hard_v4.json > resultats/phase5u/calibration_hard_v4.md
PYTHONPATH=. python3 resultats/phase5u/autour_v3.py > resultats/phase5u/autour_v3.txt
PYTHONPATH=. python3 resultats/phase5u/comparaison.py > resultats/phase5u/comparaison.txt         # seed 33
PYTHONPATH=. python3 resultats/phase5u/comparaison.py 34 > resultats/phase5u/comparaison_34.txt  # then 35 and 36
python3 -m figgie.tournoi --site --candidates v4c_achat_v4 --rounds 10 --deals 100 --no-tables --filler hard_simule_forme \
  --opponents heuristique sniper bayesien marginal hard_simule hard_simule_v2 hard_simule_v3 hard_simule_forme --references \
  --mixed v4c_achat_v3 v4c_achat hard_simule_v2 bayesien marginal adaptatif_v3 adaptatif_v4b adaptatif_v4c \
          v4c_calme_60 v4c_vente_60 exploiteur exploiteur_lecteur vendeur parieur v4c_temps \
  --out resultats/phase5u/tournoi_forme.json
```

On 10 cores, the search takes 4 min and the tournament 3 h 10. The outputs are in `resultats/phase5u/`. To get this phase's exact code back: `git checkout phase5u-figgie`.

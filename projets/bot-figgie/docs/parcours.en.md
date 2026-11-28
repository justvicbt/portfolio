# The Figgie bot's journey, from phase 0 to the final version

*Version française : [parcours.fr.md](parcours.fr.md)*

Figgie is the market card game invented at Jane Street. Each player gets cards of four suits. A secret suit, the goal, pays $10 per card at the end of the round, and the player who holds the most of it shares the rest of the pot. For 4 minutes, everyone buys and sells at the same time, without knowing which suit is the goal. The others' prices give away what they know.

I built this bot in 27 phases, from phase 0 to phase 5v. Each one has its doc, its tournament with numbers and its git tag. This document tells the whole journey and gathers the key numbers in one place. It also explains how to replay a real round with the final bot. All tournament gains are measured against simulated bots I wrote, and the real rounds are replayed on paper. None of these numbers is a real gain on figgie.com.

## The frozen bot: `v4c_achat_v4`

The final version is `v4c_achat_v4`, the reference bot since phase 5t. Its code no longer changes, and the `version-finale-figgie` tag gets it back. It stacks five ideas, each added in one phase and kept afterwards:

1. The value of a card (phase 2). The bot estimates what a card is worth by Monte Carlo, share of the pot included, and depending on the player across the trade: selling to the leader costs more than selling to someone else. It also counts the cards the trades have revealed.
2. The reading of the site's market (phases 5d and 5s). A signal model, learned on simulated tables, reads the others' quotes by one-minute window and infers which suit is probably the goal. On the site, a bid in the first minute does not mean the same as in the last. Phase 5s learned this model again on tables where the Hard v3 plays, the simulated bot closest to the site.
3. Choosing the setting from the table (phases 5, 5f and 5t). At the start of each round, the bot describes the table it has seen, compares it with 188 training tables by nearest neighbours, and chooses the spread between its buy and sell prices and its margin. Since phase 5f, a setting is judged by the mean gain of all the bot's copies, not of a single one. Phase 5t learned these settings again with the Hard v3.
4. The majority counted on buying only, and over time (phase 5n). Early in the round, the bot does not know yet which suit is the goal. When it buys, its share of the majority counts with a weight min(1, t / 240) ^ 0.5. When it sells, it counts in full, so as not to give away its goal cards cheaply.
5. Trust per player (phases 3 and 5d). From one round to the next of the same game, the bot learns which players to trust when it reads their quotes.

What it learns while playing stops at the current game: whom to trust, and which setting to choose. The models themselves, the reading and the settings, are learned offline, between two phases.

## The journey in five steps

### 1. A simulator and a way to measure (phases 0 and 1)

Before writing a good bot, I needed to know how to measure one. A round's gain varies by about $70 from one deal to another: a mean over a few games says nothing. So each comparison plays the same deals for all bots (duplicate deals), and each gain comes with its 95% confidence interval. Phase 1 moves to continuous time, with a single quote per player and a reaction time. Speed weighs heavily there: the sniper, which only takes badly placed quotes, becomes the second best bot.

### 2. The value of cards (phases 2 and 3)

Phase 2's "marginal" bot computes what a card is worth depending on who buys it. It beats every opponent of the zoo, with 4 as with 5 players, and beats the bayesian, the reference at the time, by $20.6 per round. It becomes the reference bot. Phase 3 adds the reading of the market: the bot guesses the goal much better, but barely wins more. The information arrives when the market is already almost dead.

### 3. The exploiters (phases 4 to 5i)

An automatic search finds opponents that beat the marginal bot when it is in the minority at the table. With fixed settings, each bot has its counter-strategy. Hence phase 5's adaptive bot, which recognises the table and changes its setting. Each version fixes the previous one's weakness and opens another, as in rock-paper-scissors. Phase 5f finds why: training judged a setting by the gain of a single copy, while the test judged all the copies together. Phase 5i replaces the minority test with a mixed table, where the candidate and the reference play with simulated Hard bots. That is the entry rule for everything after: a candidate is refused if a single reference does clearly better than it at this table.

### 4. Getting closer to the site (phases 5c to 5u)

The logs of real games by Rasmus Suonio, 60 rounds of his bot against three "Hard" bots of figgie.com, changed the project. The simulator was far from the site: 53 trades per round on figgie.com, between 6 and 22 at my tables. I added the site's quoting rule, then a simulated Hard bot calibrated on these rounds (5c), recalibrated on the share of offers taken (5j), and finally the Hard v3 (5r). The latter gets a hint about the goal that becomes surer over time, because the site's bots find the goal as the round goes on without reacting to anything public. Replaying the real rounds "on paper", my bot in place of Rasmus's, gives a measure where the others' market does not depend on the simulator.

### 5. Three promotions (phases 5n, 5s and 5t)

Once the mixed table and the simulated Hard were in place, three candidates passed it:
- the "buying" v4c (5n), which no longer counts its majority in full when buying early in the round;
- `v4c_achat_v3` (5s), with the reading learned again;
- `v4c_achat_v4` (5t), with the settings learned again.

Phase 5u then tested how solid the last promotion is.

## Dead ends and stopping rules

Most phases promoted no bot, and that is a good part of what I learned. In the last phases, each plan set a stopping rule in advance, so as not to keep searching until a pleasing number turned up. A few examples:
- 5g. Having all copies play the same setting does not reduce what the exploiter takes from them: when they agree, it is on the wrong setting. I did not write a v4d on this idea.
- 5k. A v4c that buys nothing in the first minute wins its trades, but leaves the majority to the others. It is refused.
- 5p. Reading the suit better at the end of the round, tuned in simulation, does no better on the real rounds. The cause was in the simulator.
- 5q. Adding the consensus of bids to the simulated Hard's calibration moves the rest of its market away from the site. No Hard is kept.
- 5u. A Hard that no longer overpays for non-goal cards is not closer to the site overall. The Hard v3 stays.

## Key numbers

### The promotions

Gap new bot minus previous reference, in dollars per round, 95% interval. Phases 5n to 5t measure it at the mixed table, in the full tournament (300 deals of 10 rounds, site rule). The simulator and the bots change from one phase to the next, so these gaps do not add up.

| Phase | New bot | Previous reference | 4 players | 5 players |
|---|---|---|---|---|
| 2 | marginal | bayesian (alone against three) | +20.6 [+18.6; +22.6] | +21.7 [+19.5; +23.9] |
| 5n | "buying" v4c | marginal | +18.54 [+17.43; +19.65] | +14.42 [+13.43; +15.42] |
| 5s | `v4c_achat_v3` | "buying" v4c | +10.33 [+9.74; +10.93] | +10.96 [+10.40; +11.52] |
| 5t | `v4c_achat_v4` | `v4c_achat_v3` | -0.47 [-1.07; +0.12] | +5.75 [+5.22; +6.29] |

Sources: the docs of phases 2, 5n, 5s and 5t. In the phase docs, these gaps are written the other way round, reference minus candidate.

### The frozen bot against each opponent

In phase 5t's full tournament, alone against three copies of the same opponent, in dollars per round:

| Opponent | 4 players | 5 players |
|---|---|---|
| Hard v3 (the closest to the site) | +55.37 [+54.50; +56.23] | +50.67 [+49.95; +51.40] |
| heuristic | +45.05 [+43.87; +46.23] | +42.28 [+41.35; +43.22] |
| phase 5c Hard | +35.82 [+34.88; +36.77] | +32.65 [+31.87; +33.43] |
| sniper | +32.95 [+32.12; +33.77] | +31.80 [+31.15; +32.46] |
| bayesian | +32.08 [+31.07; +33.08] | +33.25 [+32.18; +34.32] |
| recalibrated Hard (5j) | +14.79 [+13.74; +15.83] | +11.96 [+11.09; +12.82] |
| marginal | +12.34 [+11.84; +12.85] | +9.99 [+9.50; +10.48] |

It beats each of them, with a whole interval above 0. Its hardest opponent is phase 2's marginal bot.

### How solid the last promotion is

In phase 5u, I replaced the mixed table's Hard v3 with a Hard that no longer overpays for non-goal cards. `v4c_achat_v4` still passes the entry rule, but it only ties with `v4c_achat_v3`: +$0.26 [-0.73; +1.26] with 4 players and +$0.55 [-0.33; +1.44] with 5. Its phase 5t lead with 5 players therefore depends on the simulated Hard that fills the table.

### The real rounds, replayed on paper

Rasmus's 60 rounds, replayed with each bot in place of his, estimated majority included. The score is what the bot makes beyond Rasmus's real bot in the same round (`resultats/phase5v/rejeu_papier.txt`). The gap with the frozen bot is paired round by round, on the same possible hands of the others (`resultats/phase5v/ecarts_papier.txt`).

| Bot | Score per round | Frozen bot minus this bot |
|---|---|---|
| `v4c_achat_v4` (frozen) | +0.37 [-14.72; +15.47] | |
| `v4c_achat_v3` | -9.37 [-25.09; +6.35] | +9.74 [+4.00; +15.49] |
| "buying" v4c | -18.21 [-29.49; -6.93] | +18.58 [+5.10; +32.06] |
| bayesian | -55.20 [-70.68; -39.72] | +55.57 [+38.78; +72.37] |
| marginal | -55.61 [-72.24; -38.98] | +55.99 [+40.22; +71.75] |

On paper, the frozen bot roughly ties with Rasmus's bot. As a paired gap, it does better than each of the previous reference bots. The replay is optimistic: every take is served, and the site's bots do not react to what mine does. The Hard v3 bots, against which the bot learned its settings, were themselves calibrated on these 60 rounds: the measure is therefore not independent of training.

## Replay a real round

```bash
cd projets/bot-figgie
python3 -m figgie.reel --story 3                     # round 3, replayed by the frozen bot
python3 -m figgie.reel --story 3 --bot v4c_achat_v3  # the same one, by another bot
```

The command takes one of the 60 rounds (0 to 59) and replays it on paper at Rasmus's seat. It keeps the memory of the earlier rounds of the same session, as the full replay does, and prints three things. First, what the bot's reading believes about the real goal suit at 0, 60, 120, 180 and 239 s, seen from Rasmus's seat with the real trades. Then each of its takes, with the time, the suit, the price and the seat across the trade. Finally, its score for the round. In round 3, the goal is clubs. The reading gives it 49% at the start, 41% at 2 minutes, then 100% from 3 minutes on. The bot makes 14 takes: it buys a club at $8 at 62 s, sells a club at $20 at 198 s, and mostly sells spades and diamonds at $3 or $4. It ends $10.95 above Rasmus's bot. The command prints in French, like the rest of the code.

A test checks that a round told on its own gives exactly the score, the number of takes and the reading of the full replay. It catches four deliberate mistakes: forgetting the session's memory, reading the round without the earlier ones, drawing other possible hands for the others, and ignoring the bot's reading model. The command only reads the logs already in `donnees/rasmus`. It never connects to figgie.com.

## What I take from it

Measure before improving. Without duplicate deals and intervals, half of my "progress" would have been noise.

What training measures must be what the test measures. Until phase 5f, the bot learned from the gain of a single copy and was judged on all the copies together.

A score that leaves out part of the game favours the bots that leave it out too. Without the majority, the replay of the real rounds put the bayesian ahead for two phases.

The simulator decides what gets learned. Changing the simulated Hard changed verdicts as early as phase 5j. The last gain with 5 players disappears when this Hard changes, while the bot itself has not changed.

A stopping rule set in advance saves time. It stopped several leads, among them those of phases 5g, 5p, 5q and 5u, which could have run for days.

## Limits

All the tournament opponents are bots I wrote. The simulated Hard and the site reading come from a single real 4-player table, against Rasmus's bot, over 60 rounds. Nothing says the site behaves the same way with 5 players. No number measures the bot's level against humans.

The bot does not play on figgie.com. The site publishes no terms of use and says nothing about bots, and I will not automate any game without written consent from Jane Street. Phase 6 waits for it.

All these numbers are measured on paper or against simulated bots. They are not real gains on figgie.com.

## Reproduce

```bash
cd projets/bot-figgie
git checkout version-finale-figgie
python3 -m unittest                                                  # the 152 tests, about 8 s
python3 -m figgie.reel --paper v4c_achat_v4 v4c_achat_v3 v4c_achat marginal bayesien --majority \
  > resultats/phase5v/rejeu_papier.txt                               # about 25 s
PYTHONPATH=. python3 resultats/phase5v/ecarts_papier.py > resultats/phase5v/ecarts_papier.txt
python3 -m figgie.reel --story 3
```

Each phase's tournaments can be run again with the commands in its doc.

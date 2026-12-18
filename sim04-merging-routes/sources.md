# Sources and fact check: crowd simulation, two routes join into one

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Exit routes should not narrow along their length | SGSA egress page: "Exit routes should not narrow at any point along their length unless mitigating measures are in place" (also in `04-exit-flow-rates/sources.md`) | Green Guide ch. 10 (referenced by SGSA) | |
| A final exit should be at least as wide as the escape routes it serves (where flows merge, their combined width) | Approved Document B Vol 2 (2026), 5.20: "The width of a final exit should be at least the same as the minimum required width of the escape" route(s) it serves | DfE Building Bulletin 100, 4.3.2.13 (merging flows): "final exit (W) should be no less than the width of the stair plus the width of the storey exit" | US OSHA 29 CFR 1910.36(g): "the width of the exit and exit discharge must be at least equal to the width of the exit access" |
| Merging slows people before the merge | Zhang et al. 2012, T-junction experiments (arXiv 1112.5299 and 1207.5688): "the velocities in front of the merging are significantly lower than that in the main stream at the same densities" | Zhang & Seyfried 2015 (arXiv 1508.06789): flow reduced at a T-junction and other changes of geometry | |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (paper revisited) |
| Desired walking speed 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: design speed 1.25 m/s |

(Full quotes for these two rows: `sim01-exit-choice/sources.md`.)

## Results
Seed 7: joins into 2.5 m 2:16, into 5.5 m 1:44 (time for all 400 to pass the end of the corridor; people arrive at 2.5 per second per route). Six crowds: 2:15 to 2:17 vs 1:44 to 1:47.

## Model limits (stated on the card or in the caption)
- Illustrative simulation of one layout, not an assessment of a real venue.
- Same physics as sim01 (`_tools/crowd/sim2.js`, general layouts). Added beyond the 2000 paper: hard walls (nobody is pushed through a wall), people start over the first 0 to 4 s unless the scenario says otherwise, queues fan out in front of doors.
- Doors in these scenes are 2 m or wider on purpose: in tests the model clogged far worse than real crowds at doors under about 1.5 m, so narrow doors were left out.
- The card's range comes from the shown crowd plus 5 other random crowds; the scene is only rendered if its message holds in all 6 (`check` in `_tools/crowd/scenes.py`).

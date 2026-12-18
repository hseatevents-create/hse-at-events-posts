# Sources and fact check: crowd simulation, lose the biggest exit

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Exit capacity is checked with the largest exit discounted, in case a fire makes it unusable | Northamptonshire Fire and Rescue Service, "Guide to assessing your occupancy limit": "discount the highest one. That way, even if a fire made that way out completely inaccessible we would still be able to safely exit using the rest of the exits" | DfE Building Bulletin 100, 4.3.2.13 Calculating exit capacity: "largest exit should be discounted" | *Fire Safety in Buildings* (Emerald), "Means of escape in commercial and retail premises": "When calculating the exit capacity, one must remember to discount the largest exit" |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (paper revisited) |
| Desired walking speed 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: design speed 1.25 m/s |

(Full quotes for these two rows: `sim01-exit-choice/sources.md`.)

## Results
Seed 7: all open 0:37, biggest blocked 1:03. Six crowds: 0:34 to 0:37 vs 0:59 to 1:03.

## Model limits (stated on the card or in the caption)
- Illustrative simulation of one layout, not an assessment of a real venue.
- Same physics as sim01 (`_tools/crowd/sim2.js`, general layouts). Added beyond the 2000 paper: hard walls (nobody is pushed through a wall), people start over the first 0 to 4 s unless the scenario says otherwise, queues fan out in front of doors.
- Doors in these scenes are 2 m or wider on purpose: in tests the model clogged far worse than real crowds at doors under about 1.5 m, so narrow doors were left out.
- The card's range comes from the shown crowd plus 5 other random crowds; the scene is only rendered if its message holds in all 6 (`check` in `_tools/crowd/scenes.py`).

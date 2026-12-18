# Sources and fact check: crowd simulation, a van parked in the exit route

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Routes to emergency exits and the exits must be kept clear at all times (England and Wales) | Regulatory Reform (Fire Safety) Order 2005, article 14 (legislation.gov.uk) | firesafetylaw.co.uk, Article 14: "the responsible person must ensure that routes to emergency exits from premises and the exits themselves are kept clear at all times" | Arinite, "Fire exits and escape routes": "Routes and exits must be kept clear at all times… Article 14" |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (paper revisited) |
| Desired walking speed 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: design speed 1.25 m/s |

(Full quotes for these two rows: `sim01-exit-choice/sources.md`.)

## Results
Seed 7: clear 0:50, van 1:30. Six crowds: 0:48 to 0:51 vs 1:30 to 1:32. The van leaves 2 m of the 4 m route.

## Model limits (stated on the card or in the caption)
- Illustrative simulation of one layout, not an assessment of a real venue.
- Same physics as sim01 (`_tools/crowd/sim2.js`, general layouts). Added beyond the 2000 paper: hard walls (nobody is pushed through a wall), people start over the first 0 to 4 s unless the scenario says otherwise, queues fan out in front of doors.
- Doors in these scenes are 2 m or wider on purpose: in tests the model clogged far worse than real crowds at doors under about 1.5 m, so narrow doors were left out.
- The card's range comes from the shown crowd plus 5 other random crowds; the scene is only rendered if its message holds in all 6 (`check` in `_tools/crowd/scenes.py`).

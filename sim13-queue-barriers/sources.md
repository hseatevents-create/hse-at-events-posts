# Sources and fact check: crowd simulation, queue barriers left in the exit

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Routes to emergency exits must be kept clear at all times (England and Wales) | Regulatory Reform (Fire Safety) Order 2005, article 14 (quotes in `sim07-van-in-exit-route/sources.md`) | HSE, Put crowd controls in place: before letting people in, "ensure all exits are unlocked, pedestrian routes are clear" | HSE, Using barriers at events: barriers must not present greater risks than those they are meant to control |
| US workplace rule: exit routes free and unobstructed | OSHA 29 CFR 1910.37 | | |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (paper revisited) |
| Desired walking speed 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: design speed 1.25 m/s |

(Full quotes for these two rows: `sim01-exit-choice/sources.md`.)

## Results
Seed 7: 2:26 vs 0:27. Six crowds: 2:26 to 2:30 vs 0:26 to 0:27.

## Model limits
- Nobody climbs, moves or pushes over a barrier. Real crowds might, which is a hazard of its own.
- Illustrative simulation of one layout, not an assessment of a real venue.
- Same physics as sim01 (`_tools/crowd/sim2.js`): hard walls, people start over the first 0 to 4 s unless the scenario says otherwise, doors 2 m or wider.
- The card's range comes from the shown crowd plus 5 other random crowds; the video is only made if its message holds in all 6 (`check` in `_tools/crowd/scenes3.py`).

## Links
- https://www.hse.gov.uk/event-safety/crowd-management-controls.htm
- https://www.hse.gov.uk/event-safety/using-barriers.htm
- https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.37

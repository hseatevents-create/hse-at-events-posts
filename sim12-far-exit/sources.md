# Sources and fact check: crowd simulation, walk to the far exit

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Crowds overload the familiar exit while others stay underused | NIST, The Station Nightclub Fire: "About two-thirds of the occupants attempted to leave through the main entrance; many were unsuccessful"; a crowd crush occurred there within 90 s | ICC, Remembering The Station Nightclub Fire: three other exits were open and marked, most people never realised | Sun et al. 2021, *Sensors* 21(4):1353 (see sim01) |
| Staff guiding people to exits is the most effective strategy | van der Wal et al. 2021, *Safety Science* 136:105121 (126 real evacuation videos; quote in sim01) | Wang et al. 2014, *Scientific World Journal* (sim01) | |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (paper revisited) |
| Desired walking speed 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: design speed 1.25 m/s |

(Full quotes for these two rows: `sim01-exit-choice/sources.md`.)

## Results
Seed 7: 1:22 vs 0:53. Six crowds: 1:22 to 1:24 vs 0:51 to 0:53. Blue group, setting off to out: 59 s vs 28 s on average; lower in B in all six crowds.

## Model limits
- In A nobody switches exit. Some real people would, so A shows the effect at its strongest.
- Illustrative simulation of one layout, not an assessment of a real venue.
- Same physics as sim01 (`_tools/crowd/sim2.js`): hard walls, people start over the first 0 to 4 s unless the scenario says otherwise, doors 2 m or wider.
- The card's range comes from the shown crowd plus 5 other random crowds; the video is only made if its message holds in all 6 (`check` in `_tools/crowd/scenes3.py`).

## Links
- https://www.nist.gov/disaster-failure-studies/station-nightclub-fire-2003
- https://www.iccsafe.org/building-safety-journal/bsj-dives/remembering-the-station-nightclub-fire/
- https://doi.org/10.1016/j.ssci.2020.105121

# Sources and fact check: 3D crowd simulation: a merch stand on the way out

Checked 31 December 2026, mostly from search extracts of the pages named.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Stands must not block the way | HSE, *Assess crowd safety risks* (crowd-management-assess.htm): "Stalls and concessions obstructing crowd movement and leading to congestion at entrances and exits" | HSE, *Crowd controls inside the venue* (crowd-management-control-inside.htm): pedestrian routes are not blocked by attractions, stalls and concessions | UK government, *Fire safety risk assessment: open air events and venues*: keep escape routes from being obstructed by vehicles, stalls etc.; Telford & Wrekin ESAG says the same |
| The narrowest point sets the capacity | Warwickshire County Council: the narrowest part of the route must be at least the required width | Trusted Institute, egress guide: capacity is governed by the narrowest component | New Zealand C/VM2, quoted by Fire Safety Academy: check the whole length of the escape route |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (arXiv 2310.20506) |
| Walking speed about 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: 1.25 m/s |

Full quotes for the model rows: `sim01-exit-choice/sources.md`.

## Results
Seed 7: 1:22 against 0:36. Six crowds: 1:20 to 1:23 and 0:35 to 0:36.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Model: `_tools/crowd/sim2.js`; scene: `_tools/crowd/scenes5.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours come from the simulated positions: people within 1 m, per m².

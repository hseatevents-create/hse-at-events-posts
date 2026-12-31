# Sources and fact check: 3D crowd simulation: a coffee queue across the way out

Checked 31 December 2026, mostly from search extracts of the pages named.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Queues must not block the way out | HSE, *Put crowd controls in place* (hse.gov.uk/event-safety/crowd-management-controls.htm): "Queuing should not block emergency access routes" | *The event safety guide*, HSG195 2nd ed. (buckinghamshire.gov.uk copy): potential queuing should not obstruct pathways | Definitive Security 2026: space for queues without obstructing public areas or emergency routes |
| Food and sales points cause blockages | HSE, *Assess crowd safety risks* (crowd-management-assess.htm): stalls and concessions obstructing crowd movement | HSE, *Crowd controls inside the venue* (crowd-management-control-inside.htm): routes not blocked by stalls and concessions | OnePlan: trader queues can take away a planned route |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (arXiv 2310.20506) |
| Walking speed about 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: 1.25 m/s |

Full quotes for the model rows: `sim01-exit-choice/sources.md`.

## Results
Seed 7: 1:19 against 0:38. Six crowds: 1:16 to 1:19 and 0:38 to 0:39.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Model: `_tools/crowd/sim2.js`; scene: `_tools/crowd/scenes5.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours come from the simulated positions: people within 1 m, per m².

# Sources and fact check: crowd simulation, one exit gate panel left shut

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Door flow rises in step with door width | Seyfried et al. 2009, "New insights into pedestrian flow through bottlenecks" (arXiv physics/0702004): "The data show a linear growth of the flow with the width" | Kretz, Grünebohm & Schreckenberg 2006 (arXiv physics/0610077): specific flux constant for wider bottlenecks | Ren et al. 2019 (arXiv 1912.07935): "A linear relation between flow and bottleneck width is obtained" |
| UK exit sizing is per metre of width (82 people per metre per minute, level) | Already sourced for carousel 04 (`04-exit-flow-rates/sources.md`: SGSA egress page, Green Guide worked example, InCrowd) | | |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (paper revisited) |
| Desired walking speed 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: design speed 1.25 m/s |

(Full quotes for these two rows: `sim01-exit-choice/sources.md`.)

## Results
Seed 7: one panel shut 1:20, both open 0:47. Six crowds: 1:17 to 1:20 vs 0:46 to 0:47. Door flow 83 (2.4 m) and 74 (4.8 m) people per metre per minute.

## Model limits (stated on the card or in the caption)
- Illustrative simulation of one layout, not an assessment of a real venue.
- Same physics as sim01 (`_tools/crowd/sim2.js`, general layouts). Added beyond the 2000 paper: hard walls (nobody is pushed through a wall), people start over the first 0 to 4 s unless the scenario says otherwise, queues fan out in front of doors.
- Doors in these scenes are 2 m or wider on purpose: in tests the model clogged far worse than real crowds at doors under about 1.5 m, so narrow doors were left out.
- The card's range comes from the shown crowd plus 5 other random crowds; the scene is only rendered if its message holds in all 6 (`check` in `_tools/crowd/scenes.py`).

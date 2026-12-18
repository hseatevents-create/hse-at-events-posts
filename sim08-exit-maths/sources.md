# Sources and fact check: crowd simulation, does the Green Guide exit maths hold?

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| 82 people per metre per minute, level route; exit time = people ÷ (rate × width) | Already sourced for carousels 04 and 05 (`04-exit-flow-rates/sources.md`, `05-capacity-lowest-of-four/sources.md`: SGSA egress page, SGSA Worked Example B "12.9 x 8 x 82", OnePlan, Macquarie Point note) | | |
| Designing below 82 gives more comfortable flow; many factors reduce flow | SGSA egress page (factor list and comfort note, see `04-exit-flow-rates/sources.md`) | | |
| Arithmetic | 600 ÷ (82 × 3) = 2.439 min = 2 min 26 s | | |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (paper revisited) |
| Desired walking speed 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: design speed 1.25 m/s |

(Full quotes for these two rows: `sim01-exit-choice/sources.md`.)

## Results
Seed 7: everyone out 2:13. Six crowds: 2:09 to 2:13. Maths 2:26. The scene is only rendered if every crowd is within 20% of the maths. Door flow in the model 94 people per metre per minute (it includes the time people need to walk to the door, so the agreement is not forced).

## Model limits (stated on the card or in the caption)
- Illustrative simulation of one layout, not an assessment of a real venue.
- Same physics as sim01 (`_tools/crowd/sim2.js`, general layouts). Added beyond the 2000 paper: hard walls (nobody is pushed through a wall), people start over the first 0 to 4 s unless the scenario says otherwise, queues fan out in front of doors.
- Doors in these scenes are 2 m or wider on purpose: in tests the model clogged far worse than real crowds at doors under about 1.5 m, so narrow doors were left out.
- The card's range comes from the shown crowd plus 5 other random crowds; the scene is only rendered if its message holds in all 6 (`check` in `_tools/crowd/scenes.py`).

# Sources and fact check: crowd simulation, the exit opens into a fenced yard

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Emergency routes and exits must lead as directly as possible to a place of safety (England and Wales) | Regulatory Reform (Fire Safety) Order 2005, article 14(2)(a) (legislation.gov.uk): "emergency routes and exits must lead as directly as possible to a place of safety" | firesafetylaw.co.uk, Article 14 | Arinite, "Fire exits and escape routes" (Article 14 requirements) |
| Exit routes should not narrow | SGSA egress page (see `04-exit-flow-rates/sources.md`) | | |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (paper revisited) |
| Desired walking speed 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: design speed 1.25 m/s |

(Full quotes for these two rows: `sim01-exit-choice/sources.md`.)

## Results
Seed 7: open ground 0:44, yard 1:19. Six crowds: 0:43 to 0:45 vs 1:19 to 1:21. Both runs measure the same line, 8 m outside the door (the yard's gate line).

## Model limits (stated on the card or in the caption)
- Illustrative simulation of one layout, not an assessment of a real venue.
- Same physics as sim01 (`_tools/crowd/sim2.js`, general layouts). Added beyond the 2000 paper: hard walls (nobody is pushed through a wall), people start over the first 0 to 4 s unless the scenario says otherwise, queues fan out in front of doors.
- Doors in these scenes are 2 m or wider on purpose: in tests the model clogged far worse than real crowds at doors under about 1.5 m, so narrow doors were left out.
- The card's range comes from the shown crowd plus 5 other random crowds; the scene is only rendered if its message holds in all 6 (`check` in `_tools/crowd/scenes.py`).

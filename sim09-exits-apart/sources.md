# Sources and fact check: crowd simulation, three exits, one fire

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Two exits close enough for one fire to block both count as one | Northamptonshire Fire and Rescue Service occupancy guide: "if two exits are close enough together that a single fire could reasonably make them both inaccessible then we count them as a single exit for occupancy purposes" | *Fire Safety in Buildings* (Emerald): exits "close together, making them both inaccessible in the event of a fire" | |
| Alternative escape routes at least 45 degrees apart (UK) | Approved Document B Vol 2 (gov.uk, 2026 PDF): alternative escape routes "are in directions 45 degrees or more apart" | Approved Document B Vol 2 2020, Welsh Government edition: "they are in directions 45º or more apart" | IFSEC Global: "the routes must be more than 45 degrees apart" |
| US codes: exits at least half the diagonal apart | Ohio Building Code 4101:1-10-01 (IBC 1007.1.1): "placed a distance apart equal to not less than one-half of the length of the maximum overall diagonal dimension" | FEMA/USFA *Plans Review for Fire and Life Safety*: "Separated by at least one-half the diagonal distance… If one is blocked by fire or smoke, the other may be used" | Brentwood TN plan review checklist (NFPA 101): "separated by 1/2 the maximum diagonal dimension" |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (paper revisited) |
| Desired walking speed 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: design speed 1.25 m/s |

(Full quotes for these two rows: `sim01-exit-choice/sources.md`.)

## Results
Seed 7: exits together 1:31, spread 0:50. Six crowds: 1:31 to 1:33 vs 0:48 to 0:50. Everyone uses their nearest exit that is still open.

## Model limits (stated on the card or in the caption)
- Illustrative simulation of one layout, not an assessment of a real venue.
- Same physics as sim01 (`_tools/crowd/sim2.js`, general layouts). Added beyond the 2000 paper: hard walls (nobody is pushed through a wall), people start over the first 0 to 4 s unless the scenario says otherwise, queues fan out in front of doors.
- Doors in these scenes are 2 m or wider on purpose: in tests the model clogged far worse than real crowds at doors under about 1.5 m, so narrow doors were left out.
- The card's range comes from the shown crowd plus 5 other random crowds; the scene is only rendered if its message holds in all 6 (`check` in `_tools/crowd/scenes.py`).

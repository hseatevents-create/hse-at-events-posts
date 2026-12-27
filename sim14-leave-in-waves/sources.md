# Sources and fact check: crowd simulation, leave all at once or in waves

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Phased departures are advised for larger crowds | HSE, Put crowd controls in place: "For larger crowds, encourage phased arrivals and departures" (examples: staggered finishes, entertainment after the main event, good catering) | UNOCT, Operational Guide on Crowd Management for Major Sporting Events (Dec 2025): spread arrival and departure through staggered scheduling to reduce density | CISA, Evacuation Planning Guide for Stadiums: lists staggered evacuation and movement by section |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (paper revisited) |
| Desired walking speed 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: design speed 1.25 m/s |

(Full quotes for these two rows: `sim01-exit-choice/sources.md`.)

## Results
Seed 7: last person out 1:22 vs 1:26; average from setting off to out 39 s vs 21 s. Six crowds: 39 to 40 s vs 21 to 22 s; all out 1:21 to 1:22 vs 1:24 to 1:26. A longer gap between blocks (31 s) made the total clearly longer (1:23 vs 1:44), so the gap was set to 20 s.

## Model limits
- The average counts from when a person sets off. In B people first wait in their own place; that wait is not counted, and the card and caption say so.
- For planned departures only. In an emergency the venue's evacuation plan applies (said on the card and in the caption).
- Illustrative simulation of one layout, not an assessment of a real venue.
- Same physics as sim01 (`_tools/crowd/sim2.js`): hard walls, people start over the first 0 to 4 s unless the scenario says otherwise, doors 2 m or wider.
- The card's range comes from the shown crowd plus 5 other random crowds; the video is only made if its message holds in all 6 (`check` in `_tools/crowd/scenes3.py`).

## Links
- https://www.hse.gov.uk/event-safety/crowd-management-controls.htm
- https://www.un.org/counterterrorism/sites/default/files/2025-12/Crowd_Management_Paper_UNOCT_Dec_2025.pdf
- https://www.cisa.gov/sites/default/files/publications/evacuation-planning-guide-stadiums-508.pdf

# Sources and fact check: 3D crowd simulation: one aisle or two

Checked 31 December 2026, mostly from search extracts of the pages named.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| One aisle: 7 to 12 seats in a row, depending on the space between rows; aisles at both ends: 14 to 24 and more | Cheshire Fire & Rescue, *Small and medium places of assembly*: 300 to 324 mm 7 / 14 seats, up to 425 to 449 mm 12 (maximum in a single direction) / 24 | Warwickshire County Council, *Safe occupant capacity*: same table; "no seat should be more than 7 seats away from a gangway" unless the seatway is wider | Working Environments, *Guide to setting out non fixed seating*: same table; Hong Kong FEHD uses the same one-aisle limits (7 to 12) |
| Aisles at the ends of the rows matter for getting out | Bradford Council, *School hall occupancy*: at most 14 seats, 7 to the nearest gangway | Hereford fire capacity guide: 14 with a gangway at each end, 7 with one | HSE, *Crowd controls inside the venue* (crowd-management-control-inside.htm): enough space between rows |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (arXiv 2310.20506) |
| Walking speed about 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: 1.25 m/s |

Full quotes for the model rows: `sim01-exit-choice/sources.md`.

## Results
Seed 7: 1:24 against 0:56. Six crowds: 1:22 to 1:25 and 0:55 to 0:56. Rows are 1 m apart back to back, aisles 1.4 m, exit 2.4 m. Local rules differ; 7 to 12 is UK guidance.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Model: `_tools/crowd/sim2.js`; scene: `_tools/crowd/scenes5.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours come from the simulated positions: people within 1 m, per m².

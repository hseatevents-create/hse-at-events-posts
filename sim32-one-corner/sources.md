# Sources and fact check: 3D crowd simulation: one corner in the exit route

Checked 31 December 2026, mostly from search extracts of the pages named.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| People slow down at a corner, most near the inside | Hannun, Dias et al. 2022, *PLOS ONE* 17 (PubMed 35239720): speed drops more with sharper turns, most near the inner corner | Dias et al. 2013, ATRF: walking speed drops at the corner and is regained after it | IOP Conf. Ser. 572 (2019) 012114: speed falls when approaching the turn |
| A right-angle exit route lets people out more slowly than a straight one | Dias, Sarvi, Shiwakoti & Burd 2012, *Transportation Research Record* 2312: lower flow, longer escape times (ants and simulation) | Dias & Sarvi 2016, ATRF: sharper corners act as a bottleneck | Hannun et al. 2022: avoid sharp turns where crowds gather |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (arXiv 2310.20506) |
| Walking speed about 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: 1.25 m/s |

Full quotes for the model rows: `sim01-exit-choice/sources.md`.

## Results
Seed 7: 1:20 against 2:42 (2 times). Six crowds: 1:20 to 1:24 and 2:38 to 2:43. **Against this:** arXiv 2603.20593 found no notable difference in flow before and after a corner when people only turned and did not merge. Our effect is larger than in tests with people; said on the card and in the caption.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Model: `_tools/crowd/sim2.js`; scene: `_tools/crowd/scenes5.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours come from the simulated positions: people within 1 m, per m².

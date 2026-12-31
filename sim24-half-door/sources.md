# Sources and fact check: 3D crowd simulation: one half of the door is bolted

Checked 31 December 2026, mostly from search extracts of the pages named.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Only the part that opens counts as exit width | Singapore Civil Defence Force, *Fire Code Handbook* ch. 2: if one leaf is bolted, only the other leaf's clear width counts | Mauritius Fire Code ch. 2: same rule | Lori Greene, iDigHardware: clear width measured to the edge of the closed inactive leaf |
| Check that exits are unlocked and unbolted before people come in | HSE, *Put crowd controls in place* (hse.gov.uk/event-safety/crowd-management-controls.htm): "ensure all exits are unlocked" | Audlem Public Hall fire checklist 2026: "any security bolts, chains, or padlocks are removed" | Telford & Wrekin ESAG guidance: all exits are unlocked; Dover council: exits unlocked and staffed |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (arXiv 2310.20506) |
| Walking speed about 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: 1.25 m/s |

Full quotes for the model rows: `sim01-exit-choice/sources.md`.

## Results
Seed 7: 0:59 against 2:18 (2.3 times). Six crowds: 0:57 to 0:59 and 2:16 to 2:22. Flow normally grows about in line with width, so about 2 times is the realistic figure; said on the card and in the caption.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Model: `_tools/crowd/sim2.js`; scene: `_tools/crowd/scenes5.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours come from the simulated positions: people within 1 m, per m².

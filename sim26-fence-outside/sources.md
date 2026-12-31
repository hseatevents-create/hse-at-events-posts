# Sources and fact check: 3D crowd simulation: a fence outside the exit

Checked 31 December 2026, mostly from search extracts of the pages named.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| An exit must lead to open space where people can move away | Approved Document B (England), as summed up by Fireresist: a final exit is sited so that people can disperse quickly | Firesafe.org.uk: unrestricted dispersal away from the building; never into an enclosed area | Scottish Government, *Practical fire safety guidance*: pathways so that people can move away from the building |
| Keep the area outside the door free | Queensland, *Building Fire Safety Regulation 2008* s 7: nothing within 2 m outside a final exit | *The event safety guide*, HSG195 2nd ed. (buckinghamshire.gov.uk copy): free from obstruction on either side | Fireresist: a clear route outside; bins, cars and deliveries are the usual blockers |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (arXiv 2310.20506) |
| Walking speed about 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: 1.25 m/s |

Full quotes for the model rows: `sim01-exit-choice/sources.md`.

## Results
Seed 7: 2:24, 1:51, 1:36. Six crowds: 2:16 to 2:25, 1:48 to 1:51, 1:33 to 1:36. The fence is 5 m long; half of the people turn left and half right.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Model: `_tools/crowd/sim2.js`; scene: `_tools/crowd/scenes5.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours come from the simulated positions: people within 1 m, per m².

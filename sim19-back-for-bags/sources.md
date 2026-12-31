# Sources and fact check: 3D crowd simulation: 10 people go back for their bags

Checked 31 December 2026.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| A few people walking against the flow slow the rest | *Safety Science* 207:107561 (2027), 22-storey office drill in Tokyo, 2023: one person going up one floor started a stop wave "across twelve floors" | Kretz et al. 2006, counterflow experiment (arXiv cond-mat/0609691): passing time rises from 0 to 0.1 counterflow, "even just a few people approaching" | Averill & Song 2007, NISTIR 7425: longer building evacuation with counterflow on the stairs |
| Do not stop for belongings, do not go back in | Cheshire Fire and Rescue: "Do not stop to collect belongings"; "Stay out" | Avon Fire and Rescue: "Never re-enter the building" | Derbyshire Fire and Rescue instructions: "Do not stop to collect personal belongings" |
| People do turn back at events | HSE, *Assess crowd safety risks*: fans leaving early "may rush back" and "obstruct the flow of people" | HSE HSG154, same point | |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (the paper revisited, arXiv 2310.20506) |
| Walking speed about 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: 1.25 m/s |

Full quotes for the model and exit-choice rows: `sim01-exit-choice/sources.md`, `sim06-voice-alarm/sources.md`.

## Results
Time for the 250 leaving, seed 7: 1:16 / 1:28 / 2:06. Six crowds: 1:13 to 1:17, 1:26 to 1:31, 1:41 to 2:06. The shown crowd is the slowest of the six for 10 people; the range is in the caption.

On Tokyo: those were stairs, not a level exit; the caption says stairs. People step aside for each other in this run (`avoid`), as in sim05.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Physics: `_tools/crowd/sim2.js`; scene: `_tools/crowd/scenes4.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours come from the simulated positions: people within 1 m, per m².

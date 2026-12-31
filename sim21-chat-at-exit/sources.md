# Sources and fact check: 3D crowd simulation: 5 friends stop outside the exit

Checked 31 December 2026.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| People stop near exits and obstruct the flow | HSE, *Assess crowd safety risks*: people may "wait for friends/family at or near entrances/exits and obstruct the flow of people" | HSE HSG154 *Managing crowds safely*: same point ("exits and obstruct the flow of people") | HSE INDG142: poor communication "can lead to people stopping" |
| What stands just past or at an opening affects the flow | "An empirical study on the effect of an obstacle on the inflow process", *Physica A* 2023 (S0378437123003436): one standing person just past an entrance slowed people, but flow per metre did not change significantly | "Experimental study of the effect of the inertness pedestrian", IEEE 2021 (9426721): a standing person "hindered the movement of other pedestrians" | *Physica A* 2023 (S0378437123006179): one person in front of the exit, longer time but not significant |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (the paper revisited, arXiv 2310.20506) |
| Walking speed about 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: 1.25 m/s |

Full quotes for the model and exit-choice rows: `sim01-exit-choice/sources.md`, `sim06-voice-alarm/sources.md`.

## Results
Seed 7: 2:29 against 1:33. Six crowds: 2:20 to 2:30 against 1:32 to 1:35. A run with nobody standing there gives the same as standing to the side (1:33).

Experiments with one standing person found small effects. This run has a group of five across most of a 2 m exit, and they never step aside; that is said on the card and in the caption.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Physics: `_tools/crowd/sim2.js`; scene: `_tools/crowd/scenes4.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours come from the simulated positions: people within 1 m, per m².

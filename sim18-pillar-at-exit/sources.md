# Sources and fact check: 3D crowd simulation: a pillar in front of the exit

Checked 31 December 2026.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Research is split on whether an obstacle in front of an exit helps | Feliciani et al. 2020, *Scientific Reports* (s41598-020-72733-w): "debated for over 15 years", researchers split; positive effect only in some conditions | Garcimartín et al. 2018, *New J. Phys.* 20:123025: "the obstacle has no effect in the passage time distributions" | Echeverría-Huarte et al., *Safety Science* 2027: validation "has remained elusive"; Kretz, simulation study: helpful set-ups "are rare" |
| Obstacles at event venues should generally be avoided for now | Feliciani et al. 2020: "implementing obstacles at event facilities (especially in case of temporary use) should be generally avoided, at least until more and better evidence" | HSE: keep exits and routes clear (*Put crowd controls in place*: "pedestrian routes are clear") | |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (the paper revisited, arXiv 2310.20506) |
| Walking speed about 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: 1.25 m/s |

Full quotes for the model and exit-choice rows: `sim01-exit-choice/sources.md`, `sim06-voice-alarm/sources.md`.

## Results
Time for 95% of the crowd, seed 7: 1:26 clear, 1:36 middle, 1:35 to one side. Six crowds: 1:25 to 1:28, 1:36 to 1:38, 1:33 to 1:35.

95% is used because in the model one person can stand stuck straight behind the pillar for a long time, which a real person would not do.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Physics: `_tools/crowd/sim2.js`; scene: `_tools/crowd/scenes4.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours come from the simulated positions: people within 1 m, per m².

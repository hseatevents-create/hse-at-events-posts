# Sources and fact check: 3D crowd simulation: both exits open, one used

Checked 31 December 2026.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| People tend to leave by the way they know | HSE, HSG154 *Managing crowds safely*, para 170: "People tend to evacuate via the routes and exits with which they are most familiar"; arrangements are needed "to make use of all available exits" | Sun et al. 2021, *Sensors* 21(4):1353; Lovreglio et al. 2021, arXiv 2110.11577 | NIST, Station nightclub fire: about two thirds tried to leave by the main entrance |
| Staff who direct people change which exit is used | van der Wal et al. 2021, *Safety Science* 136:105121 (126 real evacuation videos): staff guidance among the most effective | Wang et al. 2014: "some exits were not used since there was no staff to direct there" | HSG154, para 170 |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (the paper revisited, arXiv 2310.20506) |
| Walking speed about 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: 1.25 m/s |

Full quotes for the model and exit-choice rows: `sim01-exit-choice/sources.md`, `sim06-voice-alarm/sources.md`.

## Results
Seed 7: 1:32 / 1:10 / 0:48. Six crowds: 1:30 to 1:33, 1:08 to 1:10, 0:48 to 0:49.

Assumptions, stated on the card: half of the people still inside follow the steward (those with most to gain by turning round), nobody switches by themselves. Real people may switch when they see a long queue (Kemloh Wagoum et al. 2017).

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Physics: `_tools/crowd/sim2.js`; scene: `_tools/crowd/scenes4.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours come from the simulated positions: people within 1 m, per m².

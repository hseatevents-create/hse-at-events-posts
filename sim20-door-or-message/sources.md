# Sources and fact check: 3D crowd simulation: wider door or clearer message

Checked 31 December 2026.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Average response 1.68 min after an alarm sound, 0.68 min after a recorded voice message | van der Wal et al. 2021, *Safety Science* 136:105121 (their analysis of Lovreglio et al. 2019) | Lovreglio et al. 2019, pre-evacuation database | |
| Voice messages give shorter, more reliable responses than sounders | Purser 2009 (Springer) | Zhou et al. 2019, *IJERPH* 16:5091 | van der Wal et al. 2021 |
| The time before moving can be most of the evacuation time | "The Variation of Pre-movement Time in Building Evacuation" (2019), citing Purser & Bensilum 2001 | Proulx & Fahy 1997, Fire Safety Science 5 | |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (the paper revisited, arXiv 2310.20506) |
| Walking speed about 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: 1.25 m/s |

Full quotes for the model and exit-choice rows: `sim01-exit-choice/sources.md`, `sim06-voice-alarm/sources.md`.

## Results
Seed 7: 3:27 / 3:27 / 1:40. Six crowds: 3:26 to 3:30, 3:27 to 3:30, 1:40 to 1:44.

Start times are spread evenly between 0 and twice the published average (as in sim06). The spread is our assumption, stated on the card. The caption says a packed room is different.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Physics: `_tools/crowd/sim2.js`; scene: `_tools/crowd/scenes4.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours come from the simulated positions: people within 1 m, per m².

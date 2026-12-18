# Sources and fact check: crowd simulation, alarm sound vs voice message

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Average response time: 1.68 min after an alarm sound, 0.68 min after a pre-recorded voice message | van der Wal et al. 2021, *Safety Science* 136:105121: "response times were faster for a prerecorded voice message (0.68 min) and voice alarm (0.87 min) than for an alarm sound only (1.68 min)" (their secondary analysis of Lovreglio et al. 2019) | Lovreglio et al. 2019, pre-evacuation database for egress simulations (the data analysed) | |
| Voice messages give shorter, more reliable responses than sounders | Purser 2009, "Comparisons of evacuation efficiency and pre-travel activity times…" (Springer): "voice alarms provided more reliable and shorter PTAT response times" | Zhou et al. 2019, *IJERPH* 16:5091, summarising Purser's monitored evacuations: "voice alarms provided more reliable and shorter pre-movement response times than sounders" | van der Wal et al. 2021: evacuation alarms "associated with more delayed responses than other communication strategies" |
| A bell is often not understood as a call to evacuate | van der Wal et al. 2021 citing Benthorn & Frantzich 1999: people "mistook the alarm bell for an ordinary unspecified warning or problem" | | |
| Time before moving can be the biggest part of evacuation time | "The Variation of Pre-movement Time in Building Evacuation" (2019, ResearchGate): "premovement time dominates total evacuation time (Purser and Bensilum, 2001)" | Proulx & Fahy 1997, "The Time Delay to Start Evacuation: Review of Five Case Studies", Fire Safety Science 5 | |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (paper revisited) |
| Desired walking speed 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: design speed 1.25 m/s |

(Full quotes for these two rows: `sim01-exit-choice/sources.md`.)

## Results
Scenario: start times uniform between 0 and twice the published average (0 to 3.4 min vs 0 to 1.4 min), so the averages match the data; the spread is our assumption, stated on the card as random. Seed 7: everyone out 3:26 vs 1:40. Six crowds: 3:26 to 3:35 vs 1:36 to 1:40.

## Model limits (stated on the card or in the caption)
- Illustrative simulation of one layout, not an assessment of a real venue.
- Same physics as sim01 (`_tools/crowd/sim2.js`, general layouts). Added beyond the 2000 paper: hard walls (nobody is pushed through a wall), people start over the first 0 to 4 s unless the scenario says otherwise, queues fan out in front of doors.
- Doors in these scenes are 2 m or wider on purpose: in tests the model clogged far worse than real crowds at doors under about 1.5 m, so narrow doors were left out.
- The card's range comes from the shown crowd plus 5 other random crowds; the scene is only rendered if its message holds in all 6 (`check` in `_tools/crowd/scenes.py`).

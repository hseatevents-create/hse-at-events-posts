# Sources and fact check: crowd simulation, the slowest walker sets the time

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Walking frame or rollator: 0.57 m/s on average | Boyce, Shields & Silcock 1999, as tabulated by Proulx & Fahy, NRC Canada: walker/rollator mean 0.57 m/s (0.10 to 1.02) | Two further rows of the same NRC table: 0.35 and 0.36 m/s, so 0.57 is the faster of the measured averages | Shi et al., "Developing a database for emergency evacuation model": rollator 0.35 (0.30 to 0.42) and 0.36 (0.10 to 0.52) |
| Plans should cover the longer time and the help needed | NIFRS, The Evacuation of Disabled People from Buildings: it "may take them longer"; estimate the time and the staff support needed | HM Government, Fire safety risk assessment: means of escape for disabled people (England) | Hampshire & Isle of Wight Fire: identify the number of disabled employees and visitors when planning |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (paper revisited) |
| Desired walking speed 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: design speed 1.25 m/s |

(Full quotes for these two rows: `sim01-exit-choice/sources.md`.)

## Results
Seed 7: 0:27 vs 0:41. Six crowds: 0:27 at most vs 0:35 to 0:45.

## Model limits
- 5 in 100 is a scenario setting, not a statistic. The time depends on where the slow walkers start.
- Nobody helps them in the model; real stewards would.
- Illustrative simulation of one layout, not an assessment of a real venue.
- Same physics as sim01 (`_tools/crowd/sim2.js`): hard walls, people start over the first 0 to 4 s unless the scenario says otherwise, doors 2 m or wider.
- The card's range comes from the shown crowd plus 5 other random crowds; the video is only made if its message holds in all 6 (`check` in `_tools/crowd/scenes3.py`).

## Links
- https://nrc-publications.canada.ca/eng/view/accepted/?id=4fef7a5e-f184-408a-b11f-3ffbf2a61ddf
- https://www.nifrs.org/wp-content/uploads/2021/02/Fire-Safety-Law-The-Evacuation-of-Disabled-People-from-Buildings.pdf
- https://www.gov.uk/government/publications/fire-safety-risk-assessment-means-of-escape-for-disabled-people
- https://www.researchgate.net/publication/222039917_Developing_a_database_for_emergency_evacuation_model

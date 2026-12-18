# Sources and fact check: crowd simulation, lanes form in a two-way corridor

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Lanes form by themselves in two-way flow | Kretz et al. 2006, counterflow experiment in a 2 m corridor (arXiv cond-mat/0609691): "lane-formation including symmetry breaking" | Moussaïd et al. 2012, *PLoS Comput Biol* 8:e1002442: "flows of pedestrians moving in opposite directions spontaneously segregate into lanes" | Feliciani & Nishinari 2016 (arXiv 1610.07185), bidirectional experiments with lane formation and dissolution |
| Lanes break down when walking speeds differ | Moussaïd et al. 2012: "local interactions between slow- and fast-walking pedestrians trigger global breakdowns of organization" | Feliciani & Nishinari 2016: "larger instabilities are observed compared to the unidirectional case. Lane separation and/or appropriate guidance are therefore required" | |
| HSE lists reverse and cross flows in a dense crowd as a hazard | HSE INDG142 "Managing crowds safely": hazards include "reverse or cross flows in a dense crowd" | FGSV *Recommendations on Traffic and Crowd Management for Events*: flags "two-way traffic or cross flows on routes or in areas with high crowd flows" | |
| Labs disagree on how much two-way flow costs | Kretz et al. 2006: "The sum of flow and counterflow in any case turns out to be larger than the flow in all situations without counterflow" | Zhang et al. 2012 (arXiv 1107.5246): "The maximum of the specific flow in unidirectional streams is significantly larger than that in all bidirectional streams examined" | |
| People step aside for oncoming walkers, with a side preference; random sway is part of the model family | Moussaïd et al. 2009 (arXiv 0908.3131): avoidance experiments "show a side preference that is amplified by mutual interactions" | Helbing, Farkas & Vicsek 2000, "Freezing by heating", *PRL* 84:1240 (fluctuation term in the same model) | |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (paper revisited) |
| Desired walking speed 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: design speed 1.25 m/s |

(Full quotes for these two rows: `sim01-exit-choice/sources.md`.)

## Results
Lane order (share of people within 0.4 m sideways and 3 m ahead or behind who walk the same way, averaged every 0.5 s over the middle 14 m): 0.986, 0.973, 0.921, 0.94, 0.983, 0.968 across the six crowds, so the card shows 92%+. Seed 7: last person through at 2:32 (people arrive at 1.2 per second from each end). Six crowds: 2:31 to 2:44. Average walk along the 34 m corridor: 28 s two-way vs 27 s in a one-way reference run with the same 300 people. Without the step-aside rule and sway, the bare model locked two-way flow into a solid jam, which real crowds at this density do not do, so both were added and are stated in the caption.

## Model limits (stated on the card or in the caption)
- Illustrative simulation of one layout, not an assessment of a real venue.
- Same physics as sim01 (`_tools/crowd/sim2.js`, general layouts). Added beyond the 2000 paper: hard walls (nobody is pushed through a wall), people start over the first 0 to 4 s unless the scenario says otherwise, queues fan out in front of doors.
- Doors in these scenes are 2 m or wider on purpose: in tests the model clogged far worse than real crowds at doors under about 1.5 m, so narrow doors were left out.
- The card's range comes from the shown crowd plus 5 other random crowds; the scene is only rendered if its message holds in all 6 (`check` in `_tools/crowd/scenes.py`).

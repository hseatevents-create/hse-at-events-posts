# Sources and fact check: wind animation, a gazebo with no weights

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Wind force rises with the square of wind speed, so double the wind is four times the push | NASA Glenn Research Center, Drag Equation: drag depends on "the square of the velocity" | Mount Washington Observatory, "The Wind Force Factor": "each time the velocity doubles, the kinetic energy quadruples" | ASCE 7 velocity pressure formula (row below), which has V squared |
| Wind pressure = 0.613 x V squared (N/m2, V in m/s) | ASCE 7-22 worked examples (PDHLibrary, "Applied Wind Load Design"): qz = 0.613 Kz Kzt Kd V2 | NASA: "density times the square of the velocity divided by two" is the dynamic pressure; half of 1.225 kg/m3 (standard air) = 0.613 | |
| A 3 x 3 m pop-up gazebo weighing 30 kg is realistic | Displuno guide (Nov 2026): frames weigh "between 18 and 45 kg" | COBIZI 3 x 3 m gazebo manual: 27.2 kg | |
| Secure structures and measure the wind on site | Purple Guide, Temporary Demountable Structures (26 Jan 2026): structures "must be appropriately secured to the ground"; wind "should be monitored using an anemometer" | CROSS safety alert, Temporary Stage Structures: "Monitoring of wind speed must be carried out" | Bute Park event guide: wind plan with the maximum wind speed for each structure |
| Weight every leg, take the walls off first, never hold it by hand | Displuno guide, "How to secure a pop up gazebo in wind" | COBIZI manual: always secure with sandbags, ropes and stakes; take it down in strong winds | Wild For Wellness guide: "closed walls act like sails" (walls only) |

## Numbers (computed in `_tools/anim/topics.py`)
- Wall 3 x 2 m = 6 m2. Push at 10 m/s: 0.613 x 100 x 6 = 368 N, the weight of 37 kg. At 20 m/s: 1,471 N, 150 kg.
- Tipping: push acts at 1 m (mid-height of the wall); 30 kg acts 1.5 m from the downwind legs. It tips when the push reaches 45 kg, at 10.96 m/s.

## Limits (stated on the card or in the caption)
- No lift under the roof, no gust factor and no shape factor. Lift would make a real gazebo go sooner.
- Feet are assumed not to slide; an unweighted gazebo on a smooth surface can slide before it tips.
- The tumble after tipping is an illustration.
- No ballast figure is given on purpose: it depends on the gazebo, walls, surface and site.

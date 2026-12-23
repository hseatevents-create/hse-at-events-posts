# Sources and fact check: the 1 in 4 ladder rule

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| 1 unit out for every 4 up, about 75 degrees | HSE, types of ladder | Ladder Association LA455 | OSHA portable ladder QuickCard (a quarter of the working length) |
| Firm level ground, secured, three points of contact, check before use | HSE, safe use of ladders and stepladders | OSHA portable ladder QuickCard | Ladder Association LA455 |
| Sideways push at the foot = weight x position / tan(angle) | Moment balance about the foot (computed and asserted in topics.py) | Own calculation: the standard smooth-wall ladder problem, no published figure for this example |  |

## Numbers (computed in `_tools/anim/topics.py`)
- 80 x 0.75 / tan 75° = 16 kg. 80 x 0.75 / tan 56° = 40 kg.
- Grip needed: 0.20 at 75°, 0.51 at 56°.

## Limits
- Smooth wall, light ladder, still person (stated on the card).
- The slip point is an example, not a test result.

## Links
- https://www.hse.gov.uk/work-at-height/ladders/types-of-ladder.htm
- https://www.osha.gov/sites/default/files/publications/portable_ladder_qc.pdf
- https://ladderassociation.org.uk/wp-content/uploads/2021/07/LA455-Safe-Use-of-Ladders-and-Stepladders-A-brief-guide.pdf

# Sources and fact check: how fast a fire grows

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| t² design fire: about 1,055 kW after 600, 300, 150 or 75 s (slow, medium, fast, ultra-fast) | NIST, FAST / CFAST user guides | USFA / FEMA manual (0.0469 kW/s² for fast) |  |
| Flame height L = 0.235 Q^0.4 - 1.02 D | DGA Consulting flame height calculator (NFPA 92) | No second source read; used only for the drawn flame height |  |
| Alarm and evacuation first; extinguisher only for a small fire with a clear exit | See 15-fire-extinguisher-pass/sources.md |  |  |

## Numbers (computed in `_tools/anim/topics.py`)
- 1,055 x (30/150)² = 42 kW. 1,055 x (60/150)² = 169 kW. 1,055 / 42.2 = 25.
- Flame at 150 s: 0.235 x 1,055^0.4 - 1.02 x 1.2 = 2.6 m.

## Limits
- A design curve, not a forecast for these boxes (stated on the card).
- Smoke and marquee are illustrations.

## Links
- https://www.nist.gov/el/fire-research-division-73300/product-services/consolidated-fire-and-smoke-transport-model-cfast
- https://dgaconsulting.net/tools/flame-height-calculator/
- https://apps.usfa.fema.gov/ax/sm/sm_r0204.pdf

# Sources and fact check: forklift stability in a turn

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| The truck tips when the combined centre of gravity moves outside its support area (stability triangle) | OSHA 29 CFR 1910.178 Appendix A | OSHA training library, stability of powered industrial trucks | forkliftsafety.com |
| Turning with a raised load makes tipping more likely | OSHA 1910.178 Appendix A | Acclaim Handling (turning sharply with a raised load) |  |
| Low load, mast tilted back, slow smooth turns | OSHA eTool, load handling | OSHA 1910.178(n) | WorkSafe Queensland, forklifts |
| Seat belt | HSE, mobile work equipment (PUWER) | WorkSafe Queensland, forklifts |  |

## Numbers (computed in `_tools/anim/topics.py`)
- Centre of gravity height: (3,500 x 0.6 + 1,200 x (fork height + 0.4)) / 4,700 = 0.60 m low, 1.32 m high.
- Tips at v = √(g x 3 m x 0.5 m / height) = 17.8 km/h low, 12.0 km/h high.

## Limits
- Example truck and a rigid sideways model (stated on the card and in the caption).
- Not a speed limit.

## Links
- https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.178AppA
- https://www.osha.gov/etools/powered-industrial-trucks/operating-forklift/load-handling
- https://www.worksafe.qld.gov.au/safety-and-prevention/hazards/workplace-hazards/dangers-in-your-workplace/forklifts
- https://www.hse.gov.uk/work-equipment-machinery/mobile.htm

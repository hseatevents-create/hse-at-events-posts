# Sources and fact check: fuse or RCD in an electric shock

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| About 1,000 ohms of body gives 230 mA at 230 V | Siemens, Residual Current Protective Devices primer | Ohm's law |  |
| Currents above 30 mA through the body may be fatal | Eaton, RCD application guide | Victron, Wiring Unlimited (ventricular fibrillation from 30 to 100 mA) | 18theditionprep.co.uk |
| A 30 mA RCD trips within 40 ms at 150 mA | BEAMA RCD Handbook | Dictionary of Electrical Installation Work (30 mA, 40 ms) | Wikipedia, Residual-current device (25 to 40 ms) |
| A shock current is far too small to blow a fuse | Victron, Wiring Unlimited | Wikipedia, Residual-current device |  |
| No protection between live and neutral | Wikipedia, Residual-current device | BEAMA RCD Handbook |  |

## Numbers (computed in `_tools/anim/topics.py`)
- 230 V / 1,000 Ω = 0.23 A, which is more than 5 x 30 mA and less than 1/50 of 13 A.

## Limits
- Body resistance is an example (stated on the card).
- The first 0.04 s is stretched to about 4 seconds on screen.

## Links
- https://www.beama.org.uk/
- https://en.wikipedia.org/wiki/Residual-current_device
- https://www.eaton.com/content/dam/eaton/products/electrical-circuit-protection/circuit-breakers/xeffect-rccb/eaton-rcd-application-guide-br019003en-en-us.pdf
- https://www.victronenergy.com/media/pg/The_Wiring_Unlimited_book/en/ground,-earth-and-electrical-safety.html

# Sources and fact check: noise level and time

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| NIOSH: 85 dB(A) for 8 hours, halved for every 3 dB | CDC NIOSH, Understand Noise Exposure | CDC NIOSH bulletin table (85, 88, 91, 94, 97, 100 dB) | VeEX table with the same values |
| 100 dB(A): 15 minutes | CDC NIOSH bulletin table | OSHA noise page, quoting NIOSH: under 15 minutes at 100 dBA |  |
| UK: hearing protection provided and worn from 85 dB(A) daily average | HSE, employers' legal duties | Control of Noise at Work Regulations 2005 | See r05-noise-85-quiz/sources.md |
| US OSHA: 90 dB(A) for 8 hours, 5 dB step | OSHA noise page | New Jersey PEOSH noise standard page |  |

## Numbers (computed in `_tools/anim/topics.py`)
- Time = 8 h ÷ 2^((level - 85) / 3): 8, 4, 2, 1, 0.5 and 0.25 h (asserted in topics.py).

## Limits
- Continuous noise at a steady level, no ear protection. Bangs and other sudden noise need a separate check.
- The NIOSH limit lowers the risk; it does not promise zero hearing loss.

## Links
- https://www.cdc.gov/niosh/noise/prevent/understand.html
- https://www.cdc.gov/niosh/bulletin/2016/noise.html
- https://www.osha.gov/noise
- https://www.hse.gov.uk/noise/employers.htm
- https://www.nj.gov/health/workplacehealthandsafety/peosh/peosh-health-standards/noise.shtml

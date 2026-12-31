# Sources and fact check: 3D crowd simulation: when to open the second gate

Checked 31 December 2026, mostly from search extracts of the pages named.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Open gates before the crowd builds up | Entertaining Safety, *Entry management*: gates opened late concentrate the rush; if a crowd builds up early, think about opening early | Joinsey, *Event check-in guide*: "A late opening lets the queue build" | Colorado State Athletics, 2018 statement: gates opened earlier after long waits |
| Plan gates for the peak and decide beforehand who opens more | OnePlan, *Ingress and egress planning*: open lanes as arrivals build up, gate supervisors have the authority | Definitive Security 2026: staff should know when to hold a queue or open another route | HSE, *Put crowd controls in place* (hse.gov.uk/event-safety/crowd-management-controls.htm): arrangements for monitoring the numbers arriving; overflow space |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (arXiv 2310.20506) |
| Walking speed about 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: 1.25 m/s |

Full quotes for the model rows: `sim01-exit-choice/sources.md`.

## Results
The number is the most people inside the fence at one moment. Seed 7: 169, 141, 103. Six crowds: 169 to 175, 138 to 144, 91 to 104. All through after 3:45 to 4:03, 2:26 to 2:37 and 2:10 to 2:22, so opening late costs little total time but leaves about 40 more people standing in front of the gates.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Model: `_tools/crowd/sim2.js`; scene: `_tools/crowd/scenes5.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours come from the simulated positions: people within 1 m, per m².

# Sources and fact check: 3D queue simulation: everyone arrives at once

Checked 31 December 2026, mostly from search extracts of the pages named.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Spreading arrivals makes queues shorter | HSE, *Put crowd controls in place* (hse.gov.uk/event-safety/crowd-management-controls.htm): "encourage phased arrivals", for example cheaper entry off-peak and entertainment before the main event | Entertaining Safety, *Entry management*: opening well before the show spreads entry and lowers the peak | Joinsey, *Event check-in guide*: plan for the busiest half hour; open earlier if the queue gets too long |
| Many people come at the last moment | OnePlan (quoting 2M Technology): 40 to 60% in the last 20 minutes | Clear-handbags.com: most fans arrive in waves right before the start | Eventia: many arrive close to the start time |

## Results
Longest wait, seed 7: 4:19 against 0:52. Six crowds: 3:20 to 4:19 and 0:30 to 0:52, at least 4 times in every pair. Last one in: 6:45 to 7:16 and 7:07 to 9:05. In other crowds the spread-out group finished up to about 2 minutes later, because its last person arrived later.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Model: `_tools/crowd/queue_lines.py`; scene: `_tools/crowd/scenes5.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours show how long each person has been waiting.

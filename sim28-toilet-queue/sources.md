# Sources and fact check: 3D queue simulation: why the women's toilet queue is longer

Checked 31 December 2026, mostly from search extracts of the pages named.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Women need about 1.5 to 2 times as long | Ghent University 2017 (phys.org): "one and a half up to two times as long" | The Guardian, 21 Mar 2018: about 90 s for women, 40 s for men | Business Insider / Science Insider 2019: up to twice as long |
| Equal numbers do not give equal waits; women need more toilets | Ghent University 2017: 1.5 to 2 female toilets for each male one | The Guardian 2018: equal areas give longer queues for women | Science Insider 2019 (Kathryn Anthony): New York City requires 2 to 1 in places of assembly |
| Shared toilets cut women's waits and lengthen men's | Ghent University 2017: women from over 6 minutes to under 1.5 | The Guardian datablog, 5 Sep 2019: only shared stalls give both the same wait (2:10), men waited 11 s before | NZ Herald 25 Jul 2017; Waterless.com on the Ghent and Toronto studies |

## Results
Longest wait, seed 7: 6:07 against 3:24. Six crowds: 2:18 to 6:07 and 0:44 to 3:24; at least 1.4 times longer in every pair. Average: women 0:59 to 3:04 and 0:18 to 1:42; men 0:14 to 0:36 and 0:18 to 1:44. Women 60 to 120 s and men 40 to 80 s in the cabin: our own numbers, ratio 1.5 from the studies. The shown crowd is the busiest one, said in the caption.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Model: `_tools/crowd/queue_lines.py`; scene: `_tools/crowd/scenes5.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours show how long each person has been waiting.

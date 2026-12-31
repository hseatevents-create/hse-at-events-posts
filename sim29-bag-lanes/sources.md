# Sources and fact check: 3D queue simulation: do no-bag lanes help

Checked 31 December 2026, mostly from search extracts of the pages named.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Venues give people without bags their own faster lane | NPSA (UK), search and screening process simulator: separate "Bag" and "No Bag" lanes | Barclays Center: "Guests without bags can use Express Lanes" | Colorado State Athletics 2018: express lanes for guests without a bag |
| Searching bags is what slows the lane | vpod.com: each bag adds 20 to 40 s | Sporting Kansas City: fans without bags walk through, bags are searched first | Bridgestone Arena: bags discouraged "for enhanced safety and speed of entry" |
| Fewer bags make entry faster | Bridgestone Arena | Sporting Kansas City: "we encourage fans to not bring bags" | Clear-handbags.com and vpod.com on entry times |

## Results
Average wait, seed 7: 0:53, 0:50, 0:20. Six crowds: 0:27 to 0:53, 0:33 to 0:50, 0:16 to 0:20. With a bag 0:28 to 0:49, 1:02 to 1:41, 0:17 to 0:24; without 0:27 to 0:55, 0:14 to 0:17, 0:15 to 0:21. That the lanes hardly change the average is our own result for 3 + 2 lanes, not a claim from the sources.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Model: `_tools/crowd/queue_lines.py`; scene: `_tools/crowd/scenes5.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours show how long each person has been waiting.

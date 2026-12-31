# Sources and fact check: 3D queue simulation: one long line or five short ones

Checked 31 December 2026.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| One shared line keeps the order of arrival; separate lines let later people be served first | Larson 1987, *Operations Research* 35(6):895 | "The expected discrimination frequency for two-server queues" (S2214716017302142): the shared queue is fairer in standard models | Raz, Avi-Itzhak & Levy, *Quantifying fairness in queuing systems* |
| A shared line evens out the waits; it does not add capacity | Hindy Ling et al. 2024, *Heliyon* (PMC10907676): pooling "reduces the variability of the workload between the servers" | Smith & Whitt 1981, quoted in *Management Science* mnsc.2020.3663 | |
| It is not always better | Rothkopf & Rech 1987, *Operations Research* 35(6):906: combining queues "may at times be counterproductive" | Song et al. 2015, *Management Science* 61(12): faster with separate queues in one hospital | |
| Keep queues clear of exits and walkways | HSE, *Put crowd controls in place*: "Queuing should not block emergency access" | HSG154: queues must "not block access or pedestrian flow" | |

Full quotes for the model and exit-choice rows: `sim01-exit-choice/sources.md`, `sim06-voice-alarm/sources.md`.

## Results
Longest wait, seed 7: 9:02 against 5:15. Six evenings: 1:55 to 9:02 against 1:03 to 5:15, shorter with one line in each. Average wait 0:28 to 2:38 against 0:24 to 2:54 (shown 2:38 and 2:54: the walk from the shared line to the bar takes time). Overtaken by more than 10 s: 7 to 33 of 60 against 0.

Service times, arrivals (7.5 a minute) and the rule "join the shortest line and stay" are our assumptions, stated in the caption. Classic theory gives a shorter average for one line when people pick a line at random; ours pick the shortest.

## Model limits
- Our own queue model (`_tools/crowd/queue_bar.py`, run it to repeat the six evenings), not a measurement of a real bar.

# Sources and fact check: crowd simulation, 500 people and 2 exits

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| People tend to head for exits they know, which can overload one exit while others stay underused | Sun et al. 2021, *Sensors* 21(4):1353: people "would like to choose their familiar exit"; exit preferences "may disrupt the exit options' balance, leading to congestion in some of the exits" | Lovreglio et al. 2021 (VR exit-choice experiment, arXiv 2110.11577): lack of familiarity lowered how desirable an exit was | Akbarzadeh et al. 2025, *Health Promotion Perspectives*: "in high-stress scenarios, people frequently prefer familiar or visually major routes, even if alternative pathways are more efficient" |
| Social force model and its parameters (A = 2000 N, B = 0.08 m, k = 1.2×10⁵ kg/s², κ = 2.4×10⁵ kg/(m·s), τ = 0.5 s, m = 80 kg) | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page for the same paper | Haghani 2024, "Revisiting the paper 'Simulating dynamical features of escape panic'", *Collective Dynamics* |
| Desired walking speed 1.3 m/s | Weidmann 1993: mean free walking speed 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s, SD 0.37 | Giannoulaki et al. 2024 systematic review (*Sustainability*): design speed 1.25 m/s |
| Staff guiding people to exits is the most effective way to get them moving; exits nobody directs people to can go unused | van der Wal et al. 2021, *Safety Science* 136:105121 (analysis of 126 real evacuation videos): "having staff guide people to exits is the most effective strategy for promoting faster and more effective responses" | Wang et al. 2014, *Scientific World Journal* (citing store evacuation studies): "some exits were not used since there was no staff to direct there" | |
| Green Guide maximum flow 82 people per metre per minute (level route) | Already sourced for carousel 04 (see `04-exit-flow-rates/sources.md`) | | |

## Results (outputs of the model, not facts from a source)
- Shown run (seed 7): everyone out in 3:14 (427 via main exit, 73 via side exit). The same crowd using its nearest exit: 1:38.
- Six random crowds (seeds 1, 2, 3, 4, 5, 7): 3:07 to 3:56 against 1:36 to 1:38. The familiar-exit case was slower in every run (1.9 to 2.5 times). The script refuses to render if that ever stops being true.
- Door flow with everyone using their nearest exit: 83 to 86 people per metre per minute. Walking speed was set to the measured normal value (Weidmann, 1.3 m/s) and not tuned to hit 82; the flow came out close to the Green Guide's 82 on its own. (A faster 1.6 m/s was tried during testing and dropped.) Helbing 2000 itself used about 1 m/s for "normal" situations; 1.3 m/s follows the walking-speed measurements instead.

## Honest limits, stated on screen or in the caption
- "80%" is a **scenario setting**, not a measured statistic. No source found gives a percentage, so the screen says "Scenario:".
- Real people may switch to a less busy exit once they see a queue (Kemloh Wagoum et al. 2017, *Royal Society Open Science*: load balancing over exits in congested states). The model keeps everyone's first choice, so it shows the effect at its strongest.
- Additions beyond the 2000 paper: people react less to what is behind them (anisotropy, λ = 0.5, from later social force work), people start moving at random times within the first 4 s, and walls are hard limits (nobody can be pushed through one).
- This is an illustration of a mechanism, not an assessment of any real venue.

## Links
- https://doi.org/10.1016/j.ssci.2020.105121
- https://doi.org/10.1155/2014/589016
- https://arxiv.org/abs/cond-mat/0009448
- https://coss.ethz.ch/publications/supporting/escape-panic.html
- https://collective-dynamics.eu/index.php/cod/article/view/A168
- https://doi.org/10.3390/s21041353
- https://arxiv.org/abs/2110.11577
- https://doi.org/10.34172/hpp.025.44366
- https://doi.org/10.1098/rsos.160896
- https://www.mdpi.com/2071-1050/16/11/4813
- https://www.researchgate.net/figure/The-walking-speed-of-pedestrians-is-distributed-normally-with-an-estimated-mean-of-134_fig4_286071735

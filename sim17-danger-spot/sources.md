# Sources and fact check: 3D crowd simulation: where a crowd gets dangerous first

Checked 31 December 2026.

## Claims on screen and in the caption

| Claim | Confirmation 1 | Confirmation 2 | Confirmation 3 |
|---|---|---|---|
| Density is highest in front of a narrowing, not inside it | Zhang & Seyfried 2014, *Transportation Research Procedia* 2:51 (arXiv 1508.06789): "The highest densities for short and long narrowing scenarios appear in front of the bottleneck" | Seyfried et al. 2008, arXiv 0810.1945: about 5.0 (±2) per m² in front, about 1.8 inside | Adrian, Seyfried & Sieben 2020, *J. R. Soc. Interface* (PubMed 32343932): highest density just in front of the entrance |
| Watch pinch points and control the flow into them | HSE, *Monitor the crowd*: "potential bottlenecks/pinch-points" | HSE, *Put crowd controls in place*: manage crowd flow and pressure; overflow space | HSE INDG142 (RMC study): limited openings can control flow into cramped areas, but can cause build-ups on the other side |
| Social force model and its parameters | Helbing, Farkas & Vicsek 2000, *Nature* 407:487 (arXiv cond-mat/0009448) | ETH Zürich COSS supporting page | Haghani 2024, *Collective Dynamics* (the paper revisited, arXiv 2310.20506) |
| Walking speed about 1.3 m/s | Weidmann 1993: 1.34 m/s | Buchmueller & Weidmann: mean 1.34 m/s | Giannoulaki et al. 2024 review: 1.25 m/s |

Full quotes for the model and exit-choice rows: `sim01-exit-choice/sources.md`, `sim06-voice-alarm/sources.md`.

## Results
Density held for 10 s, seed 7: 2.0 per m² before the narrowing and 1.4 inside; held back at 3 people a second 1.0 and 0.9. Six crowds: 2.0 to 2.1 and 1.40 to 1.47; 1.0 and 0.87 to 0.93. Time 1:26 to 1:28 against 2:03 to 2:05.

The model packs people less tightly than real crowds, stated on the card with the lab figures. 2 per m² is not itself a danger level; the video is about where the highest density forms.

## Model limits (on the end card or in the caption)
- Illustration of one layout, not an assessment of a real venue. Physics: `_tools/crowd/sim2.js`; scene: `_tools/crowd/scenes4.py`; picture: `_tools/crowd/make4.py`.
- The shown crowd plus five other random crowds are run; the video is only made if the message holds in all six.
- The figures' colours come from the simulated positions: people within 1 m, per m².

# C-5 — Browser UI checks (Nhan)

Nhan tested the Simulation tab in Chrome on Windows at a responsive viewport width of 375 CSS pixels. The product revision was `b05f50b`. The reset case used AT-01 with seed 7. [Expected results](../../probes/ui/C5-browser-expected.md)

| Case | Observed result | Verdict |
|---|---|---|
| Narrow viewport | The Operator could reach and use Start and Pause at 375 px. After Start, the clock advanced through 1.0, 1.5, 2.0 and 2.5 s. Pause held it at 7.5 s. | Pass |
| Rapid Start clicks | The Operator tried a single click and two consecutive clicks. The displayed clock continued advancing in both trials. | Pass |
| Stale state after reset | After Reset, the Simulation tab showed AT-01 and seed 7. The header showed paused at 0.0 s with seed 7, and the fleet view showed P1 at floor 31. The clock stayed at 0.0 s during the follow-up observation. | Pass |
| Role feedback | Start remained visible for Passenger. Clicking it displayed “This role is not allowed to do that. Pick another role in the top bar.” The clock stayed at 0 s. After switching to Operator, Start advanced the clock. | Pass |

The passenger saw the role restriction after clicking Start. The rapid-click check covered the clock and session visible in the browser. [Passenger refusal screenshot](../../evidence/C5-passenger-start-refused.png)

## Reproduction

From the repository root, run `python -m app` and open `http://127.0.0.1:8000` in Chrome. Set the responsive viewport width to 375 CSS pixels, open Simulation and follow the four cases in the expected-results table.

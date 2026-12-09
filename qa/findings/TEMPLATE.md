# F-xx — <one line, specific: "Hall call for the current floor is never served">

<!-- Copy to qa/findings/F-xx-<short-slug>.md. Use an ID from your block (phase3_plan.md).
     Write "Expected" from the SRS BEFORE you run the command.
     Covers the five items the instructor asks for: explanation (Summary), location, test case
     (Steps / Input, Expected, Actual), derivation, and Team 3's review. -->

| Field | Value |
|---|---|
| Requirement | SRS ID (e.g. DOOR-03), or the exact claim tested (README row, DECISIONS D-xx, docstring) |
| Location | `path/to/file.py:line` (function) at `b05f50b` — where the wrong behaviour comes from. For an SRS gap: "SRS (Team 2) §x.y" |
| Severity | Critical / High / Medium / Low — per the rubric in phase3_plan.md, with one line why |
| Environment | commit `b05f50b`, Python 3.x.y, OS |
| Workstream / owner | WS-? / name |
| Checked by | name of the second person who re-ran the command, date |
| Derivation | How the test case was made: "manual, from SRS <ID>" / "generated with <Gen AI tool and model>, expected result written by hand from SRS <ID>" / "Team 3's own scenario AT-xx" |
| Team 3 verdict | Agree / Disagree / Partly agree / No response by <date> — details in *Team 3 review* below |

## Summary
Two or three sentences: what goes wrong, when, and why it matters.

## Steps
```bash
# one command (or numbered steps) that reproduces it from the repo root
```

## Input
The concrete input: fleet, calls / passengers / faults / requests and their times (or the request body).

## Expected
> The SRS sentence, quoted or paraphrased, with its ID.

## Actual
What happened, with the relevant output.

## Evidence
- `qa/evidence/F-xx-*.txt` | `.png` | `trace.jsonl`

## Team 3 review
- Sent: <date>, by <name>, via <channel>
- Their verdict: Agree / Disagree / Partly agree
- Their argument / evidence (quoted as given; if they disagree this is required):
- Our response, if any:

# F-06 — README traceability names a SEC requirement family that the SRS does not have; 5.3 security is untraced

| Field | Value |
|---|---|
| Requirement | Claim: README (Requirement traceability) "each of the 89 requirement IDs of the SRS (SYS, REQ, DC, CB, MOVE, DOOR, SEN, MED, FRT, EMG, SAF, CC, **SEC**, OPT, SIM, UI, LOG, NFR)" |
| Location | `README.md:214` (Requirement traceability paragraph); SRS (Team 2) §5.3 (security requirements without IDs) |
| Severity | **Low** — documentation inconsistency; its effect is that the security requirements of 5.3 sit outside the "every ID tested" claim (see F-04). |
| Environment | commit `b05f50b`, Python 3.13.18, Linux x86_64 (also expected on 3.12) |
| Workstream / owner | WS-A / Felix |
| Checked by | _Hien, date_ |
| Derivation | Probe script and test case generated with **Claude Code (Claude Opus 5.5)**, directed by Felix; expected result quoted verbatim from the SRS sentence under *Expected* and written into the probe before its first run. Felix re-runs and reviews it before filing; ID extraction script by Claude, list of 17 families checked by Felix against the SRS table of contents (_Felix, date_). |
| Team 3 verdict | Not sent yet (Team 3 reviews via the shared log) |

## Summary
Team 3's README lists 18 requirement families including SEC. The SRS has 17 families and no SEC IDs; its security rules (§5.3) are un-numbered prose. As a result the "all 89 IDs tested" claim does not cover authentication or the audit-log rules at all.

## Steps
```bash
pdftotext docs/SRS-Group2-v1.1.pdf - | grep -oE '\b[A-Z]{2,4}-0[0-9]\b' | sort -u | grep -vE '^(AT|CAB|ETA|HALL|OWN|RPC)-' | cut -d- -f1 | uniq -c   # AT-xx, TC-xxx-yy are test labels
grep -n "SEC" README.md
```

## Input
`docs/SRS-Group2-v1.1.pdf` and `README.md` at `b05f50b`.

## Expected
The README's list of requirement families matches the SRS: 17 families (SYS, REQ, DC, CB, CC, MED, FRT, SAF, MOVE, DOOR, SEN, EMG, SIM, UI, LOG, OPT, NFR), 89 IDs.

## Actual
There is no SEC-xx ID in the SRS; 5.3 (Security and Privacy) is prose without IDs. The README lists 18 families including SEC. Because 5.3 has no ID, no test names it and the "all 89 IDs covered" statement says nothing about authentication or the audit-log rules of 5.3.

## Evidence
- `docs/SRS-Group2-v1.1.pdf` §5.3; `README.md` line 214; `qa/matrix/traceability.md` (89 rows, no SEC)

## Team 3 review
- Sent: _not yet — date, by Felix, via <channel>_
- Their verdict: _Agree / Disagree / Partly agree_
- Their argument / evidence (quoted as given; required if they disagree):
- Our response, if any:

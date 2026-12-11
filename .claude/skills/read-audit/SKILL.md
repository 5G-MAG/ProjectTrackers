---
name: read-audit
description: Read audit (code review) of a task card of the 5G-MAG project boards: read the code in the branches the column claims, judge every case against the clause, post the audit report, set the column. Use when asked to read-audit, review or audit the code of a card or a column. Reads and runs nothing; whether the code works is the test audit.
---

# read-audit

Rules: `AGENTS.md`, "Read audit" and "The audit report" (it wins over this file). Dispatch and ground rules: the `card-audit` skill. Run the tools from `$TOOLS` (`baseline/5gmag/` of Standards2Deployments).

1. `$PY $TOOLS/code_audit.py statuses --board 83 --out statuses.json`, then `resolve`, `sync` and `scan` (`--work .audit --project 5gms --issue N`; `scan` also takes `--statuses statuses.json`). A card that resolves to no repository is reported `Code: none, no repository for <function>` and stays Not started.
2. `$PY $TOOLS/code_audit.py template --work .audit --issue N`. Read the packet and the clause at the pinned version (`3gpp-clause`), not the card's summary. Fill `.audit/verdicts/N.json`: one sentence per case, with the file, the line and the branch it was read on (the test name only for a private repository). Bucket B cases (no hit) are Absent only after every branch was scanned (`scan` without `--statuses`). Say `unsettled` when the code cannot settle a case; nothing is guessed.
3. `$PY $TOOLS/code_audit.py report --work .audit --issue N --verdicts .audit/verdicts/N.json` until it keeps the report. A card whose Decision is On development or On main also needs its Strategy (it goes into the card description; entering In branches needs none), written from the code, as bullets.
4. The `second-reader` re-judges the Implemented and Differs rows from the packet alone. Resolve every difference before the batch is shown.
5. After the person's go: `$PY $TOOLS/code_audit.py post --work .audit --issue N --apply`, then `$PY $TOOLS/board_sync.py audit --issue N --apply` (it moves the card by where the code is and sets the Defect flag, the Audit field and the bar). Read the comment back from the card before saying it is posted. A card where every case is Absent or Not applicable is Not started.

The read audit reads. Do not run the code here; a run belongs in a test audit.

---
name: cross-check
description: Cross-check a task card of the 5G-MAG project boards that is ready: start from the evidence of its test audit, repeat what matters, re-read the clauses, post the verification report; a person moves the card to Supported when every case holds. Use when asked to cross-check, verify or confirm a card. Never for a card whose code or test audit you wrote.
---

# cross-check

Rules: `AGENTS.md`, "Cross-check" and "The verification report" (it wins over this file). Dispatch and ground rules: the `card-audit` skill. Run the tools from `$TOOLS`.

Do not start if you wrote the code of the card or its test audit, or if the card is not ready (`$PY $TOOLS/board_sync.py ready`): On main with a full bar, Live Tested (no No test row, every Not testable row with its manual steps and result, and Live above zero: the test audit has a `Live run:` line and a `Live:` row judged) and no Fails. A card that is only Unit Tested is not ready.

1. Read the test audit comment in full: the commit, the build, every row, the exercise, the live run and its evidence folder, what was not run. Check that the commit is still the head of its branch. If not, the card goes back to the test audit.
2. Repeat it: build at that commit and run the rows you choose. Always repeat the exercise and any row you cannot judge from the report, and every Not testable row that has manual steps. Run the named tests on the base and the head commit: each fails without the change and passes with it. A repeated row must give the result the test audit gave.
3. Re-read every case against the clause at the pinned version (`3gpp-clause`). A case the audits judged Implemented gets its evidence checked and its existing tests run.
4. Draft the verification report in the form of `AGENTS.md`. Show it to the person.
5. After the person's go, if every case holds: tick the cases in the issue and post the report. A person then sets the Status to Supported and closes the issue; an agent never does, and no tool does. If a case does not hold: post the report saying which case and why, and the card goes back to the audits (the Defect flag and the column follow the next audits).

A report that only repeats the test audit is not a verification.

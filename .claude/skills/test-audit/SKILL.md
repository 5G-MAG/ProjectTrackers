---
name: test-audit
description: Test audit (real testing) of a task card of the 5G-MAG project boards: layer 1 builds the code at a pinned commit and runs the tests that name each case id; layer 2 exercises the real flow on the rig, with video on the phone, only through the approved runner; then post the test audit report with reproducible evidence. Use when asked to test, exercise or test-audit a card or a column. No card moves: a case that fails on `main` or `development` sets the Defect flag Bug?; every case judged makes the card Unit Tested or Live Tested, and Live and Unit count the rows by layer (a live run on the rig, or a build and test run); a Live Tested card On main with a full bar is ready to cross-check.
---

# test-audit

Rules: `AGENTS.md`, "Test audit", "The test audit report" and "Mandatory rules" (they win over this file; the rules there are enforced by tools and hooks, do not look for a way round them). Dispatch and ground rules: the `card-audit` skill. Only for a card with code in a branch and a current read audit (its Code line names the head of the branch). Run the tools from `$TOOLS` with `$PY` (see `card-audit`, "Set up first").

## Layer 1: build and run, in a clean clone

1. `$PY $TOOLS/code_audit.py testplan --work .audit --statuses statuses.json --issue N` (the column of the card, from `statuses`, picks the branch): per case the tests that name its id, the test command of the repository, the branch and the commit to run on. Comment `testing` on the card while you work (needs access; otherwise say so to the person).
2. Work from a clean clone at that commit, outside the code repository's working tree. Build it with `code.yaml` and the recipe. Run the tests that name the case ids.
3. A case with no test: run it with a throwaway harness in your own clean clone (never in the real repository) and put the harness source in the report. A case that needs a device, a radio or a person is for layer 2.

## Layer 2: exercise on the rig, through the runner only

The rig of the system (its device, its radio, its stack) is touched only through `$TOOLS/rig/rig_exercise.sh` (rule 5; a hook denies every other command). To test the set the column requires (rule 12, `code.yaml` `audit.test_sets`), first put it on the rig: `bash $TOOLS/rig/rig_exercise.sh deploy-build <card> ...` (clean clones at the pinned commits of the members of the set, built by the generic recipe each component names in `code.yaml`), `deploy-install` (the adapter backs up the device, installs, checks the installed file against the build, records the commits) and `deploy-stack` (the adapter restarts the stack with the built host components and records it). `deploy-restore` and `deploy-stack-restore` put things back. The cards of a deployment must all be in the same column and in one set. Then take the steps of the run in this order; each refuses to run unless the previous one passed:

1. `bash $TOOLS/rig/rig_exercise.sh begin <run-id> <card> ...` (each card needs its test plan from layer 1, which pins the branch of its column): the manifest of what runs (the commit of every binary, the app version on the phone), log offsets, counters, and the pin check: `pin-check.txt` says for every pin MATCH, MISMATCH, NOT RUNNING or UNKNOWN. A card is tested on the branch of its column (rule 2); what runs must be that commit (rule 12). Read the pin check before you go on: if it does not match, the run cannot confirm the card's column.
2. `... gate`: quiet host, RF failures below 200 per second, phone attached, stack ready. If it fails, tell the person why and stop. Do not work around it. The layer 2 cases are then No test or Not testable with the gate's reason written in the row.
3. `... clean`: re-attach the phone, check that no Dynamic Policy is left over.
4. `... play <point> <seconds>`: screen recording of the phone, logcat, the demo runner's play and screenshot.
5. `... capture`: the log lines written since `begin`, the counters.
6. Write `cases.md` in the run folder: one row per case that needs layer 2: the case quoted, what the run should show, what it showed (file and line or timestamp in the capture), the verdict. Nothing is judged from memory.
7. `... finish`: refuses unless every pin matches. If the person decides to finish a run on other builds, `finish --other-builds "<reason>"` records it, and the evidence says "Confirms the column's branch: NO": its verdicts then hold for the builds named in the manifest only, and the report says so. Lists every file with its size and hash; a file over 5 MB stays out of git.

Details of the files and the case table: `references/rig-exercise.md`.

## Judge, render, hand over

4. Judge only what ran: Passes, Fails, No test or Not testable. A case that was not run is not Passes. Fill the results file (the format is at the head of `code_audit.py`) and run `$PY $TOOLS/code_audit.py testreport <results.json> --work .audit` until it keeps the report (`.audit/reports/N.test.md`). The Exercise block names the run id, the manifest commits and the key observations; the harness sources are embedded in it. After the Exercise line the report has `Live run: <run id of the rig run, or none>`; a row judged from the rig run starts its "Test or exercise" cell with `Live: <step>`. A layer 1 only report says `Live run: none` and says in Exercise why the rig was not used. "Tested" alone names a layer of nothing: Unit Tested means every case is judged and none on the rig, Live Tested means every case is judged and at least one on the rig, and the counts are in Live (the live run) and Unit (layer 1).
5. Show the batch. Nothing is posted without the person's go (rule 8). On go: `$PY $TOOLS/code_audit.py post --work .audit --issue N --test --apply`. A test audit moves no card: `$PY $TOOLS/board_sync.py audit --issue N --apply` sets the Defect flag Bug? when a case Fails on `main` or `development`, sets the Audit field to Unit Tested (every case judged, none on the rig) or Live Tested (every case judged, at least one on the rig) or leaves it Read (some rows are No test, or nothing ran), and sets Live (rows judged Passes or Fails from a `Live run:` line, with a `Live:` row) and Unit (rows judged by a build and test run or harness) with the line `Tested: live N of T, unit M of T` in the description. Read each comment back from its card before saying it is posted. The card is ready to cross-check once it is On main with a full bar and Live Tested (no Fails, no No test row, every Not testable row with its manual steps and result, Live above zero); a Unit Tested card is not ready, it needs a live run on the rig first.

Evidence is reproducible: another person must be able to rebuild at the commit and run the same command to get the same result, or repeat the run steps above.

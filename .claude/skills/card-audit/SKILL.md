---
name: card-audit
description: Run the audit workflow on the task cards of the 5G-MAG project boards (5G-MAG/ProjectTrackers): check that what the specifications say, as the cards quote it, is correctly implemented and, when it is, ready for a person to move to Supported. Use when asked to audit, review, test, verify or cross-check a card or a column, to list the cards ready to cross-check, or to move cards by what the code shows. Dispatches the read audit, the test audit and the cross-check, from the right of the board to the left.
---

# card-audit: the workflow, and who does what

Objective: check that what the specifications say (the cases on the cards) is correctly implemented and, when it is, make a card ready for a person to move to Supported. Rules: `AGENTS.md` of this repository, which wins over this file. Tools: `baseline/5gmag/` of the private repository 5G-MAG/Standards2Deployments, checked out next to this clone; run them from that folder (set `TOOLS=<path>/baseline/5gmag`). Their README, "Running an audit", has the setup.

## Set up first (once per checkout)

Run `<Standards2Deployments checkout>/baseline/5gmag/audit_setup.sh`. It makes the virtualenv, checks `gh` and SSH, and prints `TOOLS=...` and `PY=...`: use them in every command below (`$PY $TOOLS/code_audit.py ...`, run from the folder `TOOLS`). If it complains, tell the person what is missing; do not work around it. Clauses are read with `3gpp-clause` (installed by the toolkit's `setup.sh`); without it use the sentences on the card and its archive link, and say so in the report.

## The steps and their agents

| Step | Skill | Agent (separate context) | Report on the card | Moves the card |
| --- | --- | --- | --- | --- |
| 1 Read audit | `read-audit` | `read-auditor`, then `second-reader` on the Implemented and Differs rows | `Audit of #N` | the column, by where the code is (and the Defect flag, the Audit field and the bar) |
| 2 Test audit | `test-audit` | `test-auditor` | `Test audit of #N` | no card moves; the Defect flag Bug? when a case fails, and the Audit field becomes Unit Tested or Live Tested when every case is judged (Live and Unit show the layer) |
| 3 Ready list | this skill | none (a command) | none | nothing |
| 4 Cross-check | `cross-check` | `cross-checker` (never the agent or person who wrote the code or the test audit) | `Verification of #N` | nothing: a person moves the card to Supported |

A card goes through 1, 2 and 4 in that order. Steps 1 and 2 may be run for a column at a time; step 4 only on a ready card, and only a card On main (on `main`) with a full bar that is Live Tested is ever ready (Unit Tested is not: it needs a live run on the rig first): On development is on `development` and waits until it reaches `main`.

## Order: right to left

On main, then On development, In branches, Not started. Test audits (step 2) first on On main (`main`, what unlocks Supported), then On development (`development`: finds bugs early, and is tested again when it reaches `main`), then In branches. Not started gets a read audit only. A card whose read audit is missing or out of date (its commit is not the head of its branch) gets a read audit first.

## How to dispatch

1. Fix the scope from the request: the step, the column or the cards. List the cards with `$PY $TOOLS/code_audit.py statuses --board 83 --out statuses.json`. Take a first batch of at most 10 cards.
2. Run at most 3 agents at the same time (the owner's token budget), one card each. Brief each agent with: the card number, the step, the work folder, `TOOLS`, and the commit of `AGENTS.md` you read. An agent writes drafts into `.audit/` and returns the paths and a summary; it never posts and never moves a card.
3. For step 1, when a `read-auditor` is done, give a `second-reader` the packet only, never the verdicts, and compare: a row where they differ goes back to the reader with both sentences.
4. Collect the batch and show it: per card the verdicts counted, the decision, what was not done. Wait for the person's go. On go, post and move as the skill of the step says. Outward actions (`--apply`, `gh ... comment`, `gh api` writes, `git push`) ask for confirmation by a hook in `.claude/settings.json`; do not work around it.
5. Many cards in a row (a read audit of the cards whose Next is Audit): `python3 $TOOLS/audit_run.py --stop-after N` runs the batches. Its prompt is `texts/audit_prompt.txt`: it names this skill and AGENTS.md and states no rule, so run it instead of writing a prompt by hand (`--dry-run` shows what it would do). It posts with the tools of step 4 only when the person asked for the run.
6. Pilot first: the first batch of a new column is shown card by card, and the person's corrections go to the next batch.

## Mandatory rules

The twelve rules of `AGENTS.md`, "Mandatory rules", apply to every step, and tools and hooks enforce most of them. In short: the order of the steps (1); every report pinned to `repository@commit (branch)`, and a card tested on the branch of its column: On main `main`, On development `development` (2); never mix branches: what runs must be the pinned commit (12, enforced by the runner's pin check); judge only what ran (3); two layers of test, build and exercise (4); the radio, the phone and the 5GMS stack only through `rig/rig_exercise.sh`, in the order begin, gate, clean, play, capture, finish (5, 6, 7, enforced by the hook `rig-gate.py` and by the runner); nothing posted, moved or pushed without the person's go (8, enforced by the hook `confirm-posting.py`); independence of the readers and the checkers (9); at most 3 agents at a time (10); every deviation reported (11). A denial from a hook or a refusal from a tool is the rule working: report it to the person, do not work round it, do not substitute another method.

## Ground rules

- A tool finds, checks and renders. It judges nothing. The verdicts are the agent's, from the code, the clause at the pinned version, and what it ran.
- Every decision of the board owner goes into `AGENTS.md` the same day; read it before each session, it wins over memory. The Audit field of the board (No Audit, Read, Unit Tested, Live Tested), the Defect flag (Bug?, Spec?), the bar (the field Implemented) and the number fields Live and Unit follow the posted comments; the tools write them, nobody sets them by hand. The columns say only where the code is.
- Nothing is posted and no card moves without the person's go. Supported is moved by a person only, after the cross-check, and never by a tool.
- The author of the code, of the test audit and of the cross-check are three different agents or people.
- Everything posted is public: no secrets, no personal data, no specification text beyond the quoted sentences. Findings that must stay internal do not go on a card.
- Say plainly what was not done. A row that was not run is not Passes.
- A card whose rules or cases look wrong: comment with the clause and the reason, leave the Status, tell the person. A tool refusing a report is information: fix the report, do not work around the check.

## Step 3: ready list

`$PY $TOOLS/board_sync.py ready` lists the cards On main with a full bar that are Live Tested and whose newest test audit has no Fails and no No test row and names a commit (ready); the cards whose test audit failed or has gaps (not ready); the cards that are only Unit Tested (waiting for a live run on the rig); the cards Live Tested and clean, but with the bar not full or not On main (waiting); and the cards whose audit is out of date (the code moved). Report the lists as they come. Hand ready cards to the person for a cross-checker who did not write the code or the test audit.

After an audit is posted and applied, run `$PY $TOOLS/board_sync.py pending --issue N --apply`: it writes the Next field only, nothing into the description.

The person names the mode: a read audit (step 1 only), a unit audit (step 2, layer 1: `Live run: none`) or a live audit (step 2, layer 2 on the rig). Run only the mode asked for; see "The three audit modes" in AGENTS.md.

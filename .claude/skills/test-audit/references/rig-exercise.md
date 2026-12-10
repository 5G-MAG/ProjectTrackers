# The exercise run: what the runner does and what you write

The rules are in `AGENTS.md`, "Mandatory rules" (rules 3 to 7 and 12). This page explains the files of a run. The runner is `baseline/5gmag/rig/rig_exercise.sh` of the Standards2Deployments checkout. It is generic: it names no project. What belongs to one project is a **system** (`rig/systems/<name>.yaml` for the data, `rig/systems/<name>.sh` for the adapter that acts on that project's rig; select it with `CARDAUDIT_SYSTEM`), and the facts about the code (components, test sets, how each repository is deployed) are in `code.yaml`. The machine-specific settings (paths, serial numbers) are in the environment or in `rig/rig.env` next to the runner (see `rig.env.example`, not committed).

## Where each fact lives

| What | Where |
| --- | --- |
| which repositories are tested together, at which branch, for which columns | `code.yaml`, `audit.test_sets` |
| how a repository is deployed (kind, target `device` or `host`, order, subfolder, entry command, import check, remedies) | `code.yaml`, `repos.<name>.deploy` |
| the commands that touch the rig (denied to everything but the runner), the processes to look at, the quiet-host rule | `rig/systems/<name>.yaml` |
| the actions on the rig (gate checks, prepare, play, capture, install on the device, restart the stack) | `rig/systems/<name>.sh` (the contract is at its head) |
| the order of the steps, the refusals, the pin check, the evidence, the generic build recipes | the framework: `rig_exercise.sh`, `deploy_plan.py`, `pin_check.py`, `rig_system.py`, the hook `rig-gate.py` |

A test fails if a project name enters the framework files (`tests/test_rig_generic.py`), and a fictional second system runs the whole flow in the tests, so a new project adds a system and a `code.yaml`, and changes nothing else.

## Before a run: putting the test set of the column on the rig

A card is tested on the branch of its column, in the test set of that column, so what is tested is put on the rig first, from the pinned commits of the test plans, one column and one set at a time (`deploy_plan.py` refuses a mix). Everything goes through the runner:

| Step | What it does |
| --- | --- |
| `deploy-build [--only device\|host] <card> ...` | clean clones at the commits of the members of the set under `.audit/deploy/src/`, each built by the generic recipe of its kind: `gradle-lib` (published to an isolated local Maven repository, not the user's), `gradle-app` (an APK built against it), `python-venv` (installed into its own virtualenv; a module the install does not declare is installed from the remedies of `code.yaml` and recorded as a deviation), `meson-app` (a C application: the clone with its submodules when `submodules` is true, then `meson setup build <deploy.meson_args>` and `ninja -C build`; the build folder is the artifact and `deploy.entry` is the daemon inside it, whose sha256 `builds.tsv` records), `external` (not built by the runner: a deployment that needs it is refused). `builds.tsv` records repository, commit, branch, artifact and sha256 |
| `deploy-install` | the adapter backs up the device, installs the built artifacts, checks what is installed against the build, records the commits in `device-builds.txt` |
| `deploy-stack` | the adapter restarts the stack with the built host components and records what runs in `stack-builds.txt`, one line `repository branch commit folder` for each (`begin` counts a line only while a process runs from the recorded folder) |
| `deploy-restore`, `deploy-stack-restore` | put the backed up device and the usual stack back |

## The steps of a run and what each checks

| Step | What it does | It refuses unless |
| --- | --- | --- |
| `begin <run-id> <card> ...` | writes `manifest.txt` (what the adapter says runs, counters), the log offsets and `pin-check.txt`: a line for every member of the test set (MATCH, MISMATCH, NOT RUNNING or UNKNOWN) and CONTEXT for a pinned repository outside it. A device component is UNKNOWN until `device-builds.txt` records its commit | a run id and a card are given, and each card has `testplans/<card>.json` |
| `gate` | quiet host (the system's `quiet_host_forbid` finds no process) and every check of the adapter | state is `begun` |
| `clean` | the adapter brings the rig to a clean starting state | state is `gated` and the gate is younger than 30 minutes |
| `play <arg> <seconds>` | the adapter plays the real flow and records it (files under `device/`: the logcat, the screen recording, and for the 5GMS rig the network captures and their text, see "Evidence files of a play") | state is `clean`; a playback that fails keeps the state at `clean` |
| `capture` | the log lines written since `begin`, the counters at the end | state is `played` |
| `finish [--other-builds "<reason>"]` | `INDEX.md` with every file, its size and hash; a file over 5 MB is marked "do not git add"; `confirms-column.txt` and the line "Confirms the column's branch" | state is `captured`, `cases.md` holds a case row, and every pin line is MATCH or CONTEXT with one MATCH (or `--other-builds` gives the reason, and then the evidence says NO) |
| `status` | the state and the next step | never |

## Which set a deployment uses

The column of the cards decides it (`deploy_plan.py`): the set of `code.yaml` that serves the column gives the members and the branch each runs at, whatever the pins of the cards say. A pin only selects among several sets that serve one column; a pin on another branch than the set runs is reported (a `note:` line of `deploy-build`, a CONTEXT line of the pin check) and changes nothing, because the plans of a column that reads every branch pin the head of `development` as a default, not the branch that holds the code. The runner refuses, and says why, when no set serves the column, when the cards pin no member of the set, and when a card pins a member on a branch that is neither `development` nor `main` that the set does not run: which branch holds the code of the card is then for its read audit to name.

A run lives in `.audit/runs/<run-id>/` (`CARDAUDIT_RUNS` changes the folder). The state file says where it stands; a step out of order is refused with the state it needs.

## cases.md

One row per case that needs the exercise. The first column is the 12-character case id from the card.

```
| case id | the case, quoted | what the run should show | what it showed (file:line or timestamp) | verdict |
| --- | --- | --- | --- | --- |
| `2060189b1700` | "...the quoted sentence..." | the client endpoint address in the report has portNumbers | logs/af.log:1204: {"portNumber":8080} | Fails |
```

Verdicts are Passes, Fails, No test or Not testable. A case that the run did not show is not Passes.

## Evidence files of a play

The logs of the stack are at INFO level and often cannot judge a case (no request body, no policy enforcement). A play of the 5GMS adapter therefore also records, under `device/` of the run:

| File | What it is |
| --- | --- |
| `pfcp.pcap` | PFCP traffic at the UPF (demo runner `rig pfcp`), started before the playback |
| `qer.txt` | the QERs read from it (`rig qer`): gates, MBR, GBR, QFI. When there is none, the first line says why (no capture, a failure, no PFCP session message) |
| `sbi.pcap` | the traffic on TCP port 7777 in the core namespace: the service based interfaces (the Application Function toward the PCF) and M5/M1 (plain HTTP/1.1 and HTTP/2 without TLS) |
| `sbi.txt` | the HTTP messages of `sbi.pcap` (`python3 -I rig/pcap_http.py`): time, source > destination, request or status line, headers, JSON body (pretty-printed, cut at 4000 characters). HTTP/2 headers need the `hpack` package (without it the file says "headers not decoded: hpack not installed" and still prints the stream and the DATA payload). A capture that began inside an HTTP/2 connection has no header table state, so some header blocks may stay undecoded |
| `sbi-capture.txt` | what `tcpdump` said at start (an error when the capture did not start) |

Each capture lasts the wait of `play <arg> <seconds>` plus 90 s (`RIG_CAPTURE_MARGIN` changes the margin) and ends by itself; the files can be read while it still runs. A capture or a summary that fails is written into its file and never fails the play. Read the text files for the cases and cite `sbi.txt:<line>` or `qer.txt:<line>`; a case that these files do not show is not Passes. The pcap files are the source: a verifier opens them with `tcpdump -r` or Wireshark.

## What goes where

- The run folder is the evidence. A recording or a capture over 5 MB stays out of git (`INDEX.md` lists it with its hash; the `.pcap` and `.txt` files of a play are listed there like every other file, and the text files are usually small enough to keep). If the person wants it kept, it goes under `projects/5gms/uplift-rel19/evidence/` of Project-Records after the sizes are checked.
- The public record is the Test audit comment: the run id, the manifest commits, the flow, the commands, the key observations. A verifier repeats the run with the same steps.

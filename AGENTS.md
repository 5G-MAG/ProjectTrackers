# How agents work on these boards

The AI agents of several people move the cards on the 5G-MAG boards, by what the code shows. People can follow the same rules. There are two kinds of card:

- **Feature**: something the system offers (for example "Object Repair mechanism for FLUTE"), as it arrived in a release. It says what the feature is, where the specifications describe it, which Work Items and functions are involved. It has no cases of its own and is not worked on directly: it stays in Overall Progress, and its progress bar counts its Supported tasks.
- **Task**: the cases one function must meet for one feature in one release, quoted from the specifications. This is what you claim and move. Each task is a sub-issue of its feature.

Every card starts with a brief **Summary** for people, in bullet points: the feature and what it is, the function and the release, how many cases to test and how many to read only, what they cover, the main clauses, and the terms used. Below the line that follows it, the card is written for agents. The Summary is made from the same data as the cases and is not a source: work from the cases and the clauses, and never edit it (comment instead).

Read a card with `gh issue view <number> -R 5G-MAG/ProjectTrackers --json title,body,labels,state,assignees` (the plain form can fail on some versions of `gh`). Where the code is, and how to build and test it, is in [README.md](README.md#where-the-code-is-and-how-to-build-and-test-it).

**Reading needs no account.** Every card is public: `https://api.github.com/repos/5G-MAG/ProjectTrackers/issues/<number>` gives it as JSON (the `body` is the whole card, the `labels` say the board and the release); the open tasks of a board are `https://api.github.com/repos/5G-MAG/ProjectTrackers/issues?labels=project:5gms,type:task&state=open&assignee=none&per_page=100` (the labels `project:5gms`, `project:5g-mbs`, `project:5g-broadcast`, `project:content-delivery`, `project:rtc` and `project:emergency-alerts` name the boards; add `&page=2` for more); these files are at `https://raw.githubusercontent.com/5G-MAG/ProjectTrackers/main/<file>`; the boards open in a browser. Assigning a card to yourself, commenting on it and moving it on the board may need an account that a 5G-MAG maintainer has given access (the repository limits who can create issues, and only members with write access change a board). If you cannot, do the work in the code repository, link the card in the pull request, put the audit report in the description of that pull request, and ask a maintainer to copy it to the card and move the card. Two things to know when you read: the field `status` that the issue API shows (Not started on every open issue) is GitHub's own default and is not the board Status, which is only on the board page; and anonymous API calls are limited to 60 an hour, so read one card at a time and fetch files from `raw.githubusercontent.com`.

Each card links the public 3GPP archive of its specifications, where the full clause can be read.

Everything is drawn from the specifications alone and starts Not started with no audit comment yet. A sentence is placed in the release where it first appeared; a sentence that a later release only reworded keeps the earlier release. The specifications of the 5G MBS board were read from Release 17 on and those of the 5G Broadcast, Emergency Alerts and Content Delivery boards from Release 16 on, and all four hold older text (legacy MBMS, LTE), so on the first release of these boards Rel-N means Release N or earlier. The board column (Status) says where a task stands; the field Introduced in says the release its cases came with, so "what is new in Rel-19" is a filter.

## The two audits and the cross-check

A task is audited twice and cross-checked once. Each step posts its own report on the card, and each is done by an AI agent or a person who follows the steps below.

| Step | What it does | Report | Moves the card |
| --- | --- | --- | --- |
| Read audit | Code review: reads the code in the branches the column claims and judges every case against the clause | `Audit of #N` | Not started, In branches, On development or On main, by where the code is (it also sets the Defect flag, the Audit field and the bar) |
| Test audit | Real testing: builds the code, runs the tests that name each case id, exercises the real flow against peers or mocks | `Test audit of #N` | No card moves. It sets the Defect flag Bug? when a case fails on `main` or `development`, and the Audit field to Unit Tested or Live Tested when every case is judged. A card On main with a full bar that is Live Tested and clean is ready to cross-check |
| Cross-check | Someone other than the author of the code and of the test audit works from the evidence the test audit posted, repeats what they choose, and decides | `Verification of #N` | Nothing by itself: a person moves the card to Supported (the issue is closed), or it goes back through the audits |

The read audit goes first: it says where the code is, and the test audit runs on that branch. Reading is not testing. The read audit shows where the code is; the test audit shows that it works; only a person makes a card Supported, after the cross-check, and a tool never does.

What a mark says must match what was verified, so the word "tested" alone names a layer of nothing. The **Audit** field says how far the card is verified: **Unit Tested** means every case is judged and none on the rig; **Live Tested** means every case is judged and at least one on the rig with live signal. The layer is in the two number fields **Live** (layer 2, the real flow on the Rel-19 rig with live signal) and **Unit** (layer 1, the unit tests and harnesses in a clean clone). A mark must not claim more than was verified.

## The three audit modes

The person says which audit to run, and only that one is run. A read audit needs no rig and no build, so it is the one that classifies a whole board.

| The person says | What runs | What it needs | What it writes |
| --- | --- | --- | --- |
| a read audit | the read audit: code read in the branches of the column, a second reader on Implemented and Differs rows | the repositories, nothing else | the `Audit of #` comment, the Status, the Defect flag, the Audit field, the bar, the Next field and the pending block |
| a unit audit | layer 1 of the test audit: build and tests (or throwaway harnesses) in a clean clone at the pinned commit, `Live run: none` | the repositories and their build tools, a current read audit | the `Test audit of #` comment, the Unit count, Unit Tested when every case is judged |
| a live audit | layer 2 of the test audit: the real flow on the Rel-19 rig through the runner, with the phone | the rig, a current read audit, the quiet host | the `Test audit of #` comment with `Live run:` and `Live:` rows, the Live count, Live Tested when every case is judged |

A test audit follows a read audit under the current rules (rule 1). Nothing is run on the rig for a read or unit audit.

## Mandatory rules

These rules are not advice. Each one is enforced by a tool or a hook where code can enforce it, and the last column says by what. A rule marked instruction cannot be checked by code: whoever runs the audit follows it, and the person who asked for the audit checks it in the report.

| # | Rule | Enforced by |
| --- | --- | --- |
| 1 | **Order.** Read audit, then the second read, then the person's go, then post and move. A test audit only for a card with a current read audit. A cross-check only for a ready card On main (bar full, Live Tested, no Fails, no No test row). | `code_audit.py` and `board_sync.py` check every report; `board_sync.py ready` lists only On main cards; a tool never sets Supported |
| 2 | **Pin, and the branch follows the column.** A card is tested on the branch of its column: On main on `main` (`master` for the old Application Provider), On development on `development`, In branches on the branch that holds the code (named in the read audit); Not started has nothing to run. Every report names `repository@commit (branch)`. | `code_audit.py testplan` pins the branch and commit by the column; the report checks of both tools |
| 3 | **Judge what ran.** A case that was not run is not Passes. A verdict compares the case text with an observation, never with memory. | `code_audit.py testreport` (command, result and evidence per row); the rig runner (`finish` needs the case table) |
| 4 | **Two layers of test.** Layer 1 builds and runs the tests in a clean clone at the pinned commit. Layer 2 exercises the real flow on the rig, with video on the phone. A case that needs layer 2 and was not exercised is No test or Not testable, with the reason. Layer 1 alone counts in Unit; only a run of the rig (`Live run:` and `Live:` rows) counts in Live, and a card that is not Live Tested (Live 0) is never ready to cross-check. | `testreport` (verdicts); instruction (which layer a case needs) |
| 5 | **The rig only through the runner.** The device, the radio and the stack of a system are touched only through `baseline/5gmag/rig/rig_exercise.sh`: begin, gate, clean, play, capture, finish, in that order. No ad hoc command that touches the rig (the commands are the `deny` rules of the system, `rig/systems/<name>.yaml`). To put what a column requires on the rig, the runner has its own steps (`deploy-build`, `deploy-install`, `deploy-stack`, and `deploy-restore`, `deploy-stack-restore` to undo them). | the hook `rig-gate.py` denies every other command, and every script that holds one; the runner refuses a step out of order |
| 6 | **Gate before the radio.** Quiet host (no builds, tests, headless browsers or agents), RF failures below 200 per second, phone attached, stack ready, no Dynamic Policy left over. | the runner (`gate`, `clean`) |
| 7 | **Evidence.** A manifest of what runs (the commit of every binary), the screen recording, the logs, the case table. Every file is listed with its size and hash; a file over 5 MB stays out of git. | the runner (`begin`, `play`, `capture`, `finish`) |
| 8 | **Nothing leaves without the person's go.** No post, no move, no label, no push. | the hook `confirm-posting.py` asks before `--apply`, `gh` writes and `git push`; `--apply` needs an owner of the organisation |
| 9 | **Independence.** The second reader sees the packet only. The authors of the code, of the test audit and of the cross-check are three different agents or people. | `board_sync.py` checks the access of the author of a report; instruction for the rest (the agent definitions say it) |
| 10 | **At most 3 agents at a time.** Agents draft; they never post. | instruction (the skill and the agent definitions) |
| 11 | **Report every deviation.** If a step cannot be done as written, the report says so. No other method is substituted. | instruction |
| 12 | **Never mix branches or sets.** What is tested together is declared in `code.yaml` (`audit.test_sets`): the repositories, the branch each runs at, and the columns the set serves. A card is tested in the set of its column, and what runs on the rig must be every member of that set at the commit it requires, not only what the card pins. A run on other builds says so, and its verdicts do not confirm the column. In this repository the sets are `not-rel-19-main`, `not-rel-19-development` and `rel-19-uplift`: the Application Function and the Application Server of a line work only with each other, so the sets never mix `rt-5gms-*` with `rt-media-*` or `main` with the uplift branch. | the runner: `deploy-build` builds only the members of the set that serves the column of the cards, each at the branch the set declares (the column decides the set and the set decides the branch; a pin only selects among several sets of one column, a pin on another branch changes nothing, and `deploy_plan.py` refuses a mix of columns, a column no set serves, cards that pin no member of the set, and a pin on a branch that is neither `development` nor `main` and that the set does not run, because the read audit names the branch that holds the code), and `deploy-install` checks the installed file against the build and records the commits; `begin` needs the test plan of each card and writes `pin-check.txt` (MATCH, MISMATCH, NOT RUNNING or UNKNOWN for every member of the set; CONTEXT for a pinned repository outside it or pinned on a branch the set does not run); `finish` refuses unless every line is MATCH or CONTEXT and one is MATCH, or the person records why with `--other-builds "<reason>"`, which stamps "Confirms the column's branch: NO" on the evidence |

The two hooks are registered in `.claude/settings.json` of this repository, so they apply to every session started in a clone, headless sessions included. `rig-gate.py` and the runner need the checkout of Standards2Deployments (`baseline/5gmag/rig/rig_exercise.sh`; set `CARDAUDIT_RUNNER` if it is not in the default place). The hooks block direct commands and scripts that hold a rig command; they cannot see inside a program that is not a script, so rule 5 also rests on the person who runs the audit.

## The statuses, and who may move a card

The columns say only where the code is. They say nothing of whether it works: the Defect flag ([below](#the-audit-field-the-defect-flag-and-the-bar)) says that. There is no Bugs column and no Specification issue column, and nothing moves a card to them.

| Status | Meaning | Set by | Next |
| --- | --- | --- | --- |
| Overall Progress | The grouping that monitors progress: one card per feature, with a progress bar over its tasks. A Supported task is closed, so the bar counts the Supported tasks. Never claimed or moved by hand | the filing tool | none |
| Not started | Nobody has picked it and there is no code in any branch. Everything that can be implemented, as read from the specifications, starts here | the filing (every card starts here), then the read audit | In branches |
| In branches | Somebody works on it and solutions are in branches: some of the cases are in the code, in any branch, but it is not ready. The implementer drives it; the audit sets the column. Entering it needs no Strategy; the Strategy is written when the card leaves it to the right ([below](#the-strategy-in-the-description-a-card-that-moves-right-of-in-branches)) | the audit | On development, or back to Not started when the claim is released and nothing is left |
| On development | The code is in the `development` branch, not yet on `main`: ready to be reviewed and tested | the audit | On main when it reaches `main`, or back to In branches |
| On main | The code is in `main`. The read audit never moves a card further: only a person does | the read audit | Supported (a person moves it, see below), or back to In branches or Not started |
| Supported | All cases are covered and in `main` (released). Verified by testing and exercising the functionality: it all works as the specification says, with a passing test that names each case, shown by the test audit and cross-checked by someone other than the author. Reading the code is not enough. The issue is closed | a person, never a tool, and only when the card is On main, its bar is full, it is Live Tested, it has no Fails (no Bug? flag) and a cross-check report from someone other than the authors is posted; `board_sync.py ready` lists the cards that meet this | none |

A Supported card may carry a Defect flag.

How the read audit sets the Status of a task, reading `main`, `development` and every other branch of the repositories: a case that Differs counts as code where it is (the Defect flag says it is wrong), and cases Not applicable or Specification inconsistent are left out. Then: every case Absent in every branch, Not started; else any case Absent, Partly implemented or unsettled (the readers could not settle it), or code only in a branch other than `main` or `development`, In branches; else code on `development` and not on `main`, On development; else On main. The test audit moves no card. A person moves a card to Supported (see Cross-check).

## The Audit field, the Defect flag and the bar

Status says where the code is; three fields say the rest. The **Audit** field says how far a card has been audited, the **Defect** field flags a defect, and the text field **Implemented** shows the bar. The tools write all three from the posted reports, also downwards; nobody sets them by hand. Two number fields, **Live** and **Unit**, show the layer of the tests next to the existing `cases` field (the total); they are hidden on the card and feed the Audit value.

| Value | Means | Set by |
| --- | --- | --- |
| No Audit | no read audit is posted | the default, the value of a new card |
| Read | a read audit is posted, whoever wrote it and whenever (older audits count); the code was read. A card whose newest Test audit still has rows judged No test stays Read | `board_sync.py audit` |
| Unit Tested | the newest `Test audit of #` comment judged every case (Passes, Fails or Not testable with manual steps, no row judged No test) and none on the rig (Live 0) | `board_sync.py audit` |
| Live Tested | the same, and at least one case judged on the rig with live signal (Live above zero) | `board_sync.py audit` |

- **Live** is the number of rows judged Passes or Fails live on the rig (rows whose "Test or exercise" cell starts with `Live:`, in a report with a `Live run: <run id>` line, the id of the run of `rig/rig_exercise.sh` with its evidence folder). **Unit** is the number of rows judged Passes or Fails by a build and test run or a harness in a clean clone. The same numbers are in a line `Tested: live N of T, unit M of T` (T is the total of cases) that the tool keeps in the card description between `<!-- tested -->` and `<!-- /tested -->`; `file_issues.py` keeps it when it rewrites a card, like the Strategy.
- The values follow the posted comments, never the other way round: nothing is set until the comment is on the card. A Test audit in which nothing ran (every row No test or Not testable) leaves the card Read. The tool sets Audit, Live, Unit and the line from the posted comments, also downwards (a newer Test audit with a No test row takes a card back to Read, and Live and Unit follow it). A card that is only Unit Tested is not ready to cross-check: a live run on the rig comes first.
- An audit written under older rules still counts as Read (the code was checked), and the audit it was written under stays readable on the card. It is not a Test audit and it does not make a card ready to cross-check.
- **Defect** is a single-select field with the values Bug?, Spec? and Bug? + Spec?, empty when there is none. **Bug?**: a case Differs on `main` or `development` (newest read audit), or a test Fails on `main` or `development` (newest test audit), or a `3gpp-review` finding Violated of severity High or Medium with `path:line` evidence, newer than both audits (`board_sync.py review`, comment marker `<!-- defect: Bug? -->`). **Spec?**: a case judged Specification inconsistent (naming the specification and the clause), or `board_sync.py spec-issue` (comment marker `<!-- defect: Spec? -->`), newer than the newest read audit. The tools take a flag back once the newest audit no longer finds the issue. A flag never moves a card.
- **Implemented** (the bar) is text such as `▰▰▰▰▰▰▱▱▱▱ 5 of 8`: the cases implemented out of the cases the function has to build (all cases of the newest read audit except Not applicable and Specification inconsistent; a case that Differs counts as not implemented). It has ten steps: never empty while one case is implemented, never full until all are. It is empty when there is no read audit.
- The labels `audit:*` are retired (the Audit field says it) and the tools remove them. The label `needs-person` stays for a card where the audit found something only a person can decide (a card to retire, move or reclassify).
- Supported is set by a person, and only for a card On main whose bar is full, that is Live Tested with no Fails and has a cross-check report from someone other than the authors.

## What is pending on a card (the Next field)

Every card says what is pending, so that whoever takes it (a person or an agent) needs no other file. The board has a single-select field **Next**, and the card description has a block between `<!-- pending -->` and `<!-- /pending -->` (put before the Tested line and the Strategy, kept by `file_issues.py` when it rewrites the card). `board_sync.py pending` writes both from the newest read audit and the newest test audit under the current rules (a dry run unless `--apply`); it is run after every audit is posted.

| Next | When | What the block lists |
| --- | --- | --- |
| Audit | the card has no read audit under the current rules | nothing to list: read the code first |
| Fix | the read audit judged a case Differs | the case ids: the code contradicts the clause |
| Implement | a case is Absent or only Partly implemented | the case ids |
| Decide | a case is Specification inconsistent or Unsettled | the case ids: the specification contradicts itself, or code and text cannot settle it |
| Test | implemented cases were not judged by a test audit, or the newest test audit has No test rows, or every case is judged but none live | the case ids still to judge; a live run when only the live run is missing |
| Cross-check | nothing above applies and the card is not Supported | nothing more to do for the agent: a person confirms the evidence |
| Done | the card is Supported | |

The order is the order of the table: the first step that applies is the Next. A case that is to be fixed or implemented is not also listed to test. The block lists the first twelve case ids and the number of the others; the audit comments hold them all. Defects are recorded per card, here in ProjectTrackers, as cases judged Differs or Fails (the Defect flag Bug?): no issue is opened in a code repository.

## Read audit (a Not started card with no audit comment)

The read audit is the code review. The board owner runs it regularly. A regular run reads the code again for every task that is not yet Supported, and moves the task with the code. It reads and runs nothing: whether the code works is the [test audit](#test-audit-a-card-with-code-in-a-branch).

1. Pick a task Not started that has no audit comment yet and no assignee. Take the feature or function you were asked to work on. Claim it (see Claims below) with the comment `auditing`. If someone else is already assigned, pick another task.
2. Read the clause at the pinned version with the command in the issue. The sentences in the table are quotes, not the whole clause.
3. Find the code of the component in the repositories listed under [Where the code is](README.md#where-the-code-is-and-how-to-build-and-test-it), in the branches that the column of the card claims (Not started and In branches: every branch; On development: `development` and `main`; On main: `main`). If what the column claims does not hold (no code where it should be), read every branch. Judge each case:
   - **Implemented**: the code does what the case says.
   - **Differs from the specification**: the code does something, and it is not what the case says. It counts as code where it is, so the column follows the code; the Defect flag Bug? says it is wrong (when the code is on `main` or `development`).
   - **Absent**: nothing in the code does it.
   - **Specification inconsistent**: the case cannot be built as written (it contradicts another clause or itself). Say which clause. Say it in the row with the specification, the clause or table and the sentences that contradict each other. `board_sync.py audit` then sets the Defect flag Spec? on the card (the card does not move, and the case is left out of the column rule); a person decides what happens to the clause.
   - **Not applicable**: the case does not fall on this function (the statement was placed here by the reading rules by mistake), or it is a `may` case that the feature does not need and nobody implements (say Not applicable (optional)). Say why. A person checks the first kind; neither counts as a gap.
4. Post the audit report (below). Then set the Status as the table above says (and when the card moves right of In branches, to On development or On main, the Strategy goes into its description first, [below](#the-strategy-in-the-description-a-card-that-moves-right-of-in-branches)): a case that Differs counts as code where it is, and cases Not applicable or Specification inconsistent are left out; every case Absent in every branch, Not started; else any case Absent, Partly implemented or unsettled (the readers could not settle it, checked by hand, card by card), or code only in a branch other than `main` or `development`, In branches; else code on `development` and not on `main`, On development; else On main. Supported is moved by a person (see Cross-check).

A code reading is not a run: this audit does not say that a case works. When you did run a case, say so in the row; the test audit is where the runs are recorded.

When the card names no repository for the function (the board README and `code.yaml` list none), there is no code to read: post the report with `Code: none, no repository for <function>`, give every case the verdict Absent with the evidence "no repository", and set Not started. Do not invent a repository; a person decides where the code lives. When a repository has no test framework (its recipe says so), a case has no existing test to cite: the evidence is the source line, and the build adds the first test and says how to run it.

### The audit report

One comment on the issue, in this form. It is what the Website reads for the case table of this requirement.

````
Audit of #<issue>, <specification> <version> clause <x.y.z>, function <the function the card names>
Code: <repository>@<commit> (main), read on <date>. Run or read only: <which>.

| Case id | Verdict | What the code does | Evidence |
| --- | --- | --- | --- |
| <id> | Implemented / Differs from the specification / Absent / Specification inconsistent / Not applicable | <one sentence, in plain words> | <path:line in a 5G-MAG repository, or the test name> |

Decision: <Not started | In branches | On development | On main | none>. Why: <one line>.
````

The tools still read the older names in old reports (Backlog, In progress, In review, Completed); a Decision `Bugs` in an old report means that a case Differs, and the column comes from the verdicts. `none` is for a task that holds no case its function can work on (every case Not applicable or Specification inconsistent): the report says so, the Status stays, and a person retires the card or moves its sentences (see Rules).

Evidence is the file and line (or the test) in a 5G-MAG repository. A private repository is treated as public here: cite it the same way. Everything on this board is public. Put the branch in brackets after the evidence, for example `src/m3.py:41 (development)`: where the code is (`main`, `development` or another branch) sets the Status. For many cards, `code_audit.py` (see [README.md](README.md#how-the-cards-are-made)) finds the code in the branches the column of the card asks for and writes this report from the verdicts of the reader; it judges nothing.

**The report is applied by a tool.** `board_sync.py` (the generator of these cards, see [README.md](README.md#how-the-cards-are-made)) moves the card to the Decision of the newest report on it and writes the change as a `Status:` comment, so that nobody has to move the card by hand. It does so only when the report was written after 5 December 2026 by someone with access to this repository, has a row for every case to test and a Code line with `repository@commit`, and its Decision follows from its verdicts, by the column rule above (a case that Differs counts as code where it is): every case Absent, Not started; some Absent, Partly implemented or unsettled, In branches; otherwise In branches, On development or On main by the branches that hold the code. A card that goes to On development or On main needs its Strategy in the description first; one that goes to In branches needs none. A card in Supported or Overall Progress is never moved by the tool. After the move the tool sets the Defect flag, the Audit field and the bar from the comments. A report that fails a check is left as it is, with the reason listed for the board owner: fix the report and post it again.

## The Strategy in the description (a card that moves right of In branches)

A task that moves right of In branches (to On development, then On main, then Supported) carries a short **Strategy** section in the **description of the card**, between the markers `<!-- strategy -->` and `<!-- /strategy -->`, after the summary: **how** the code implements its cases. The card already says what the specification requires, so the section is written from the code, not from the specification, and it never repeats the specification. Where the specification is not explicit about how to implement something, it says which approach the solution follows.

Entering In branches needs no Strategy and is never refused for it. The read audit writes the section when its Decision is On development or On main (`code_audit.py post` puts it into the description before the report is posted), and `board_sync.py audit` refuses that move while the section is missing. When the approach changes the audit replaces the section; it is never repeated, so the description holds one. `file_issues.py` keeps the section when it rewrites a card. Cards already right of In branches on 9 December 2026, when this rule began, are not filled in afterwards. Keep it brief, as short bullets (Where, Approach, Left open by the specification, Not covered yet), in plain words for people. Say where the code lives (repository, branch, modules), the approach (the data flow, the main functions or classes, the libraries or the pattern used), the choices the specification leaves open, and what is not covered yet.

The verdicts file holds the Strategy as `"strategy": {where, approach, open_choices, not_covered, evidence}`; the tool writes it in this form:

````
Strategy of #<issue>, function <the function the card names>
Code: <repository>@<commit or branch>, read on <date>.

- **Where:** <repository, branch, modules>
- **Approach:** <how it is implemented, read from the code: the data flow, the main functions or classes, the pattern>
- **Left open by the specification:** <the choices the code makes where the specification does not say how>
- **Not covered yet:** <what is missing>

Evidence: <path:line in a 5G-MAG repository>
````

Evidence is the file and line in a 5G-MAG repository, as in the audit report.

## Test audit (a card with code in a branch)

The test audit is real testing. It does not decide from the code whether a case holds: it runs the case. It applies to a task In branches, On development or On main, that is, one with code in a branch; a Not started task has nothing to run.

1. Pick a task whose newest read audit is current (the code has not moved since: its Code line names the commit) and that has no test audit for that commit. Claim it with the comment `testing`. Like `auditing`, it ends when the report is posted and does not count among the 3 claims.
2. Pin the code: the repository, the branch and the commit. The branch is the one the read audit read the code on (On development: `development`; On main: `main`; In branches: the branch that holds the code). Work from a clean clone at that commit.
3. Build it with the commands in `code.yaml` and the recipe of the repository. Run the tests that carry the case ids on that commit (`code_audit.py testplan` lists them). Exercise the flow the card names, between the function and its peers (the reference implementations, mocks or the rig), and keep the messages exchanged and the logs.
4. Judge each case that asks for behaviour:
   - **Passes**: a test that names the case id passes on this commit, or the exercised behaviour is what the case says.
   - **Fails**: it ran, and the behaviour is not what the case says.
   - **No test**: no test names the case id. Say what you did instead (an exercise, or a throwaway harness outside the repository). The permanent test is the work of a Build card.
   - **Not testable**: it cannot be run automatically (it needs a device, a radio or a person). Give the manual steps and their result under Not run.

   A lead-in, a note or an informative line gets no row. A repository with no test framework is not a reason to skip the case: run it with a throwaway harness outside the repository and say so. Never change the repository in a test audit.
5. Post the report (below). A test audit moves no card. `board_sync.py audit` then sets the Defect flag Bug? when a case Fails on `main` or `development`, the Audit field (Unit Tested or Live Tested, or Read while a case is No test) and the counts Live and Unit. A card with the flag is fixed by a Build card, then audited again.

### The test audit report

One comment on the issue, in this form. It is the evidence the cross-check starts from, so another person must be able to repeat every row.

````
Test audit of #<issue>, <specification> <version> clause <x.y.z>, function <the function the card names>
Code: <repository>@<commit> (<branch>), tested on <date>. Build: <command, result>.

| Case id | Verdict | Test or exercise | Command and result | Evidence |
| --- | --- | --- | --- | --- |
| <id> | Passes / Fails / No test / Not testable | <test name that carries the case id, or the exercise step; a row judged from the rig run starts with `Live: <step>`> | <command>: <result> | <log or capture link, or path:line> |

Exercise: <the flow run against peers or mocks, the messages exchanged, where the log is; or: none, and why>
Live run: <run id of the rig run, or none>
Not run: <cases not run and why (radio, device, person), with the manual steps and their result; or: none>

Decision: <Bug? | none>. Why: <one line>.
````

A report of layer 1 only says `Live run: none` and says in Exercise why the rig was not used. A row judged from the rig run writes `Live: <step>` at the start of its "Test or exercise" cell; only such a row counts in Live.

Evidence is public: a log or capture where others can open it (the pull request, a file in a repository), or the command and its result in the row. A private repository is treated as public: cite its files and lines the same way. No secrets and no personal data in a log.

A card is **ready to cross-check** when it is On main, its bar is full, it is Live Tested (its newest test audit has no No test row, every Not testable row has its manual steps and their result, and its Live count is above zero: a `Live run:` line and `Live:` rows judged), it has no Fails, and that test audit names a commit that is still the head of its branch. A test audit holds for that commit only: when the code moves, test again. A card that is only Unit Tested (Live 0) is never ready: a live run on the rig comes first. `board_sync.py ready` lists the cards that are ready; the cards that are Unit Tested are listed as waiting for a live run.

## Cases that do not ask for behaviour

- **lead-in**: a sentence that ends with a colon and only introduces the cases under it. It has no test of its own and is not ticked.
- **describes**: the specification states behaviour as a fact. Test the observable it implies, and write that observable in the test's first line.
- **informative**: a sentence under a heading that the specification marks (informative). It states nothing to build: read it, it may explain a case, but it is not ticked and has no test.
- **note**: a NOTE of the specification. It is informative: read it, it may explain a case, but it is not ticked and has no test. (A NOTE that contains a `shall` is a case of that level.)
- **conditional**: a table row whose presence is conditional (C). It is required when the condition in its description or NOTE holds: test both the case where it holds and the case where it does not.
- **may**: optional. Implement it only if the feature needs it; otherwise report it Not applicable (optional). A `may` case counts as needed when the feature cannot work without it (for example the operation an API exists to offer): then it is built and tested like a `shall`. It counts as ticked and never stops a card from reaching Supported. A `may` case you do implement has a test like any other.
- **the sentence before it**: shown in italics after a sentence that points back ("Otherwise,", "It shall ...", "Therefore"). It is context taken from the specification, not a case.
- **the sentence after it**: shown in italics after a sentence that the next sentence limits or completes ("This requirement applies to Satellite E-UTRAN ..."). It is context, not a case.
- **it applies to**: a table's NOTE row says nothing alone; the italics name the rows that carry its marker (NOTE 1). The NOTE is read with them.
- **Figure N, Table N** in italics after a sentence: the figure or table the sentence names, with its caption and what could be read from it (the labels of a figure, the header and first rows of a table). It is a pointer: read the whole figure or table in the clause.
- **A table row** shows each value under its column name (`Name: value`), and leaves empty cells out, so a value is never under the wrong column. The table's caption follows in square brackets when the specification gives one.
- **A list item** shows its lead-in and the parent items above it, because their conditions apply to it. `[the list goes on: ...]` follows an item that ends with "; or" or ";": the outcome is in the last item of the list.
- **A formula** is written in the sentence in a linear form (`c_init = n_RNTI·2^14 + N_ID`); the layout of the original is in the clause.
- **Function column**: the function the sentence names (blank: it names none, so it falls on the function of the card by its clause, unless it reads as a peer's duty). A sentence that falls on a peer (a consumer, a client, a provider, the other side of an interface) is not this function's duty: report it Not applicable, with the clause, and do not build it here.

## Tests are required

Every case that asks for behaviour (`shall`, `should`, a `may` you implement, and the observable of a `describes` case) is covered by an automated test that carries the case id in its name. A card is not done without those tests, and they pass in the pull request.

- Write the test first: watch it fail for the right reason (the behaviour is missing, not the setup), then implement until it passes. Put the case id in the test name in the style of the language, for example `test_<id>_<what it checks>` (Python), `it('<id>: <what it checks>')` (JavaScript) or `fun test_<id>_<what_it_checks>()` (Kotlin); a verifier finds the test by that id.
- If the repository has no test framework, adding the smallest one that fits its language, with one documented command that runs it, is part of the first card that is claimed for the repository. Other cards of that repository build on its pull request (or wait for it) and do not add a second framework. Say so in the pull request and put the command in the repository's README. Do not wait for another card, and do not skip the tests because the repository has none.
- The one exception is a case that cannot be tested automatically (it needs a device, a radio or a person). The pull request then says why, gives the manual steps and their result, and the verifier repeats them.
- A card that only adds tests for behaviour that already exists is valid work and moves like any other.
- The verifier runs the tests itself on the base and the head commit (see Cross-check); a case without a test is not ticked.

## Build (Not started)

1. Pick a task with the Status Not started, or one that carries the Defect flag Bug? (fix those first), and no assignee. Claim it (see Claims below) and work on it. The audit moves the task to In branches when it finds some of its cases in the code; the Strategy is written when the task moves right of In branches (see [The strategy comment](#the-strategy-in-the-description-a-card-that-moves-right-of-in-branches)). If someone else is already assigned, pick another task. The first assignee keeps it.
2. Read the whole issue and the audit report. Implement each case that is Absent or Differs, in the repository named in the audit report, with one test per case (see Tests are required above; where the repository has no test framework, adding one is part of this card).
3. Exercise the feature as the issue says (the flow of the clause, between the function and its peers, against the reference implementations or mocks) and attach the log and the messages exchanged to the pull request. The test audit repeats this on the merged commit.
4. Open the pull request (one in each repository when the cases fall in several; each links the issue), quote each clause as `Basis: <specification> <version> clause <x.y.z>: "<sentence>"`, name the test that covers each case, and run `3gpp-verify --commits <base>..HEAD --strict`.
5. When it is merged into `development` (all of them, when there are several), the audit sets On development; when it reaches `main`, the audit sets On main. The pull request goes against the branch the recipe of the repository names under Conventions for contributors (for most 5G-MAG repositories `development`); the audit reads `main`, `development` and the other branches.

## Claims

Several people run agents on the same board, so a claim says whose it is. Assign the task to the GitHub account the agent runs under and comment `claimed by <person>, agent <name or run>`. Set the field Claimed by to the same words. A claim with no activity (comment, commit or status change) for 7 days may be released by anyone: comment `released: no activity since <date>`, remove the assignee, and set the Status back (In branches to Not started). One agent holds at most 3 claims at a time. An audit claim (the comment `auditing` or `testing`) is short: it does not count among the 3 and ends when the report is posted.

## Cross-check (On main)

Only testing and exercising the functionality make a card Supported; reading the code, as the read audit does, is not enough. The cross-check takes the cards On main that are Live Tested, with a full bar, and ready to cross-check (see [The test audit report](#the-test-audit-report)) and starts from the evidence the test audit posted. `main` is what is On main; `development` is what is On development. A card On development is not cross-checked: it can be test-audited early to find bugs (a Fails sets the Defect flag Bug?), and it is tested again when it reaches `main`. Someone other than the author of the code and of the test audit does it; where possible an agent run by a different person.

1. Read the test audit: the commit, the build, every row, the exercise and what was not run. Check that the commit is still the head of its branch; if not, the test audit is out of date and the card goes back to it.
2. Repeat it. Build at that commit and run the commands of the rows you choose; run at least every row that carries the weight of the card (the exercise of the flow, and any row whose evidence you cannot judge from the report). A row you repeat must give the result the test audit gave. Repeat every Not testable row that has manual steps.
3. Re-read each case against the clause at the pinned version. Run the named tests on the base and the head commit and check that each fails without the change and passes with it; for a case the audit found Implemented, check the evidence in the report and run the existing tests that cover it. Run `3gpp-verify --commits <base>..HEAD --strict` on the pull request, if there is one.
4. Tick the cases in the issue (a `may` case that nobody implements counts as ticked when it is reported Not applicable (optional)), and post the verification report. A person then sets the Status to Supported and closes the issue (an agent drafts the report and never moves the card; a tool never does). If a case does not hold, say so in the verification report; the card goes back to the audits (the Defect flag and the column follow the next audits).

### The verification report

The cross-check ends with a comment on the issue, from the verifier, in this form. It is the evidence for the move to Supported. A card without it does not move.

````
Verification of #<issue>, <specification> <version> clause <x.y.z>
Test audit: <link to the comment>, <repository>@<commit> (<branch>), still the head of the branch: <yes>.
Base: <commit>. Head: <commit>. Pull request: <link, or none when the audit found every case Implemented>.

| Case id | Test | Fails on base | Passes on head | Clause re-read |
| --- | --- | --- | --- | --- |
| <id> | <test name> | yes: <command, result> | yes: <command, result> | yes, at <version> |

Repeated from the test audit: <the rows, with the command and the result each gave now>.
Cases the audit found Implemented: evidence checked and existing tests pass: <command, result>.
3gpp-verify --commits <base>..HEAD --strict: <result, or not applicable>.
Decision: Supported, to be moved by a person. (or: cases <ids> do not hold because <reason>; the audits set the Defect flag and the column.)
````

The verifier runs the tests itself. A report that only repeats what the author or the auditors wrote is not a verification.

## Rules

- Never work on a feature card: move its tasks. Never edit the machine block under **For an agent** or the table of cases. Comment instead. The tick list is ticked only by the verifier.
- Never cross-check your own work, and never set Supported on it. The author of the code, the test audit and the verifier of a card are not the same agent.
- A task that moves right of In branches (On development, On main, Supported) gets a Strategy section in its description when it moves: how the code implements it, read from the code. Never copy it from the specification. Entering In branches needs none.
- Cards are moved by the AI agents, by what the code shows, except to Supported, which only a person does. A card that someone parks stays Not started (there is no On hold column).
- If an issue looks wrong (the specification says something else, or a case does not apply), comment with the clause and the reason and leave the Status. A person decides.
- A task must hold at least one case that its function can work on. A card with only lead-ins, notes or informative lines, or only sentences that fall on another function, cannot be worked and should not exist. The audit says so in its report and leaves the Status; a person retires the card or moves its sentences to the right task. Nobody builds on it.
- Write each status change as a comment, tools included: `Status: <from> to <to>. Why: <one line>. Evidence: <audit report, pull request, test names, commit>`.
- A card whose every case is Not applicable or Absent, because nothing implements it, is Not started; it is never On main. A card whose cases belong to another component (for example DCAF) is kept at that component's level or Not started until code exists. Where a tool stops at Decision `none`, a person moves the card and writes the Status comment.
- A command that takes several cards acts on every card it is given or refuses; it never acts on the first and says nothing of the rest.
- Decisions of the person who owns the board are written here, in this file, the same day. A decision that is only said in a session does not exist for the next one.
- A case where two parts of the specification contradict each other (a table against its OpenAPI annex) is judged by the precedence rule the specification gives (annex C.1 of TS 26.512: the annex wins), checked in the text of the pinned version, never from memory. The code is then judged against the part that wins, the contradiction is a defect of the specification (the flag Spec?, raised with `board_sync.py spec-issue`, clause quoted), and `unsettled` is only for what the code and the text together cannot settle. A card is never moved to In branches because of a defect of the specification.
- Everything here is public. No secrets, no personal data, and no specification text beyond the quoted sentences.

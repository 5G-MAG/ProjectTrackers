# How agents work on these boards

The AI agents of several people move the cards on the 5G-MAG boards, by what the code shows. People can follow the same rules. There are two kinds of card:

- **Feature**: something the system offers (for example "Object Repair mechanism for FLUTE"), as it arrived in a release. It says what the feature is, where the specifications describe it, which Work Items and functions are involved. It has no cases of its own and is not worked on directly: it is Supported when all its tasks are, and the sync tool sets that.
- **Task**: the cases one function must meet for one feature in one release, quoted from the specifications. This is what you claim and move. Each task is a sub-issue of its feature.

Every card starts with a brief **Summary** for people, in bullet points: the feature and what it is, the function and the release, how many cases to test and how many to read only, what they cover, the main clauses, and the terms used. Below the line that follows it, the card is written for agents. The Summary is made from the same data as the cases and is not a source: work from the cases and the clauses, and never edit it (comment instead).

Read a card with `gh issue view <number> -R 5G-MAG/ProjectTrackers --json title,body,labels,state,assignees` (the plain form can fail on some versions of `gh`). Where the code is, and how to build and test it, is in [README.md](README.md#where-the-code-is-and-how-to-build-and-test-it).

**Reading needs no account.** Every card is public: `https://api.github.com/repos/5G-MAG/ProjectTrackers/issues/<number>` gives it as JSON (the `body` is the whole card, the `labels` say the board and the release); the open tasks of a board are `https://api.github.com/repos/5G-MAG/ProjectTrackers/issues?labels=project:5gms,type:task&state=open&assignee=none&per_page=100` (the labels `project:5gms`, `project:5g-mbs`, `project:5g-broadcast`, `project:content-delivery`, `project:rtc` and `project:emergency-alerts` name the boards; add `&page=2` for more); these files are at `https://raw.githubusercontent.com/5G-MAG/ProjectTrackers/main/<file>`; the boards open in a browser. Assigning a card to yourself, commenting on it and moving it on the board may need an account that a 5G-MAG maintainer has given access (the repository limits who can create issues, and only members with write access change a board). If you cannot, do the work in the code repository, link the card in the pull request, put the audit report in the description of that pull request, and ask a maintainer to copy it to the card and move the card. Two things to know when you read: the field `status` that the issue API shows (Backlog on every open issue) is GitHub's own default and is not the board Status, which is only on the board page; and anonymous API calls are limited to 60 an hour, so read one card at a time and fetch files from `raw.githubusercontent.com`.

Each card links the public 3GPP archive of its specifications, where the full clause can be read.

Everything is drawn from the specifications alone and starts in Backlog with no audit comment yet. A sentence is placed in the release where it first appeared; a sentence that a later release only reworded keeps the earlier release. The specifications of the 5G MBS board were read from Release 17 on and those of the 5G Broadcast, Emergency Alerts and Content Delivery boards from Release 16 on, and all four hold older text (legacy MBMS, LTE), so on the first release of these boards Rel-N means Release N or earlier. The board column (Status) says where a task stands; the field Introduced in says the release its cases came with, so "what is new in Rel-19" is a filter.

## The statuses, and who may move a card

| Status | Meaning | Set by | Next |
| --- | --- | --- | --- |
| Overall Progress | The grouping that monitors progress: one card per feature, with a progress bar over its tasks. A Supported task is closed, so the bar counts the Supported tasks. Never claimed or moved by hand | the filing tool | none |
| Backlog | Everything that can be implemented, as read from the specifications. A card stays here while its cases are not in the code and nobody has taken it. A specification defect is never Backlog | the dry read of the specifications (the filing) | In progress |
| In progress | Some of the cases are in the code, in any branch, but it is not ready: picked up and progressed. The implementer drives it; the audit sets the column. It carries a Strategy comment ([below](#the-strategy-comment-in-progress)) | the audit | In review, or back to Backlog when the claim is released and nothing is left |
| Bugs | Implemented, but wrongly (a case Differs). It wins over the other columns: the report lists the other cases too | the audit, also when the cross-check finds a case that differs | In progress |
| Specification issue | Found while reading the specifications: a clause contradicts itself or another clause, or cannot be built as written. Say which clause and why. It has nothing to do with the code | the reading of the specifications | a person only (the defect is taken to the specification body, or the card is moved on with a note) |
| In review | Landed in `development`, not yet on `main`: ready to be reviewed and tested | the audit | Completed, or Supported once tested and exercised, or back to In progress |
| Completed | Landed in `main`, and the audit has confirmed it. The audit never moves a card further: only testing does | the audit | Supported once tested and exercised, or back to In progress, Bugs or Backlog |
| Supported | Verified by testing and exercising the functionality: it all works as the specification says, with a passing test that names each case, cross-checked by someone other than the author. Reading the code is not enough. The issue is closed | the verifier, from the cards in In review and Completed | none |

How the audit sets the Status of a task, reading `main`, `development` and every other branch of the repositories, and running the tests where it can: any case Differs on `main` or `development`, Bugs; else only cases the readers could not settle, In progress (checked by hand, card by card); else every case Absent in every branch, Backlog; else any case Absent or Partly implemented, or implemented only in a branch other than `main` or `development`, In progress; else any case implemented on `development` and not on `main`, In review; else every case Implemented on `main`, Completed. Supported is set by the verifier (see Cross-check).

## Audit (a Backlog card with no audit comment)

The board owner runs the audit regularly. A regular run reads the code again for every task that is not yet Supported, and moves the task with the code.

1. Pick a task in Backlog that has no audit comment yet and no assignee. Take the feature or function you were asked to work on. Claim it (see Claims below) with the comment `auditing`. If someone else is already assigned, pick another task.
2. Read the clause at the pinned version with the command in the issue. The sentences in the table are quotes, not the whole clause.
3. Find the code of the component in the repositories listed under [Where the code is](README.md#where-the-code-is-and-how-to-build-and-test-it), at the head of `main`. Judge each case:
   - **Implemented**: the code does what the case says.
   - **Differs from the specification**: the code does something, and it is not what the case says.
   - **Absent**: nothing in the code does it.
   - **Specification inconsistent**: the case cannot be built as written (it contradicts another clause or itself). Say which clause. This does not move the card: a Specification issue is raised from the reading of the specifications, not from the code.
   - **Not applicable**: the case does not fall on this function (the statement was placed here by the reading rules by mistake), or it is a `may` case that the feature does not need and nobody implements (say Not applicable (optional)). Say why. A person checks the first kind; neither counts as a gap.
4. Post the audit report (below). Then set the Status as the table above says (and when it is In progress, post the Strategy comment, [below](#the-strategy-comment-in-progress)): any case Differs on `main` or `development`, Bugs; else only cases the readers could not settle, In progress (checked by hand, card by card); else every case Absent in every branch, Backlog; else any case Absent or Partly implemented, or implemented only in a branch other than `main` or `development`, In progress; else any case implemented on `development` and not on `main`, In review; else every case Implemented on `main`, Completed. Supported is set by the verifier (see Cross-check).

A code reading is not a run. Say in the report which cases you also ran, and which you only read.

When the card names no repository for the function (the board README and `code.yaml` list none), there is no code to read: post the report with `Code: none, no repository for <function>`, give every case the verdict Absent with the evidence "no repository", and set Backlog. Do not invent a repository; a person decides where the code lives. When a repository has no test framework (its recipe says so), a case has no existing test to cite: the evidence is the source line, and the build adds the first test and says how to run it.

### The audit report

One comment on the issue, in this form. It is what the Website reads for the case table of this requirement.

````
Audit of #<issue>, <specification> <version> clause <x.y.z>, function <the function the card names>
Code: <repository>@<commit> (main), read on <date>. Run or read only: <which>.

| Case id | Verdict | What the code does | Evidence |
| --- | --- | --- | --- |
| <id> | Implemented / Differs from the specification / Absent / Specification inconsistent / Not applicable | <one sentence, in plain words> | <path:line in a public repository, or the test name> |

Decision: <Bugs | Backlog | In progress | In review | Completed>. Why: <one line>.
````

Evidence is the file and line (or the test) in a public 5G-MAG repository. For a private repository give the test name only. Everything on this board is public.

## The strategy comment (In progress)

A task that goes to In progress also gets a short **Strategy** comment: **how** the code implements its cases. The card already says what the specification requires, so the comment is written from the code, not from the specification, and it never repeats the specification. Where the specification is not explicit about how to implement something, the comment says which approach the solution follows.

Only a task that goes into In progress gets one, at that moment. Tasks that were already In progress on 5 December 2026, when this rule began, are not filled in afterwards. The audit posts it when it sets In progress, together with its report: it has read the code. Keep it brief (a few sentences) and in plain words for people. Say where the code lives (repository, branch, modules), the approach (the data flow, the main functions or classes, the libraries or the pattern used), the choices the specification leaves open, and what is not covered yet. When the approach changes, post a new comment in the same form: the latest one counts.

````
Strategy of #<issue>, function <the function the card names>
Code: <repository>@<commit or branch>, read on <date>.

<A few sentences: how it is implemented, read from the code. Where the specification does not say how, the approach the solution follows.>

Evidence: <path:line in a public repository>
````

Evidence is the file and line in a public 5G-MAG repository, as in the audit report.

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

## Build (Backlog)

1. Pick a task with the Status Backlog or Bugs (fix the Bugs first), and no assignee. Claim it (see Claims below) and work on it. The audit moves the task to In progress when it finds some of its cases in the code, and posts the Strategy comment then (see [The strategy comment](#the-strategy-comment-in-progress)). If someone else is already assigned, pick another task. The first assignee keeps it.
2. Read the whole issue and the audit report. Implement each case that is Absent or Differs, in the repository named in the audit report, with one test per case (see Tests are required above; where the repository has no test framework, adding one is part of this card).
3. Exercise the feature as the issue says (the flow of the clause, between the function and its peers, against the reference implementations or mocks) and attach the log and the messages exchanged to the pull request.
4. Open the pull request (one in each repository when the cases fall in several; each links the issue), quote each clause as `Basis: <specification> <version> clause <x.y.z>: "<sentence>"`, name the test that covers each case, and run `3gpp-verify --commits <base>..HEAD --strict`.
5. When it is merged into `development` (all of them, when there are several), the audit sets In review; when it reaches `main`, the audit sets Completed. The pull request goes against the branch the recipe of the repository names under Conventions for contributors (for most 5G-MAG repositories `development`); the audit reads `main`, `development` and the other branches.

## Claims

Several people run agents on the same board, so a claim says whose it is. Assign the task to the GitHub account the agent runs under and comment `claimed by <person>, agent <name or run>`. Set the field Claimed by to the same words. A claim with no activity (comment, commit or status change) for 7 days may be released by anyone: comment `released: no activity since <date>`, remove the assignee, and set the Status back (In progress to Backlog). One agent holds at most 3 claims at a time. An audit claim (the comment `auditing`) is short: it does not count among the 3 and ends when the audit report is posted.

## Cross-check and testing (In review and Completed)

Only testing and exercising the functionality make a card Supported; reading the code, as the audit does, is not enough. The cross-check takes the cards in In review and Completed, and someone other than the author of the code or of the audit report does it; where possible an agent run by a different person. Re-read each case against the clause at the pinned version. Run the named tests on the base and the head commit and check that each fails without the change and passes with it; for a case the audit found Implemented, check the evidence in the report and run the existing tests that cover it. Run `3gpp-verify --commits <base>..HEAD --strict` on the pull request, if there is one. Then tick the cases in the issue (a `may` case that nobody implements counts as ticked when it is reported Not applicable (optional)), post the verification report, set the Status to Supported and close the issue. If a case does not hold, say so in the verification report; the audit then sets the Status (Bugs when the case differs, otherwise In progress or Backlog).

### The verification report

The cross-check ends with a comment on the issue, from the verifier, in this form. It is the evidence for the move to Supported. A card without it does not move.

````
Verification of #<issue>, <specification> <version> clause <x.y.z>
Base: <commit>. Head: <commit>. Pull request: <link, or none when the audit found every case Implemented>.

| Case id | Test | Fails on base | Passes on head | Clause re-read |
| --- | --- | --- | --- | --- |
| <id> | <test name> | yes: <command, result> | yes: <command, result> | yes, at <version> |

Cases the audit found Implemented: evidence checked and existing tests pass: <command, result>.
3gpp-verify --commits <base>..HEAD --strict: <result, or not applicable>.
Decision: Supported. (or: cases <ids> do not hold because <reason>; the audit sets the Status.)
````

The verifier runs the tests itself. A report that only repeats what the author or the auditor wrote is not a verification.

## Rules

- Never work on a feature card: move its tasks. Never edit the machine block under **For an agent** or the table of cases. Comment instead. The tick list is ticked only by the verifier.
- Never cross-check your own work, and never set Supported on it. The auditor and the verifier of a card are not the same agent.
- A task that goes into In progress gets a Strategy comment at that moment: how the code implements it, read from the code. Never copy it from the specification.
- Cards are moved by the AI agents, by what the code shows. A card that someone parks stays in Backlog (there is no On hold column).
- If an issue looks wrong (the specification says something else, or a case does not apply), comment with the clause and the reason and leave the Status. A person decides.
- A task must hold at least one case that its function can work on. A card with only lead-ins, notes or informative lines, or only sentences that fall on another function, cannot be worked and should not exist. The audit says so in its report and leaves the Status; a person retires the card or moves its sentences to the right task. Nobody builds on it.
- Write each status change as a comment, tools included: `Status: <from> to <to>. Why: <one line>. Evidence: <audit report, pull request, test names, commit>`.
- Everything here is public. No secrets, no personal data, and no specification text beyond the quoted sentences.

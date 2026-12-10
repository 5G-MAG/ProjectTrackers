# ProjectTrackers

The boards where 5G-MAG tracks how far its software implements specifications, 3GPP or others. The high-level roadmaps stay in [5G-MAG/Roadmaps](https://github.com/5G-MAG/Roadmaps).

## What this is about

A specification says, requirement by requirement, what a function must do. These boards show which requirements the code already meets and which are still open, in a form that people and AI agents can both read and update.

![From a specification to a column on the board: an agent turns the latest release of the specification into cards, all in Backlog; implementers build the code in the component repositories with a test for each case; the read audit reviews the code and moves the cards; the test audit builds, runs and exercises it; a cross-check from the test audit's evidence makes a card Supported](docs/project-board-overview.svg)

- Each requirement is a **case**. The cases one function must meet for one feature in one release make a **task** card. The tasks of a feature hang under a **feature** card.
- Cards come from the specification alone. Each opens with a brief summary in bullet points for people. When a task moves right of In progress, its description also gets a **Strategy** section: how the code implements it, read from the code.
- The column of a card says where its code stands. Only testing and exercising the functionality make a card Supported, and Supported is what counts as conformant.
- One board per project of the 5G-MAG Website, listed in the organisation's [Projects](https://github.com/orgs/5G-MAG/projects); each card carries the label `project:<name>`. Everyone can read, only 5G-MAG creates issues, and the AI agents move the cards, by the rules in [AGENTS.md](AGENTS.md).

## How the cards are made

The cards are generated from the specifications alone, not written by hand. Nothing about the code is used. The generator is the baseline tool in the private repository 5G-MAG/Standards2Deployments (`baseline/5gmag/`: `publish.py` writes a card, `file_issues.py` files it). The files of this repository, README.md, AGENTS.md, `code.yaml`, the recipes and the two figures in `docs/`, are published from `baseline/5gmag/projects-repo/` there, so a change to them is made there first.

1. **Scope.** The board owner chooses the project, the specifications and the release to work against.
2. **Cases.** Every normative sentence of those specifications becomes a case: a stable id, a level (`shall`, `should`, `may`, or `describes` when the specification states a behaviour as a fact), the clause, the release in which the sentence first appeared, and the context it needs (the lead-in of a list, the columns of a table row, the figures and tables it points to). Lead-ins, notes and informative text are on the card too, as read-only lines that nobody ticks.
3. **Features and tasks.** A feature is something the system offers, as it arrived in one release. Each case goes to the function that the sentence names (the AF, the AS and so on); a sentence that names none takes the function its clause is about. A task is one feature, one release and one function. Functions with only a few cases in a feature share an "Other functions" task, and a very large task is cut at clause boundaries. A task holds at least one case that its function can work on, a sentence to test: a card that nobody can work does not exist. Lead-ins, notes and informative lines are read-only, so they go on the task of the cases they introduce or explain, and a sentence that falls on another function goes to the task of that function.
4. **Check and review.** Every sentence is on exactly one task or is listed as left out with its reason: a bare table or figure caption (it states nothing to build), a sentence fragment that the card of its sentence already shows whole, or something the owner dropped in the review. The owner reviews the drafts before anything is filed.
5. **Cards.** Each card has a brief summary in bullet points (the feature, the function, the release, what to test, what it covers, the main clauses, the terms), the cases, the clauses to read, where to build and test, and the steps to follow. Every card starts in Backlog. The card says what the specification requires. It does not say how to implement it, and it does not say in which repository a case belongs.

## Releases

A specification grows with each release. A case sits under the release in which its sentence first appeared; a later rewording keeps the earlier release. Every card is checked against the latest text, whose version is named on the card. The release is a label to filter by, not a separate set of requirements. A new release adds new task cards. A feature is conformant up to a release when every task up to that release is Supported.

## The columns

![How a card moves on the boards: Backlog, In progress (code in any branch), In review (development), Completed (main) are set by the read audit from where the code is; the test audit sends a failing card to Bugs; the cross-check makes a tested card Supported; Specification issue comes from reading the specifications](docs/project-board-workflow.svg)

| Column | Meaning |
| --- | --- |
| Backlog | Everything that can be implemented, as read from the specifications. A card stays here while its cases are not in the code and nobody has taken it |
| In progress | Some of the cases are in the code, in any branch, but it is not ready. The Strategy is written when the card leaves it to the right |
| In review | Landed in `development`, not yet on `main`: ready to be reviewed and tested |
| Completed | Landed in `main`, confirmed by the read audit. The only column that goes on to Supported, and only a card that is Tested with a live run (Live above zero) |
| Supported | Verified by testing and exercising the functionality: it works as the specification says. A passing test for each case, shown by the test audit and cross-checked by someone other than the author. Reading the code is not enough. The issue is closed |
| Bugs | Implemented, but wrongly (the read audit finds a case that differs, or the test audit a case that fails). Wins over the other columns |
| Specification issue | Found when reading the specifications. It has nothing to do with the code |
| Overall Progress | The feature cards, each with a progress bar over its tasks. A Supported task is closed, so the bar counts the Supported tasks |

Only Supported is verified. The other columns come from the read audit, an AI agent that the board owner runs regularly: it reads the code and runs nothing, so they show where the code is, not that it works. That is what the test audit and the cross-check are for. Who moves a card is in [AGENTS.md](AGENTS.md). A card never moves because of a claim.

The **Next** field of the board and the pending block of the card description say what is pending on a card (Audit, Fix, Implement, Decide, Test, Cross-check or Done), from the newest audits; `board_sync.py pending --apply` writes them. The **Audit** field of the board, shown on the cards, says how far a card has been audited, apart from its column: Not audited, Read (a read audit is on the card; older audits count; a card whose newest test audit still has No test rows stays Read), Tested (the newest test audit judged at least one case Passes or Fails and has no No test row: every case is judged or Not testable with manual steps) and Cross-checked (a person confirmed the test evidence). Tested says nothing about the layer, so the word "tested" alone names a layer of nothing: the number fields Live (cases judged on the rig with live signal, layer 2) and Unit (cases judged by a build and test run or harness in a clean clone, layer 1) show it, next to `cases` (the total), and the line `Tested: live N of T, unit M of T` in the card description says the same. The tools set Audit, Live, Unit, the label and the line from the posted comments, also downwards; only a person sets Cross-checked, and that mark is kept. A card where nothing implements its cases is Backlog, never Completed. The details are in [AGENTS.md](AGENTS.md), "The Audit field and the labels".

## From Backlog to Supported

- **Read audit** (code review). The board owner runs it regularly. An AI agent reads the code of the function's repositories (`main`, `development` and the other branches), judges every case (Implemented, Differs from the specification, Absent, Specification inconsistent, or Not applicable), posts the audit report on the card and sets the column from where the code is. Reading is not running, so this audit never sets Supported. The branches read depend on the column the card is in (Backlog and In progress: every branch; In review: `development` and `main`; Completed: `main`); if what the column claims does not hold, every branch is read.
- **Strategy.** When a task moves right of In progress (to In review or Completed), the read audit writes into its description a short section on how the code implements it, read from the code. Where the specification does not say how, the section says which approach the solution follows.
- **Build.** The how comes from the clause at the pinned version, from the code and the recipe of the repository, and from the rules in [AGENTS.md](AGENTS.md). The toolkit command `3gpp-implement <issue>` follows them. Each case that asks for behaviour gets an automated test whose name carries the case id, and the pull request quotes the clause.
- **Test audit** (real testing). For a task with code in a branch: an agent builds the code at a pinned commit, runs the tests that name each case id, exercises the real flow against peers or mocks, and posts the test audit report: commit, commands, results, logs, one verdict per case (Passes, Fails, No test, Not testable). A case that fails on `main` or `development` sends the card to Bugs; if everything passes the card stays where it is, and its Audit field becomes Tested when every case is judged (Live and Unit say on which layer). A card in Completed (on `main`) that is Tested with Live above zero is then ready to cross-check (Tested with Live 0 is not: it needs a live run on the rig first); a card in In review (on `development`) can be tested early to find bugs, and is tested again when it reaches `main`.
- **Cross-check** (only for a card in Completed that is Tested with Live above zero). Someone other than the author of the code and of the test audit starts from the evidence the test audit posted, repeats what they choose (at least the exercise and any row they cannot judge from the report), re-reads the clauses, then posts a verification report. Only then is the card Supported and closed.

Every change of column gets a comment that says why.

## Working on a card

View: the Kanban, by Status. To find work, filter it on Backlog or Bugs with nobody assigned. Fields: Status, Kind (Feature or Task), Part, Introduced in, Feature, Component, Document, Clause, Claimed by, Code repository and Cases.

1. Read the card: `gh issue view <number> -R 5G-MAG/ProjectTrackers --json title,body,labels,state,assignees`.
2. Read the clause it quotes at the pinned version (3GPP: `3gpp-clause show --spec <number> --version <version> --clause <x.y.z> --cite`).
3. Work in the component's own repository, with a test for each case that carries the case id ([AGENTS.md](AGENTS.md#tests-are-required)).
4. The read audit posts its report on the card and sets the Status, as [AGENTS.md](AGENTS.md) says; the test audit posts its report ([AGENTS.md](AGENTS.md#the-test-audit-report)); a verifier posts the verification report. When the read audit sets In progress it also posts a Strategy comment ([AGENTS.md](AGENTS.md#the-strategy-in-the-description-a-card-that-moves-right-of-in-progress)).

## Running the workflow

Everything the workflow needs is in this repository: the rules ([AGENTS.md](AGENTS.md)), the skills and the agents (`.claude/`), and a guard that asks before anything is posted. Anybody can run it from a clone, with Claude Code or another agent.

**What you need.** `gh` signed in and git; the repositories of the cards (public ones are cloned from https://github.com/5G-MAG, private ones need access). For the tools (`code_audit.py`, `board_sync.py`, which find the code and render and check the reports) check out the private repository 5G-MAG/Standards2Deployments next to this clone (`baseline/5gmag/`); its README, "Running an audit", has the rest (Python 3 with PyYAML, SSH access to github.com).

**Start.** Open Claude Code in a clone of this repository. `CLAUDE.md` loads [AGENTS.md](AGENTS.md); the skills `card-audit`, `read-audit`, `test-audit` and `cross-check` and the agents `read-auditor`, `second-reader`, `test-auditor` and `cross-checker` are found in `.claude/`. Another agent reads `AGENTS.md` and `.claude/skills/*/SKILL.md` as plain files. Then say what to do, for example: "read audit of the Completed column of the 5gms board", "test audit of #232", "which cards are ready to cross-check", "cross-check #232".

**The rules are mandatory.** [AGENTS.md](AGENTS.md#mandatory-rules) lists twelve rules, each with what enforces it. Two hooks in `.claude/settings.json` enforce the ones code can enforce, in every session started in a clone, headless sessions included: `confirm-posting.py` asks before anything is posted, moved, closed or pushed; `rig-gate.py` denies every command or script that touches the radio, the phone or the 5GMS stack other than the approved runner `rig/rig_exercise.sh` of the Standards2Deployments checkout (set `CARDAUDIT_RUNNER` if the runner is not in the checkout the hook sits in). The runner takes an exercise run in a fixed order and refuses a step out of order.

**What happens.** The `card-audit` skill picks the step, takes the cards from the right of the board to the left, and runs at most 3 agents at a time, one card each; the agents write drafts and never post. It shows the batch. Nothing is posted and no card moves until the person says go, and a hook asks for a confirmation before any command that posts, moves, closes or pushes. Posting with the tools (`--apply`) needs an owner of the organisation. Without that access you still do the audits and cross-checks: put the report in the description of the pull request, as [AGENTS.md](AGENTS.md) says, and ask a maintainer to post it.

**Without the tools.** The steps work by hand: read the card, the clause and the code, and write the report in the form of [AGENTS.md](AGENTS.md). The tools only spare the finding and the checking; the verdicts are always the agent's.

The audits run from the right of the board to the left: Completed, then In review, In progress, Bugs and Backlog, because the right-hand columns claim working software and testing is what proves it.

## Where the code is and how to build and test it

The code is in the components' own repositories, not here. [`code.yaml`](code.yaml) lists, for each repository, what it is, how it builds and how its tests run. Each task card shows the repositories of its functions in a block "Where to build, test and exercise". A function that is not listed has no repository known yet: the audit says so and the task starts from the specification. A function can list several repositories, for example the AF: `rt-5gms-application-function` and its Release 19 successor `rt-media-application-function`. The card lists them all and the audit reads them all; the mapping is by function; a task that names no function takes the functions at the ends of the interfaces it names, and then the repositories of its feature (`code.yaml` says how). Pull requests go against the branch that the repository's own contributing rules name.

## What is in this repository

| Item | What it is |
| --- | --- |
| `README.md` | This page |
| `AGENTS.md` | The rules: the statuses, the read audit, the test audit, claiming, building and the cross-check, with the report of each |
| `CLAUDE.md` | Makes Claude Code load `AGENTS.md` when it is opened in a clone of this repository |
| `.claude/` | The skills (`card-audit` dispatches `read-audit`, `test-audit`, `cross-check`), the four agents that do the steps, and the guard that asks before anything is posted |
| `code.yaml` | For each component repository: its role, how it builds, how its tests run |
| `recipes/` | One file per repository: how to build it, run its tests, run it and exercise a feature. A starting point only: the repository's own README is the source of truth |
| `docs/` | The figures above |

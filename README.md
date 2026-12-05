# ProjectTrackers

The boards where 5G-MAG tracks how far its software implements the 3GPP specifications. The high-level roadmaps stay in [5G-MAG/Roadmaps](https://github.com/5G-MAG/Roadmaps).

## What this is about

5G-MAG builds open-source software for 3GPP specifications, for example 5G Media Streaming. A specification is long. It says, sentence by sentence, what each function must do, and it grows with every release. Two questions come up all the time: which of those requirements does our code already meet, and what is still open? These boards answer them, requirement by requirement, in a form that people and AI agents can both read and update.

![From a 3GPP specification to a column on the board: the toolkit and an agent turn the latest release of the specification into cards, all in Backlog; implementers build the code in the component repositories with a test for each case; the audit reads the code and moves the cards; testing and exercising make a card Supported](docs/project-board-overview.svg)

In short: the specification is turned into cards, the code is built in the component repositories, and the column of a card says where its code stands. Only testing and exercising the functionality make a card Supported, and Supported is what counts as conformant.

## The idea

A specification says what a function must do. Each requirement in it is a **case**. The cases that one function must meet for one feature, in one release, make a **task** card. The tasks of a feature hang under a **feature** card.

A card says what the specification requires and where to read it. Its place on the board says where the implementation stands. So the board is a shared, honest picture of what is built, what is wrong and what is still open, and the place where people and agents hand work over to each other.

- **One board per project** of the 5G-MAG Website. The boards are listed in the organisation's [Projects](https://github.com/orgs/5G-MAG/projects), and every card carries the label `project:<name>` of its board.
- **Cards come from the specifications alone.** They do not depend on any particular implementation. Every card opens with a short summary for people; below it the card is written for agents.
- **How it is implemented is told once the work starts.** Only when a task is In progress does it get a **Strategy** comment that says briefly how the code implements it. It is read from the code, not from the specification; where the specification does not say how, it names the approach the solution follows.
- **Everyone can read** the cards, boards and files, with no account. Only 5G-MAG creates issues. The AI agents move the cards, by the rules in [AGENTS.md](AGENTS.md).

### How the cards of a feature are laid out

A feature, for example Content hosting, is one card. Under it sit its task cards: one for each release in which the feature has requirements, and for each function that must meet them. The figure shows a real feature. Functions that have only a few cases in a release share one task, called Other functions.

![How the task cards of Content hosting are laid out by release and function: 16 task cards, 5 for Release 16, 1 for Release 17, 5 for Release 18 and 5 for Release 19, each with its number of cases](docs/project-board-structure.svg)

## Releases and the specification version

A specification grows with each release. A feature usually starts in one release and gets additions, and sometimes changes, in later ones.

- A case sits under the release in which its sentence first appeared. If a later release only rewords a sentence, the case stays under the earlier release.
- Every card is checked against the latest text of the specification, whatever its release. The exact version is named on each card. The release is a label to filter by ("what came with Release 17"), not a separate set of requirements.
- So code that meets the latest text of a feature also meets what its earlier releases asked, apart from requirements that a later release changed: those count under the later release.
- A new release adds new task cards under the same features, and new features where it introduces them.
- A feature is conformant up to a release when every task of that feature up to that release is Supported.

## The columns

Every board has the same columns. The column says where the code is.

![How a card moves on the boards, by where its code is: Backlog, In progress (code in any branch), In review (development), Completed (main), Supported (verified); Bugs comes from the audit and Specification issue from reading the specifications](docs/project-board-workflow.svg)

| Column | Meaning |
| --- | --- |
| Backlog | Everything that can be implemented, as read from the specifications. A card stays here while its cases are not in the code and nobody has taken it |
| In progress | Some of the cases are in the code, in any branch, but it is not ready. A task gets a Strategy comment when it goes into this column |
| In review | Landed in `development`, not yet on `main`: ready to be reviewed and tested |
| Completed | Landed in `main`, confirmed by the audit |
| Supported | Verified by testing and exercising the functionality: it works as the specification says. A passing test for each case, cross-checked by someone other than the author. Reading the code is not enough. The issue is closed |
| Bugs | Implemented, but wrongly. Wins over the other columns |
| Specification issue | Found when reading the specifications. It has nothing to do with the code |
| Overall Progress | The feature cards, each with a progress bar over its tasks. A Supported task is closed, so the bar counts the Supported tasks |

Who moves a card, and how the audit decides, is in [AGENTS.md](AGENTS.md). A card never moves because of a claim; it moves because of what the code and its tests show.

## Who does what

| Who | What |
| --- | --- |
| The toolkit and an agent | Read the specification and file the cards, all in Backlog. Raise a Specification issue where a clause is defective |
| Implementers | Build the code in the component repositories, with a test for each case |
| The audit | An AI agent that the board owner runs regularly. It reads the code, runs nothing, posts a report on each card and moves the cards: In progress, In review, Completed, Bugs. When a task goes into In progress it also posts the Strategy comment |
| The verifier | Tests and exercises the functionality. Someone other than the author cross-checks. The card becomes Supported and the issue is closed |
| Everyone | Can read every card, board and file. Only 5G-MAG creates issues |

## What the board tells you, and what it does not

- **Supported is the only column that is verified.** It means tested and exercised, and cross-checked.
- **In progress, In review and Completed come from reading the code.** They show where the code is. They do not prove that it works.
- **The progress bar of a feature counts its Supported tasks.** A Supported task is closed.
- **The cards hold the latest text of the specification.** The board does not keep older wording of a requirement that a later release changed.

## Finding work

View: the Kanban, by Status. To find work, filter it on the Status Backlog or Bugs with nobody assigned; the fields below can be used to group or filter it by the release a card came with (Introduced in) or by its feature (Parent issue).

Fields: Status, Kind (Feature or Task), Part, Introduced in, Feature, Component (the function the specification names), Document, Clause, Claimed by, Code repository and Cases.

## Working on a card

1. Read the card: `gh issue view <number> -R 5G-MAG/ProjectTrackers --json title,body,labels,state,assignees`.
2. Read the clause it quotes at the pinned version: `3gpp-clause show --spec <number> --version <version> --clause <x.y.z> --cite`.
3. Work in the component's own repository, with a test for each case that carries the case id.
4. The audit posts its report on the card and sets the Status, as [AGENTS.md](AGENTS.md) says; a verifier posts the verification report. When the audit sets In progress it also posts a Strategy comment ([AGENTS.md](AGENTS.md#the-strategy-comment-in-progress)).

A card is not done without automated tests that carry the case ids ([AGENTS.md](AGENTS.md#tests-are-required)).

## Where the code is and how to build and test it

The code is in the components' own repositories, not here. [`code.yaml`](code.yaml) lists, for each repository, what it is, how it builds and how its tests run. Each task card shows the repositories of its functions from that file. A function that is not listed has no repository known yet: the audit says so and the task starts from the specification.

Pull requests go against the branch that the repository's own contributing rules name.

### Which repository a card names

Each task card has a block "Where to build, test and exercise", written from `code.yaml`.

## What is in this repository

| Item | What it is |
| --- | --- |
| `README.md` | This page: what the boards are about and the general idea |
| `AGENTS.md` | The rules: the statuses, how to audit a card, claim it, build it and cross-check it |
| `code.yaml` | For each component repository: its role, how it builds, how its tests run |
| `recipes/` | One file per repository: how to build it, run its tests, run it and exercise a feature, read from the repository's own files at one commit. A starting point only: the repository's own README is the source of truth |
| `docs/` | The three figures above |

# ProjectTrackers

The boards where 5G-MAG tracks how far its software implements the 3GPP specifications. The high-level roadmaps stay in [5G-MAG/Roadmaps](https://github.com/5G-MAG/Roadmaps).

## The idea

A specification says what a function must do. Each requirement in it is a **case**. The cases that one function must meet for one feature, in one release, make a **task** card. The tasks of a feature hang under a **feature** card.

A card says what the specification requires and where to read it. Its place on the board says where the implementation stands. So the board is a shared, honest picture of what is built, what is wrong and what is still open, and the place where people and agents hand work over to each other.

- **One board per project** of the 5G-MAG Website. The boards are listed in the organisation's [Projects](https://github.com/orgs/5G-MAG/projects), and every card carries the label `project:<name>` of its board.
- **Cards come from the specifications alone.** They do not depend on any particular implementation.
- **How it is implemented is told once the work starts.** A card opens with a short explanation for people. When a task goes to In progress, a **Strategy** comment says briefly how the code implements it. It is read from the code, not from the specification; where the specification does not say how, it names the approach the solution follows. The card itself stays specification-only.
- **Everyone can read** the cards, boards and files, with no account. Only 5G-MAG creates issues. The AI agents move the cards, by the rules in [AGENTS.md](AGENTS.md).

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
| `README.md` | This page: the general idea of the boards |
| `AGENTS.md` | The rules: the statuses, how to audit a card, claim it, build it and cross-check it |
| `code.yaml` | For each component repository: its role, how it builds, how its tests run |
| `recipes/` | One file per repository: how to build it, run its tests, run it and exercise a feature, read from the repository's own files at one commit. A starting point only: the repository's own README is the source of truth |
| `docs/` | The diagram above |

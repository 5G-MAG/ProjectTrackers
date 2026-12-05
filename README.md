# ProjectTrackers

The boards where 5G-MAG tracks how far its software implements specifications, 3GPP or others. The high-level roadmaps stay in [5G-MAG/Roadmaps](https://github.com/5G-MAG/Roadmaps).

## What this is about

A specification says, requirement by requirement, what a function must do. These boards show which requirements the code already meets and which are still open, in a form that people and AI agents can both read and update.

![From a specification to a column on the board: an agent turns the latest release of the specification into cards, all in Backlog; implementers build the code in the component repositories with a test for each case; the audit reads the code and moves the cards; testing and exercising make a card Supported](docs/project-board-overview.svg)

- Each requirement is a **case**. The cases one function must meet for one feature in one release make a **task** card. The tasks of a feature hang under a **feature** card.
- Cards come from the specification alone. Each opens with a short summary for people. Only when a task is In progress does it get a **Strategy** comment: how the code implements it, read from the code.
- The column of a card says where its code stands. Only testing and exercising the functionality make a card Supported, and Supported is what counts as conformant.
- One board per project of the 5G-MAG Website, listed in the organisation's [Projects](https://github.com/orgs/5G-MAG/projects); each card carries the label `project:<name>`. Everyone can read, only 5G-MAG creates issues, and the AI agents move the cards, by the rules in [AGENTS.md](AGENTS.md).

## Releases

A specification grows with each release. A case sits under the release in which its sentence first appeared; a later rewording keeps the earlier release. Every card is checked against the latest text, whose version is named on the card. The release is a label to filter by, not a separate set of requirements. A new release adds new task cards. A feature is conformant up to a release when every task up to that release is Supported.

## The columns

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

Only Supported is verified. The other columns come from the audit, an AI agent that the board owner runs regularly: it reads the code and runs nothing, so they show where the code is, not that it works. Who moves a card is in [AGENTS.md](AGENTS.md). A card never moves because of a claim.

## Working on a card

View: the Kanban, by Status. To find work, filter it on Backlog or Bugs with nobody assigned. Fields: Status, Kind (Feature or Task), Part, Introduced in, Feature, Component, Document, Clause, Claimed by, Code repository and Cases.

1. Read the card: `gh issue view <number> -R 5G-MAG/ProjectTrackers --json title,body,labels,state,assignees`.
2. Read the clause it quotes at the pinned version (3GPP: `3gpp-clause show --spec <number> --version <version> --clause <x.y.z> --cite`).
3. Work in the component's own repository, with a test for each case that carries the case id ([AGENTS.md](AGENTS.md#tests-are-required)).
4. The audit posts its report on the card and sets the Status, as [AGENTS.md](AGENTS.md) says; a verifier posts the verification report. When the audit sets In progress it also posts a Strategy comment ([AGENTS.md](AGENTS.md#the-strategy-comment-in-progress)).

## Where the code is and how to build and test it

The code is in the components' own repositories, not here. [`code.yaml`](code.yaml) lists, for each repository, what it is, how it builds and how its tests run. Each task card shows the repositories of its functions in a block "Where to build, test and exercise". A function that is not listed has no repository known yet: the audit says so and the task starts from the specification. Pull requests go against the branch that the repository's own contributing rules name.

## What is in this repository

| Item | What it is |
| --- | --- |
| `README.md` | This page |
| `AGENTS.md` | The rules: the statuses, how to audit a card, claim it, build it and cross-check it |
| `code.yaml` | For each component repository: its role, how it builds, how its tests run |
| `recipes/` | One file per repository: how to build it, run its tests, run it and exercise a feature. A starting point only: the repository's own README is the source of truth |
| `docs/` | The figures above |

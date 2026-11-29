# Research Agenda

**Status:** DRAFT for owner review — 29 November 2026. Compiled from the [README](README.md), the [24 November research checkpoint](research/2026-11-24-circuits-to-genomes.md), [AUTOMATION_STATUS.md](AUTOMATION_STATUS.md), [DISCOVERABILITY.md](DISCOVERABILITY.md) and [AI: Full Disclosure](https://randosy.github.io/project-atlas/atlas/purpose/) §05. Statuses are as reported in those sources. They have not been independently re-checked here.

This is the single list of open work, so that a successor, steward or AI agent can see what to do next. The **Who** column answers a practical continuity question: which work could an AI help carry forward, and which needs people, physical apparatus or outside judgment.

**Who key**
- **AI-capable:** an AI agent can do the work under [AGENTS.md](AGENTS.md); a human reviews the pull request.
- **AI-assisted:** AI can prepare or analyze; a human must decide, sign off or do part of the work.
- **Human required:** needs physical work, human participants, outside experts, accounts or legal decisions.

## A. Evidence and independent handoff (current milestone)

The proposed milestone is *evidence and independent handoff, not more implementations*.

| # | Item | Acceptance | Who |
|---|---|---|---|
| A1 | Publish reproducible physical trials and raw data for the Singing Rule, Pop-Can Calorimeter and Catalase Open Lab | Raw data, procedure, apparatus record and analysis published per exhibit; a second run reproduces the first within stated uncertainty | Human required (bench work); AI-assisted analysis |
| A2 | Pilot materials with 3–5 outside teachers or homeschoolers and collect simple learning measures | Pilot reports archived with consent, without personal data | Human required |
| A3 | Seek independent scientific critique of Paper 2 and the Functional Inheritance Matrix, with accessible preprints | At least one external critique recorded and answered | Human required; AI-assisted preprint preparation |
| A4 | Recruit an independent exhibit steward | Steward named in [SUCCESSION.md](SUCCESSION.md) and has passed the cold-handoff test | Human required |

## B. Circuits to Genomes research portfolio

Authoritative status lives in [circuits-to-genomes/docs/PUBLICATION_STATUS.md](https://github.com/RandoSY/circuits-to-genomes/blob/main/docs/PUBLICATION_STATUS.md). If that file and this one disagree, that file is correct.

| # | Item | Current state | Next action | Who |
|---|---|---|---|---|
| B1 | Paper 1, Architectural Economy: build and review the v13 Functional Inheritance Matrix candidate | Source candidate awaits build and review | Build it reproducibly and record the review | AI-capable build; human review |
| B2 | Paper 1: reconcile the v12 review PDF | Preserved but unreconciled | Write a reconciliation note: what v12 changed, and what was accepted or rejected | AI-assisted |
| B3 | Independently rerun the V7 computations (multiplication checks, network portfolios, PDP-8 task model, K562 pilot) | Results reported, not independently rerun | Rerun from the archived scripts and data; publish any differences | AI-capable (computational); human sign-off |
| B4 | Preserve the exact V7 originals (PDF/DOCX, figures, builder) | Manifest says these are pending | Recover and checksum them, or record them as missing | Human required (local files) |
| B5 | H3 / H3-M (Functional Equivalence Mapping) | Prospective; not validated. H2 was not supported as operationalized; keep that negative result visible | Pre-register a test design before collecting data | AI-assisted design; human decision |
| B6 | Paper 2, Functional Continuity: Hydrogen Peroxide Management | v0.1 manuscript; independent validation pending | See A3 | Human required |
| B7 | Paper 3, The Augmented Investigator: assemble the trace record | v0.6 manuscript; [trace audit protocol](research/augmented-investigator/TRACE_AUDIT.md) defined | Gather ChatGPT and Gemini/Antigravity traces, commits and failed attempts **privately**; get permissions and redact before any release | Human required (permissions); AI-assisted audit |

## C. Preservation and verification

| # | Item | Next action | Who |
|---|---|---|---|
| C1 | Recover important artifacts known to exist locally but missing from the GitHub snapshots | Inventory the gaps in [MIGRATION_QUEUE.md](MIGRATION_QUEUE.md) | Human required (local archive) |
| C2 | Reproducibility checks and exact known-good versions for the P1 flagships | Record the checks per project in its project card | AI-capable for software; human for hardware |
| C3 | Select canonical publication editions and move them to `works-and-publications` | Owner chooses editions; agent moves and links them | AI-assisted |
| C4 | Consolidate duplicated documentation only after the canonical copy is shown to be complete | Diff, then propose consolidation by PR | AI-capable; human review |
| C5 | Keep the frozen public baseline green | Weekly workflow, plus a manual run during the annual check | AI-capable |

## D. Continuity infrastructure

| # | Item | Next action | Who |
|---|---|---|---|
| D1 | **Licensing.** As of 29 November 2026, GitHub detects no license in any canonical estate repository, including this one. Here, only `historical-computing/atlas8-pdp8` is licensed (MIT). Without a license, nobody else may legally reuse or extend the work. | Owner chooses licenses: see [LICENSING.md](LICENSING.md), then repeat in each canonical repository | Human required |
| D2 | Designate a GitHub successor or move to an organization with two owners | [SUCCESSION.md](SUCCESSION.md) §2 | Human required |
| D3 | Independent copies: Software Heritage, Zenodo DOIs for validated releases, offline mirror | [SUCCESSION.md](SUCCESSION.md) §3 | AI-assisted; human accounts |
| D4 | Citation metadata | [CITATION.cff](CITATION.cff) drafted. Add the ORCID iD if one exists | Human required |
| D5 | Discoverability steps that need accounts (Search Console, Bing, analytics) | [DISCOVERABILITY.md](DISCOVERABILITY.md) | Human required |

## Updating this file

Update status and next actions freely, with a dated commit. Adding, removing or rewording a research **question** is a human decision ([AGENTS.md](AGENTS.md)). Record closed items with their outcome. Negative results stay listed.

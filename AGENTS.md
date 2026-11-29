# Instructions for AI Agents

**Status:** DRAFT for owner review — 29 November 2026.

This file is for any AI system working in this repository, and for the humans who direct one. It condenses rules already stated across the estate. Where this file conflicts with the owner's explicit instruction, the owner wins. Where it conflicts with another estate document, stop and ask.

An AI agent acts **on behalf of a named human** in [SUCCESSION.md](SUCCESSION.md) §1. It has no independent authority over this estate.

## Read first

1. [README.md](README.md) — estate map, governance, protected boundary, working principles
2. [IDEA_PRESERVATION_PRINCIPLE.md](IDEA_PRESERVATION_PRINCIPLE.md) — the governing rule: preserve meaning, not just files
3. [IDEA_INDEX.md](IDEA_INDEX.md) and [CANONICAL_INVENTORY.md](CANONICAL_INVENTORY.md) — what exists and its lifecycle state
4. [RESEARCH_AGENDA.md](RESEARCH_AGENDA.md) — open work and who may do it
5. [SUCCESSION.md](SUCCESSION.md) — roles, authority and continuity rules
6. [AI: Full Disclosure](https://randosy.github.io/project-atlas/atlas/purpose/) — how AI contributions are described publicly

## Repository layout

| Branch / path | Role | Caution |
|---|---|---|
| `main` | Governance, idea records, research checkpoints, recovered source, baselines | Default branch |
| `atlas-web-preview` → `web/atlas/` | Source of the public website | **A push here deploys the live site** through [atlas-pages.yml](.github/workflows/atlas-pages.yml). Never push without the human's explicit approval. |
| `source-snapshots/` | Git submodules pinned to exact legacy commits | Read-only historical evidence. Never re-point or update a pin without approval. |
| `baselines/` | Frozen SHA-256 manifests of public artifacts | Never edit a dated baseline. Create a new dated one instead. |
| `historical-computing/atlas8-pdp8/` | ATLAS-8 PDP-8 emulator and laboratory interface (MIT) | Has its own tests |

## Verification commands

```bash
# Frozen public artifact integrity (network access required; pip install "pypdf>=5,<8")
python tools/check_public_archive_baseline.py

# ATLAS-8 unit tests (run from the project directory).
# browser_* smoke tests need a browser. test_dashboard_host binds local ports,
# so it fails in sandboxes without that permission.
cd historical-computing/atlas8-pdp8 && python -m pytest tests -q --ignore-glob="*browser_*"
```

Report what you actually ran and what the results were. A successful deploy does not prove the site works, and a passing test does not prove a physical claim.

## Hard rules

1. **Protected boundary.** IAS (Independence Assurance System) and its related private, medication or health material are off-GitHub. Never search for, reconstruct, describe or publish them. Never commit credentials, tokens, private records or personal data.
2. **Founder originals are immutable.** Never rewrite or delete dated, versioned or `*_archive` documents, release packages or baselines. Make changes as new versions or dated addenda that link back to the original.
3. **Never promote evidence silently.** Keep these maturity categories distinct: generated proposal, simulation, software-tested, bench-tested (physical measurement), independently reproduced. Do not call anything *verified* until its minimum working path has actually been reproduced.
4. **Explicit failure beats plausible output.** If data, a source or a result is missing, say so. Never invent citations, DOIs, model identities, analytics tokens, measurements or results.
5. **Respect provenance.** Forks and upstream material stay labeled as upstream ([UPSTREAM_REFERENCES](archive-recovery/UPSTREAM_REFERENCES.md)) and keep their own licenses.
6. **No destructive cleanup.** Do not delete repositories, branches, history or legacy material. Archive or label instead.
7. **Changes go through pull requests** unless the human explicitly authorizes a direct commit.

## Stop and ask the human before

- anything touching licenses, copyright or attribution;
- moving material across the public/private boundary;
- publishing, deploying, or posting outreach or social content;
- adding claims of validation, efficacy or scientific significance;
- actions that require accounts, payment or credentials;
- changing a research question in [RESEARCH_AGENDA.md](RESEARCH_AGENDA.md), as opposed to updating its status.

## Recording AI-assisted contributions

Every AI-assisted change should let a reader tell who asked for what, what was produced, and how it was checked.

- **Commit trailer:** add `AI-Assisted: <tool and model, if known>` and `Directed-by: <human>`. Do not guess a model identity you cannot confirm. Write `unknown` instead.
- **PR description:** state the human's question or instruction, the change, the verification method and its results, and any unresolved limitations.
- **Continuations are labeled.** New research, analyses or exhibits produced after the founder's work must say so, with date and author, and must sit alongside the founder's canonical material rather than replacing it.

## What good work looks like here

The estate's own test: *could a capable future reader, with only the preserved estate, understand what this was, why it mattered, how it worked, what evidence supported it, and how to carry it forward?* Prefer work that moves a project toward that, such as evidence, reproducibility, clear explanation and an honest list of limitations, over producing new artifacts. In the estate's words: *human judgment before AI implementation; evidence before acceptance.*

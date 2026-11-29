# Succession and Continuity

**Status:** DRAFT for owner review — 29 November 2026. Items marked `TBD` require the owner's decision; nothing here takes effect until they are filled in and committed by the owner.

Project Atlas aims for its meaning to survive its original author ([Idea Preservation Principle](IDEA_PRESERVATION_PRINCIPLE.md)). Files alone cannot do that. Someone must hold the keys, pay any bills and decide what counts as progress. This file records who that is and how the estate survives if they are unavailable.

## 1. Roles

| Role | Holder | Authority |
|---|---|---|
| Founder and owner | Randall S. Young (GitHub `RandoSY`) | Full control. Sole authority over licensing, the public/private boundary, and publication claims. |
| Designated successor | `TBD` — name, GitHub account, contact method held privately | Takes control of the public estate if the owner can no longer act (see §2). |
| Independent exhibit steward(s) | `TBD` — recruitment is an open milestone ([AI: Full Disclosure](https://randosy.github.io/project-atlas/atlas/purpose/), §05) | Reproduces, explains and maintains exhibits; proposes changes by pull request. |
| AI agents | Tools operated by a human in one of the roles above | No independent authority. Must follow [AGENTS.md](AGENTS.md). An AI is never an owner, successor or steward. |

## 2. Account continuity

GitHub is the single point of failure for this public estate. Use GitHub's documented mechanisms. **Never share passwords, tokens or recovery codes**, including in this file or any repository.

- [ ] **Designate a GitHub successor** for the personal account (*Settings → Account → Successor settings*). If the owner dies, a designated successor can manage the owner's public repositories after GitHub's verification process. `TBD`
- [ ] **Or** move the canonical repositories into a GitHub organization with at least two owners. That gives continuity during the owner's lifetime too, not only after death. Repository transfers keep redirects, but test the GitHub Pages URL afterwards. The site URL `randosy.github.io/project-atlas/` depends on the account or organization name.
- [ ] Record where the successor will find private instructions (off-GitHub). Those instructions should cover any domains, paid services and the protected IAS archive. `TBD`

### Known external dependencies

| Dependency | Used for | Risk if the owner is unavailable |
|---|---|---|
| GitHub account `RandoSY` | All canonical repositories and GitHub Pages | Total, unless §2 is done |
| `project-atlas-lab.duckdns.org` | The separately hosted Calculus site that Atlas pages link to ([atlas-pages.yml](.github/workflows/atlas-pages.yml)) | Links break when the host or DNS account lapses |
| Scheduled GitHub Actions ([public-archive-baseline.yml](.github/workflows/public-archive-baseline.yml)) | Weekly integrity check of frozen public artifacts | GitHub disables scheduled workflows in public repositories after 60 days without repository activity. The static Pages site stays up, but the check stops running. Re-enable it from the Actions tab. |
| IAS (off-GitHub, protected) | Out of scope for this public estate | Needs its own private succession arrangement |

## 3. Independent copies

GitHub is not an archive. Keep at least two copies that do not depend on the owner's GitHub account.

| Copy | How | Status |
|---|---|---|
| Local mirror of every canonical repository and pinned submodule | `git clone --mirror` for each repository listed in the [README estate map](README.md#estate-map), plus each repository referenced under `source-snapshots/` | `TBD` |
| Second, offline or off-site copy | Same mirrors on separate media held by a different person or place | `TBD` |
| Software Heritage | Submit each public repository at https://archive.softwareheritage.org/save/ (free, permanent, gives identifiers you can cite) | `TBD` |
| Zenodo DOIs for validated releases | Connect the GitHub account to Zenodo. Each GitHub *release* is then archived with a DOI. Only release validated material, and never assign a DOI to unreleased research ([DISCOVERABILITY.md](DISCOVERABILITY.md)). | `TBD` |
| Web snapshot of the public site | Submit key pages to the Internet Archive (https://web.archive.org/save) after major updates | `TBD` |

A copy only counts once it has been restored and checked: clone it, open the README, and run one documented check.

## 4. What a successor or steward may do

1. **Preserve the founder's originals.** Do not rewrite or delete dated, versioned or archived documents. Add corrections as dated addenda or new versions, following the existing `*_archive` and versioned-PDF pattern.
2. **Continue the work openly.** New research, corrections and extensions are welcome. They must be labeled as continuations, with author (human and any AI assistance), date and verification method. They must never be presented as the founder's work.
3. **Keep the boundaries.** IAS and private, medical or credential material never enter the public estate. Upstream and third-party material keeps its own license and attribution ([UPSTREAM_REFERENCES](archive-recovery/UPSTREAM_REFERENCES.md)).
4. **Keep maturity labels honest.** The labels are indexed → archived → published → software-tested → bench-tested → independently reproduced. Never silently promote a project from one label to the next.
5. **Sunset gracefully.** If nobody can maintain the estate, mark the repositories as *archived* (read-only) with a closing README note rather than deleting them. Archived repositories stay public and citable.

## 5. Annual continuity check

Once a year, the owner or steward should do the following (from the [Successor's Handbook](https://randosy.github.io/project-atlas/atlas/handbook/)):

- open the home page and the five prioritized exhibits;
- download and verify one release package (for example, Catalase Open Lab v1.1, checked against its `SHA256SUMS.txt`);
- run one browser experiment and one local physical experiment;
- run `python tools/check_public_archive_baseline.py` (needs network access and `pypdf`);
- restore one independent copy from §3;
- record the result below.

| Date | Performed by | Result | Follow-up |
|---|---|---|---|
| `TBD` | | | |

## 6. Cold-handoff test

Succession is demonstrated, not declared. Give the estate to a capable person who has never met the founder. They pass if they can explain the central idea, reproduce one meaningful result, and decide what to investigate next, using only the public estate. Record attempts here.

| Date | Reader | Outcome | Gaps found |
|---|---|---|---|
| `TBD` | | | |

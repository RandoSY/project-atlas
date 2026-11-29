# Licensing

**Status:** PROPOSAL for owner decision — 29 November 2026. Licensing is a legal choice that only the copyright holder can make. Nothing here is legal advice.

## Why this matters

As of this date, GitHub detects **no license** in any canonical Project Atlas estate repository. Without a license, default copyright applies: others may read the work, but may not legally copy, adapt or redistribute it. That blocks exactly the continuation the estate is designed for.

## Proposed split

| Material | Proposed license | Reason |
|---|---|---|
| Source code, firmware, scripts, workflows | **MIT** (a `LICENSE` file will be added once adopted) | Permissive and simple. Already used by `historical-computing/atlas8-pdp8` and several estate source repositories. |
| Text, manuals, papers, curricula, illustrations, comics, photos and data created by the author | **CC BY 4.0** (https://creativecommons.org/licenses/by/4.0/) | Allows reuse and adaptation, and requires attribution. This protects credit while allowing continuation. |

Alternatives the owner may prefer:
- **CC BY-SA 4.0** for content, which requires derivatives to stay open.
- **Apache-2.0** for code, which adds an explicit patent grant.
- **CC BY-NC** is not recommended. It blocks schools, publishers and archives that charge any fee, and it complicates succession.

## Exclusions (whatever is chosen)

- `source-snapshots/` submodules, forks, upstream and third-party material keep **their own** licenses and attribution ([UPSTREAM_REFERENCES](archive-recovery/UPSTREAM_REFERENCES.md)).
- Third-party datasets keep their terms. For example, SIMUL data is CC BY-SA 4.0.
- IAS is not part of this repository and is not licensed by it.
- The separately hosted Calculus site is outside this repository.

## Applying it across the estate

- [ ] Owner confirms the choice above or amends it.
- [ ] Add `LICENSE` (code) and a content-license notice to this repository.
- [ ] Repeat in each canonical repository listed in the [README estate map](README.md#estate-map), plus `circuits-to-genomes` and `architectural-economy`.
- [ ] Add a footer to the public site: *"Text and media © Randall S. Young, CC BY 4.0 unless noted; code MIT."*
- [ ] Update [CITATION.cff](CITATION.cff) if the license differs from MIT.

## Content license notice (to adopt)

> Except where otherwise noted, text, documentation, curricula, illustrations, photographs and data authored by Randall S. Young in this repository are licensed under the Creative Commons Attribution 4.0 International License (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/. Source code is licensed under the MIT License; see `LICENSE`. Third-party and upstream material retains its original license.

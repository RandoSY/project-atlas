# Project Atlas continuity overlay

Version 0.1 — 2026-12-05

Preserve physical organization; extend logical organization. Existing repositories, directories, files and URLs remain canonical. This overlay does not replace CANONICAL_INVENTORY.md, LEGACY_REPOSITORY_MAP.md, IDEA_INDEX.md, baselines/ or archive-recovery/.

## Acceptance objective
Verifiably complete, independently recoverable, and capable of supporting continued research and teaching beyond the original investigator's involvement.

## Metadata contract
Each artifact record should contain a stable ID, repository, relative path, pinned commit, version, SHA-256 (null until verified), provenance, rights status, dependencies, conceptual tags, preservation classification and validation evidence. Distinguish original PDF/ZIP, source-only, transcription, and software/hardware validation. Never infer publication from mentions. Keep private candidate records outside public GitHub.

## Operating procedure
1. Reconcile existing canonical inventory and baseline manifests; do not move files.
2. Register approved public artifacts by exact path and commit; compare original and public SHA-256.
3. Preserve repository histories and release assets in independent offline storage, retaining paths. Review rights before copying or redistributing restricted assets.
4. Restore into a clean location and verify hashes, builds and representative experiments. Record failures explicitly.
5. Maintain successor dossiers: purpose, prerequisites, procedure, evidence, limitations and next questions.

This is an initial governance layer, not a completed inventory or backup. Existing integrity workflows remain authoritative for their stated scope. No private originals are authorized for publication.

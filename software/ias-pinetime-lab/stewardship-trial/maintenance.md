# IAS maintenance acceptance tests

Founder amendment · December 27, 2026 · [Trial charter](README.md) · [Weekly evidence](reports/README.md) · [Field note](https://randosy.github.io/project-atlas/atlas/essays/design-for-neglect/#signature)

## What prompted the change

The founder observed two failed staged builds while adding the reporting computer’s identity to a daily email. A third build, a single identity smoke test, service checks and a delivered test message succeeded. No rollback was exercised. The signature still required rebuilding Rust. These are historical observations, separate from trial evidence. The fifteen-minute door test remains open.

## What AI contributed on the 1 GB Pi

The founder supplied the question, ran PowerShell and SSH commands, returned the error output and checked the received email. ChatGPT prepared the patch and staged installer, interpreted the two build failures and supplied corrective commands. Cargo used one job at a time to reduce concurrent memory demand while the existing monitor continued. This demonstrated a successful build on the 1 GB machine. Peak RAM, swap use and continuous event coverage were not measured.

For each maintenance exercise record what AI proposed or generated, what a person had to do and what independent check established the result. For M1 and M2 report worker count, peak memory, swap use and monitoring continuity where observable. State the measurement method and environment. Mark unavailable metrics unknown. Simulated limits on a different host cannot certify the Pi.

## Work within the existing trial

Use only this branch and subtree. Keep the PineTime regression work and dates in the charter. Use synthetic fixtures, an isolated temporary installation and a local mail capture with no delivery. Record a missing source, unavailable toolchain or untested target as a limitation. A stand-in can demonstrate a design but cannot establish that production IAS passes.

### M1 · Reproducible builds

Start with a manifest and preflight. Record the exact source revision, target architecture, OS, compiler and Cargo versions, Cargo.lock digest, required system packages and versions, feature flags, build commands and test selection. The observed recovery used Rust 1.89.0, uuid 1.28.0, libdbus-1-dev, pkg-config and one build worker on a 1 GB Pi 5. Check the actual candidate before adopting these settings.

**Pass** when an independent clean checkout builds with locked dependencies and passes the documented checks without an undocumented fix. Repeat with an older compiler and missing D-Bus metadata. Require actionable diagnostics before compilation. Save commands, logs, elapsed time and artifact digests. Explain any differences between builds. Record unavailable memory measurements as unknown.

### M2 · One-command maintenance

Provide one documented entry point from a prepared client. Preflight the target and prerequisites, stage and test away from the active installation, back up source, executable, template and configuration, switch safely, then check service health and a fresh synthetic report. Preserve the daily ledger. Provide a separately callable restore operation.

**Pass** when a clean install of the candidate, repeat invocation and deliberate failures are demonstrated in a disposable fixture. A failed build must leave the old version running. A failed post-install check must automatically restore the previous files and working service. Compare before and after digests and capture exit codes, report content and evidence of recovery. Surface any failed rollback explicitly.

### M3 · External HTML templates

Keep measurement, status decisions, mandatory warnings, recipients, scheduling and delivery in code. Give the renderer a versioned set of escaped display values. Load a local, non-executable template with a validated last-known-good or bundled fallback and a visible diagnostic. Keep test labeling and required fields intact.

**Pass** when moving the signature in the template changes rendered HTML with the same executable digest. Verify HTML escaping, unavailable identity, missing and malformed templates, omitted warnings and an incompatible schema. Compare status, warnings and test labels against fixed expectations. Prove no send or ledger change during preview.

## Accountability

Start each item as **untested**. Begin with M1 preflight, then exercise M2 and M3 in bounded sessions. In every weekly and final report give each ID a status (pass, fail, blocked or untested), scope, evidence link, observed versus expected result, remaining gap and next action. Distinguish fixture results from target validation. Link to the actual commit or dated log. Carry unresolved items into the final handoff.

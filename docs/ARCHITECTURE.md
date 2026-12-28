# `ukrainian-sentiment` Architecture

## Overview

`ukrainian-sentiment` compiles disjoint, NFC-normalized Ukrainian polarity and modifier lists (`data/categories/*.txt`) deterministically via `scripts/build_datasets.py` into `core` (5,331), `extended` (5,477), `phrases` (179), `modifiers` (43), JSON, and backward-compatible semicolon CSV.

## Failure Modes (FMEA)

| Failure Mode | Mitigation |
| :--- | :--- |
| Negation flips missed (`не поганий`) | Clause-bounded negation shifting in `_core.py` |
| Upstream stopword stripping removes negations | Documented `keep_negations=True` integration with `ukrainian-stopwords` |
| Profanity in formal analytics | Toggleable via `include_profanity=False` |

## Pipeline & Data Flow

```text
  Input / Request / Raw Text / Manifest
        |
        v  1. Ingress Validation (Schema, Encoding, Boundary Checks)
  Normalized Internal Representation (Typed Contracts / UTF-8)
        |
        v  2. Core Processing Plane (Deterministic Execution Engine)
  Structured Output + Audit Metadata
        |
        v  3. Verification & Guardrail Gate (Idempotence, Parity, Egress Safety)
  Consumer Surface (Python API / CLI / Static Dataset / CI Gate)
```

## Module Responsibilities

| Layer | Responsibility | Invariant |
| :--- | :--- | :--- |
| **Ingress / Parsing** | Normalize inputs, validate encodings and schemas | Fail-closed on malformed payloads |
| **Core Engine** | Deterministic domain logic with minimal dependencies | Reproducible output for identical inputs |
| **Verification / Tests** | Unit, contract, and regression checks | Zero unverified breaking changes |
| **Documentation** | Reader-first README, architecture, and competitive research | Synced to live implementation |

## AIAG-VDA FMEA Controls

| Failure Mode | Potential Effect | Severity | Detection / Control | Mitigation |
| :--- | :--- | :-: | :--- | :--- |
| Malformed input encoding | Silent parse corruption | High | Strict UTF-8 / schema validation | Reject early with explicit error |
| Dependency / API drift | Broken downstream consumers | Medium | Automated CI / pytest checks | Pin contracts & semantic versioning |
| Unintended data egress | Confidentiality risk | High | Boundary isolation & local-first defaults | Zero telemetry / strict quarantine |
| Missing negation or apostrophe variant | Degraded NLP precision | Medium | Curated benchmark / unit regression suite | Preserve linguistic invariants |
| Incomplete error context | Slow incident triage | Low | Structured diagnostics & docs | Actionable error messages |

## Operational Notes

- **Zero unplanned side effects:** Prefer read-only inspection and explicit opt-in mutations.
- **Reproducibility:** Keep builds, tests, and validation deterministic across Linux, WSL2, and macOS.
- **Maintainability:** Document architectural decisions and trade-offs alongside executable tests.
- **Security:** Never embed credentials, tokens, or personal absolute paths in documentation or source files.
- **Verification:** Run repository test suites before publishing or tagging releases.

See [docs/COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) for ecosystem positioning.

## Reliability & Maintainability Checklist

- Verify deterministic output across repeated invocations with identical inputs.
- Enforce strict UTF-8 decoding and fail-closed schema validation at ingress.
- Keep zero telemetry, zero hidden network calls, and zero hardcoded absolute paths.
- Run the repository test suite (`pytest -q`) before every release tag.
- Keep `README.md`, `docs/ARCHITECTURE.md`, and `docs/COMPETITIVE_RESEARCH.md` synced to live code.
- Maintain clear separation between core domain logic and optional external adapters.
- Document breaking changes and migration steps in `CHANGELOG.md` when applicable.
- Confirm zero private identifiers or credentials exist in public-facing documentation.
- Preserve existing APIs, licenses, and attribution notices across doc updates.
- Review FMEA controls whenever new external integrations or formats are added.

## Verification Commands

- `pytest -q` — Run automated unit and integration tests.
- `ruff check .` — Verify lint hygiene and style compliance.
- `mypy --strict src` — Verify strict static type safety where configured.
- Keep CI green prior to tagging or exporting releases.

## Change Management Notes

- Track architectural decisions alongside code changes for long-term auditability.
- Prefer small, reversible two-way-door edits over sweeping speculative refactors.
- Document explicit non-goals in `When NOT to Use` to prevent scope creep.
- Re-audit boundary isolation whenever directory layouts or pack manifests change.

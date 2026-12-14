# ADR-0001 - Independent SDD contexts in a monorepo

## Status

Accepted

## Date

2026-12-14

## Context

The AI Engineering course contains multiple independent
deliverables that share a single Git repository.

Each deliverable requires its own SDD context without
creating nested Git repositories or modifying the shared
branching strategy.

## Decision

Use GitHub Spec Kit 1.5.0 independently within each
deliverable directory.

Use the generic integration and original Bash scripts.

Configure SPECIFY_INIT_DIR explicitly to select the
active SDD project.

Keep Git branch management independent from feature
directory management.

Do not explicitly install the Spec Kit Git extension.

## Validation

An isolated proof of concept confirmed:

- Independent Git and SDD roots.
- Feature generation within the SDD directory.
- Plan generation within the feature directory.
- Availability of task documents.
- Successful prerequisite validation.
- Preservation of the active Git branch and commit.
- Relative feature directory persistence.
- No nested Git repositories.

## Observations

- Dry-run filesystem side effects were not fully verified.
- Negative validation of missing tasks remains unverified.

Neither observation blocks the selected architecture.

## Consequences

Positive:

- Independent SDD contexts.
- Shared Git history.
- Portable feature configuration.
- Reuse of original Spec Kit scripts.

Trade-offs:

- SDD context must be activated before running scripts.
- ChatGPT integration requires assisted manual execution.
- Spec Kit upgrades require compatibility validation.

# ADR-0005 — Git workflow

**Status:** proposed · **Date:** 2026-11-29

## Context
Charter R22 allows changes to `main` only through a pull request with green checks, and R6
separates the author of a change from its examiner. On 2026-11-29 the repository is local
and has no remote, so there is no pull request and no CI run yet.

## Decision
- The root commit on `main` is the charter alone.
- All other work is committed on a branch named `phase<n>/<slug>` (the foundation branch is
  `bootstrap/foundation`), one task per commit.
- While there is no remote, a branch reaches `main` by a fast-forward merge made by the
  maintainer after the checks pass locally. Once a remote exists, by pull request with CI
  green on Ubuntu and Windows.
- Commits made by an AI session carry the maintainer as author and the session as co-author,
  without changing the maintainer's git configuration.
- The repository sets `core.longpaths` so that Git for Windows accepts paths beyond 260
  characters.
- The CI workflow is kept as a template in
  [`docs/engineering/ci/github-workflow.yml`](../ci/github-workflow.yml). The maintainer
  installs it as `.github/workflows/ci.yml` when the remote is created: an AI session
  working on the maintainer's machine is not allowed to write workflow files, and should
  not be.

## Consequences
- `main` always holds a state the maintainer has accepted.
- The first pull request, when a remote is created, also tests the CI itself.
- A builder session never merges into `main`.

## Alternatives considered
- **Committing the foundation directly on `main`.** Simpler, but the first content of `main`
  after the charter would then be something the maintainer has not reviewed.

# 0009. The first stable 1.x release is 1.1.0

Status: Accepted · 2026-12-27 ([#86](https://github.com/adamghill/coltrane/issues/86))

## Context
Projects made by `coltrane create` had `coltrane <= 1` and no lock file. `<= 1` allows 1.0.0, so releasing
it would have upgraded those sites to a version with breaking changes on their next deploy.

## Decision
Skip 1.0.0. The first stable release is 1.1.0, and new projects get `coltrane >= 1.1.0, < 2`.

## Consequences
- Never publish a stable 1.0.0 (or 1.0), even now.
- Breaking changes wait for 2.0.

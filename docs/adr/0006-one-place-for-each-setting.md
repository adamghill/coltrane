# 0006. Each setting has one place to go

Status: Accepted · 2026-12-25 ([`f3c32ff`](https://github.com/adamghill/coltrane/commit/f3c32ff), [#85](https://github.com/adamghill/coltrane/issues/85))

## Context
A setting could be in `.env`, in `initialize()`, in `COLTRANE` or in `coltrane.toml`. `initialize()` also
added defaults that hid the values in `coltrane.toml`.

## Decision
Standalone sites use `coltrane.toml`, and Django projects use `COLTRANE` in `settings.py`. The same
setting in both is an error, and so is an unknown key in `coltrane.toml`. Only `COLTRANE_SITE_URL` and
`COLTRANE_IS_SECURE` can be overridden by environment variables, because they change for each deployment.

## Consequences
- There is no order of precedence to remember, apart from those two variables.
- New settings go in `coltrane.toml` and don't get an environment variable.
- Redirects moved there too, from `redirects.json`.

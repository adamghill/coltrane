# 0008. Compress CSS and JavaScript with `dj-cinch`

Status: Accepted · 2026-12-25 ([`23054c9`](https://github.com/adamghill/coltrane/commit/23054c9), [#84](https://github.com/adamghill/coltrane/issues/84))

## Context
`django-compressor` treats templates with the same name as one template, so with an engine for each site
([0007](0007-one-template-engine-per-site.md)) it only compressed the first site's.

## Decision
Use [`dj-cinch`](https://github.com/adamghill/dj-cinch), a fork that compresses each engine's templates.
It is an optional extra.

## Consequences
- `DJ_CINCH` replaces the `COMPRESS_*` settings, which are ignored without an error.
- `compress` has to run after `collectstatic`, because it can need the hashed file names ([#89](https://github.com/adamghill/coltrane/issues/89)).

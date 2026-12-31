# 0011. Drafts are private, and can be previewed with `DEBUG`

Status: Accepted · 2026-12-30 ([#99](https://github.com/adamghill/coltrane/pull/99))

## Context
`draft: true` only kept a page out of `sitemap.xml` and `rss.xml`. It was still served, built, and listed
by `directory_contents`.

## Decision
A draft is not built, listed, or served. The exception is its own URL when `DEBUG` is `True`, so it can be
previewed with `play`. `record` also removes the HTML that an earlier build made for it.

## Considered options
- **A `--drafts` flag**, like Jekyll's and Hugo's: one more thing to know, when `DEBUG` already means
  "this isn't public". It could be added later for a static preview site.
- **List drafts when `DEBUG` is `True`:** lists would look different after deploying.

## Consequences
- A deployed site without `DEBUG=False` still serves drafts.

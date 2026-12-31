# 0004. Don't use the first heading as the title

Status: Rejected · 2022 ([#25](https://github.com/adamghill/coltrane/issues/25))

## Context
A page without a `title` in its frontmatter could use its first `h1`.

## Decision
Rejected after starting to build it, because it was too much magic. The title is only what the
frontmatter says.

## Consequences
- Pages without a `title` have an empty `<title>` and RSS title. Reporting them is a better fix than
  guessing ([0018](0018-frontmatter-schemas.md)).

# 0017. Default frontmatter for a folder

Status: Proposed · 2026-12-30

## Context
Every article repeats the same `template`, `lang` or `author`.

## Decision
`coltrane.toml` can set default frontmatter for a folder, like Jekyll's front matter defaults. The page's
own frontmatter wins, and then the deepest folder.

## Considered options
- **A data file in each folder, like Eleventy:** closer to the content, but one more place to look
  ([0006](0006-one-place-for-each-setting.md)).

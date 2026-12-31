# 0018. Check frontmatter against a schema

Status: Proposed · 2026-12-30, after [0012](0012-content-index.md)

## Context
A typo in frontmatter, like `publish_dat`, is silent. The page is just missing something.

## Decision
A site can describe the frontmatter of a folder, like Astro's content collections. A build fails with the
file and the field that is wrong. `msgspec` is already a dependency and can do the checking.

## Open questions
- Whether a schema is a Python class or part of `coltrane.toml`. A class can use any type, but standalone
  sites have no obvious file for it.

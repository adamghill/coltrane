# 0022. Build pages that are only an HTML template

Status: Proposed · 2026-12-30

## Context
`templates/app.html` is served at `/app` ([0003](0003-html-and-wildcard-templates.md)), but `record` only builds
Markdown files, so the page is missing from the static site without a warning.

## Decision
`record` builds them too. Templates with a `*` are skipped, with a message that lists them.

## Open questions
- `templates` also has base templates and partials, which are reachable by URL today. They need to be left
  out, e.g. names that start with `_`, or a separate folder for pages.

# 0001. Build on Django, with files instead of a database

Status: Accepted · 2022-01-01

## Context
Static site generators each have their own templates, plugins and configuration. A Django developer
already knows a template language and has a large set of apps to choose from.

## Decision
Coltrane is a thin layer on Django. Content is Markdown files, data is JSON files, and a file's path is
its URL, so a site needs no models, views, URL routes or database. Template tags, middleware and
third-party apps are Django's own.

## Consequences
- Coltrane follows Django's release schedule, and uses some of its internals (listed in `AGENTS.md`).
- A feature that needs a database doesn't belong in the core. An app added by the site can have one.
- Finding content means reading files, which is what [0012](0012-content-index.md) is about.

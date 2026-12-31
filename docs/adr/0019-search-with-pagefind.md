# 0019. Search with Pagefind

Status: Proposed · 2026-12-30 ([#18](https://github.com/adamghill/coltrane/issues/18))

## Context
[#18](https://github.com/adamghill/coltrane/issues/18) considered `lunr.py` with Django's cache, and a search page without JavaScript. That only works for
live sites.

## Decision
`record` runs [Pagefind](https://pagefind.app) on the HTML it built, as an optional extra. Pagefind has a
Python package that includes the program, and its own search box.

## Considered options
- **`lunr.py`:** needs a server, or its own JavaScript for static sites.
- **SQLite full-text search:** good for live sites, but needs a database
  ([0001](0001-build-on-django.md)).

## Open questions
- Live sites have no built HTML to index. They might need to run `record` when deploying.

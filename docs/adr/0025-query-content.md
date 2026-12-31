# 0025. Query content from Python and templates

Status: Proposed · 2026-12-31, after [0012](0012-content-index.md)

## Context
`directory_contents` can only choose a folder, exclude slugs and sort by one key. Anything else, like the
five newest pages with a tag, needs a custom template tag that finds and parses the files itself.

## Decision
The index in [0012](0012-content-index.md) can be queried in plain Python, with a small part of the
`QuerySet` API. For example:

```python
content.filter(tags="django").order_by("-publish_date")[:5]
```

It filters the frontmatter in memory, so it doesn't convert any Markdown. `directory_contents`, the sitemap,
RSS and tags ([0015](0015-tags.md)) use it too.

## Considered options
- **Mount the folder as a SQLite table**, with
  [`django-markdown-database`](https://pypi.org/project/django-markdown-database/): real `QuerySet`s, but in
  0.1.2 each query walks the folder and parses the files again, because filters aren't passed to the
  extension. It has no wheels, so installing it needs Rust, and it uses Unix-only file APIs. It also needs
  a database engine and a model for each folder, which goes against [0001](0001-build-on-django.md).
- **Copy the frontmatter into an in-memory SQLite database:** real `QuerySet`s without the extension, but a
  site needs a database setting, and the copy has to be kept in sync with the files.
- **More arguments for `directory_contents`:** enough for tags, but each new filter is another argument, and
  Python code can't use it.

## Consequences
- It looks like a `QuerySet` but isn't one, so the docs have to list what it supports.
- Pages can be missing a key or have different types for it, so filtering and sorting need rules for that.

## Open questions
- Which lookups to support besides equality, and whether a list like `tags` matches on any item.
- How templates use it: more arguments for `directory_contents`, or a new tag.
- Whether a folder includes its subfolders ([#101](https://github.com/adamghill/coltrane/issues/101)).

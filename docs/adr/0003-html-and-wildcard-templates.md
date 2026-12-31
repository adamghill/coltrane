# 0003. Fall back to HTML templates, with `*` for any part of a URL

Status: Accepted · 2023-11-19 ([`682226a`](https://github.com/adamghill/coltrane/commit/682226a), [#49](https://github.com/adamghill/coltrane/issues/49), [#53](https://github.com/adamghill/coltrane/issues/53), [#54](https://github.com/adamghill/coltrane/issues/54))

## Decision
If there is no Markdown file for a URL, look for an HTML template with the same path, then for templates
with `*` in place of parts of it, e.g. `app/*.html`. Markdown always comes first.

## Consequences
- Dynamic pages like `/app/some-user` don't need a URL route or a view. `last_path`, `paths` and
  `raise_404` give the template what a view would have.
- A top-level `*.html` answers every unknown URL with a 200 unless it raises a 404. The
  `disable_wildcard_templates` setting turns wildcards off.
- A static build can't list the URLs that a wildcard matches ([0022](0022-build-html-templates.md)).

# 0016. Split lists into pages with real URLs

Status: Proposed · 2026-12-30, after [0012](0012-content-index.md)

## Decision
A list can be split into pages at URLs like `/articles/page/2/`. `?page=2` can't work in a static site.

## Consequences
- `page` becomes a reserved name in URLs. A Markdown file at the same path wins.
- The build has to know how many pages there are, so the page size is set in frontmatter, not in a
  template tag that only runs while rendering.
- It uses Django's `Paginator`, so templates get its usual `page_obj`.

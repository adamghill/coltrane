# 0012. Load each site's content once, into an index

Status: Proposed · 2026-12-30

## Context
The views, `directory_contents`, the sitemap, RSS and the build each find and render content on their own.
- Each page is converted three times in a build: for its HTML, the sitemap and RSS. With 400 pages the
  last two took about 1.7s each, out of 7.1s.
- Data files are read again for every page (3.3ms for 20 files).
- They disagree. Only some skipped drafts, and `directory_contents` gets the wrong slug for a file in a
  nested folder, which makes the page a 404
  ([#101](https://github.com/adamghill/coltrane/issues/101)).

## Decision
One index for each site has every page's slug, URL, frontmatter, HTML and status, and everything else asks
it. The frontmatter is loaded first, and the HTML is only converted when it is needed. The live site loads
a file again when its modified time changes.

## Consequences
- Tags, pagination, search, schemas and related pages all need this, so it comes first.
- Rules like "drafts are private" are in one place.
- It holds every page's frontmatter in memory, for each process.

## Open questions
- How a live site notices new and deleted files without checking the folder on every request.
- Whether it replaces `data_cache` and `view_cache`.

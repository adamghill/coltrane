# 0012. Load each site's content once, into an index

Status: Accepted · 2026-12-31 ([#104](https://github.com/adamghill/coltrane/pull/104))

## Context
The views, `directory_contents`, the sitemap, RSS and the build each find and render content on their own.
- Each page is converted three times in a build: for its HTML, the sitemap and RSS. With 400 pages the
  last two took about 1.7s each, out of 7.1s.
- Data files are read again for every page (3.3ms for 20 files).
- They disagree. Only some skipped drafts, and `directory_contents` gets the wrong slug for a file in a
  nested folder, which makes the page a 404
  ([#101](https://github.com/adamghill/coltrane/issues/101)).

## Decision
One index for each site has every page's slug, frontmatter, HTML and draft status, and everything else asks
it. The frontmatter is loaded first, and the HTML and `toc` are only converted when they are used. Both are
kept until the file changes.

**Changes** are found by checking the folder when something asks for a list, and reading only the files with a
new modified time or size. It takes about 1ms for 400 files, so there is no file watcher, timeout or setting.
Serving a page only has to check its own file.

It is built in three parts:
1. `directory_contents`, the sitemap and RSS.
2. Serving pages, and the build. Not done yet.
3. Data files. Not done yet.

**Caches:** `view_cache` stays, because it also saves the result of a page's template tags. Data files can be
checked for changes in the same way, so part 3 would deprecate `data_cache`.

## Considered options
- **Only check again after a number of seconds:** checking is already fast, and edits would show up late.
- **Watch the folder for changes:** needs a dependency and a thread in each process.
- **Keep the index in Django's cache:** processes could share it, but it would have to be loaded and checked
  each time anyway.

## Consequences
- Tags, pagination, search, schemas and related pages all need this, so it comes first.
- Rules like "drafts are private" are in one place.
- It holds every page's frontmatter and Markdown in memory, for each process. HTML is added as it is used.
- A change that keeps the same modified time and size isn't noticed until the process restarts.

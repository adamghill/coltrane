# 0013. Render every page in each build

Status: Proposed · 2026-12-30, after [0012](0012-content-index.md)

## Context
Skipping unchanged pages ([0010](0010-skip-unchanged-pages.md)) leaves old HTML behind when anything but the
Markdown file changes.

## Decision
Render everything, every time. Only write files that are different, and remove the HTML of pages that no
longer exist. Remove `--threads`, or keep it as a number of processes if builds are still too slow.

## Considered options
- **Track what each page depends on:** templates, includes, data files and lists of other pages. It is hard
  to get right with any template tag allowed, and a mistake publishes an old page without an error.
- **Render everything if any template or data file changed:** simpler, but a new article would still be
  missing from the pages that list it.

## Consequences
- `output.json` is only needed to know which files a build made, so that it only removes its own.
- Large sites depend on rendering being fast. Measure one before removing the old way.

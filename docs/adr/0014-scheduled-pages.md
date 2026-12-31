# 0014. Publish and expire pages by date

Status: Proposed · 2026-12-30 ([#29](https://github.com/adamghill/coltrane/issues/29))

## Decision
A page with a `publish_date` in the future is treated like a draft ([0011](0011-drafts-are-private.md)) until then.
A new `expire_date` does the same after it passes. This is how Hugo's `publishDate` and `expiryDate` work.

## Consequences
- Pages that have a future `publish_date` today would disappear, so the changelog has to say so.
- A live site publishes on time. A static site needs a build that day, e.g. a scheduled GitHub Action.
- `view_cache` can keep showing an expired page until the cache runs out.

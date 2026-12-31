# 0020. Images next to content, and resizing them

Status: Deferred · 2026-12-30

## Context
Hugo and Zola can keep an article's images in the article's folder, and make smaller versions of them.
In Coltrane images go in `static`, away from the Markdown that uses them.

## Decision
Deferred. It is the largest idea here: it needs relative links in `dj-md`, serving files from `content`,
hashed names, and `Pillow` for resizing.

## Consequences
- If it is picked up, do the two parts separately. Images next to content is useful without resizing.

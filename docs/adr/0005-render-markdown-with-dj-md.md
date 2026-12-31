# 0005. One Markdown renderer, `dj-md`

Status: Accepted · 2026-12-25 ([`dea5ae2`](https://github.com/adamghill/coltrane/commit/dea5ae2), [#85](https://github.com/adamghill/coltrane/issues/85))

## Context
Coltrane started with `markdown2`. `markdown-it-py` was tried because it might be faster, but benchmarks
were too close to be worth a change ([#15](https://github.com/adamghill/coltrane/issues/15)). `mistune` was added as an option in 2022 ([`652ff48`](https://github.com/adamghill/coltrane/commit/652ff48)) and
became the only renderer in 2024 ([`42135da`](https://github.com/adamghill/coltrane/commit/42135da)). Its output changed between versions ([#82](https://github.com/adamghill/coltrane/issues/82)), and template
tags inside code needed workarounds ([#46](https://github.com/adamghill/coltrane/issues/46)).

## Decision
Render with [`dj-md`](https://github.com/adamghill/dj-md), and remove the settings to choose a renderer
or its plugins.

## Consequences
- It is much faster, follows GitHub's Markdown, and knows about Django template tags.
- Syntax that GitHub doesn't have, like `==highlight==`, was removed. `docs/source/migrating.md` has the
  replacements.
- There is one kind of output to test and document. New syntax is added to `dj-md`, not here.

# Architecture decision records

An ADR records a choice between alternatives, or an idea that was proposed, rejected or deferred. Bug
fixes are in commit messages and PR descriptions.

Statuses: **Accepted** (on `main`), **Proposed** (not decided or not merged), **Deferred** (not now),
**Rejected**.

0001 to 0010 and 0023 were written on 2026-12-30 from commits, PRs, issues and docs. Their dates are when
the choice was made.

A Proposed record isn't a promise. When one is built, change its status, link the PR, and answer its open
questions.

| # | Decision | Status |
|---|---|---|
| 0001 | [Build on Django, with files instead of a database](0001-build-on-django.md) | Accepted |
| 0002 | [The same site can be live, static, or inside a Django project](0002-live-static-and-integrated.md) | Accepted |
| 0003 | [Fall back to HTML templates, with `*` for any part of a URL](0003-html-and-wildcard-templates.md) | Accepted |
| 0004 | [Don't use the first heading as the title](0004-no-title-from-heading.md) | Rejected |
| 0005 | [One Markdown renderer, `dj-md`](0005-render-markdown-with-dj-md.md) | Accepted |
| 0006 | [Each setting has one place to go](0006-one-place-for-each-setting.md) | Accepted |
| 0007 | [One Django template engine for each site](0007-one-template-engine-per-site.md) | Accepted |
| 0008 | [Compress CSS and JavaScript with `dj-cinch`](0008-compress-with-dj-cinch.md) | Accepted |
| 0009 | [The first stable 1.x release is 1.1.0](0009-first-stable-release-is-1-1.md) | Accepted |
| 0010 | [Skip pages that haven't changed, and build with threads](0010-skip-unchanged-pages.md) | Accepted (0013 would replace it) |
| 0011 | [Drafts are private, and can be previewed with `DEBUG`](0011-drafts-are-private.md) | Accepted |
| 0012 | [Load each site's content once, into an index](0012-content-index.md) | Proposed |
| 0013 | [Render every page in each build](0013-render-every-page.md) | Proposed |
| 0014 | [Publish and expire pages by date](0014-scheduled-pages.md) | Proposed |
| 0015 | [Tags, with a page and a feed for each](0015-tags.md) | Proposed |
| 0016 | [Split lists into pages with real URLs](0016-pagination.md) | Proposed |
| 0017 | [Default frontmatter for a folder](0017-frontmatter-defaults.md) | Proposed |
| 0018 | [Check frontmatter against a schema](0018-frontmatter-schemas.md) | Proposed |
| 0019 | [Search with Pagefind](0019-search-with-pagefind.md) | Proposed |
| 0020 | [Images next to content, and resizing them](0020-images-next-to-content.md) | Deferred |
| 0021 | [One good built-in theme instead of converting others](0021-one-built-in-theme.md) | Proposed |
| 0022 | [Build pages that are only an HTML template](0022-build-html-templates.md) | Proposed |
| 0023 | [RSS without Atom or the full content](0023-rss-only.md) | Rejected |
| 0024 | [Smaller ideas](0024-smaller-ideas.md) | Proposed and Deferred |
| 0025 | [Query content from Python and templates](0025-query-content.md) | Proposed |

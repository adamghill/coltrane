# 0007. One Django template engine for each site

Status: Accepted · 2026-12-25 ([`0c02627`](https://github.com/adamghill/coltrane/commit/0c02627), [#83](https://github.com/adamghill/coltrane/issues/83))

## Context
Sites that share a process can have templates with the same name. Overriding Django's `include`,
`extends` and `static` tags surprised people who expected Django's behavior. Replacing them with
`site_include` and `site_extends` meant that third-party templates and error pages still found the
wrong site's files.

## Decision
Each site has its own engine, which looks in the site's templates and then in the shared ones. Django's
own tags then work without changes. `SiteMiddleware` stores the current site, for code that asks for a
template without naming an engine.

## Consequences
- A site can't use another site's templates or template tags.
- Static files have nothing like engines, so `site_static` stays, and `static` is Django's own.
- Anything stored for a site has the site in its key. The view and data caches once didn't
  ([`a7d72b9`](https://github.com/adamghill/coltrane/commit/a7d72b9)), and one site could get another's page.
- A site without custom sites isn't turned into a multiple-site project with one site.

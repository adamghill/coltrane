# 0002. The same site can be live, static, or inside a Django project

Status: Accepted · 2022-01-03 ([`2400924`](https://github.com/adamghill/coltrane/commit/2400924), [`401b37d`](https://github.com/adamghill/coltrane/commit/401b37d))

## Decision
There are three ways to use the same content: a standalone site served by Django, static HTML built from
that site with `record`, and an app inside an existing Django project. The static build renders each page
through the same code as the live site, with a stand-in request.

## Consequences
- This is what sets Coltrane apart from other static site generators: a page can become dynamic later.
- A new feature should work both live and static. One that can't (e.g. a page that needs a query string)
  says so in its docs.
- Multiple sites are only for standalone sites, and `record` only builds the default one.

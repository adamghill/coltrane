# 0024. Smaller ideas

Status: Proposed and Deferred · 2026-12-30

Ideas that are too small for a record of their own. Move one to its own record if it turns out to have a
real choice in it.

| Idea | Status | Notes |
|---|---|---|
| Description, canonical URL, Open Graph and an RSS link in the built-in template | Proposed | With [0021](0021-one-built-in-theme.md) |
| Favicon ([#26](https://github.com/adamghill/coltrane/issues/26)) | Proposed | |
| `lastmod` in `sitemap.xml`, and a last updated date ([#38](https://github.com/adamghill/coltrane/issues/38)) | Proposed | A file's modified time is lost when deploying with git, so use frontmatter or the git history |
| Previous and next page | Proposed | After [0012](0012-content-index.md) |
| Related pages | Proposed | By shared tags, after [0015](0015-tags.md) |
| `coltrane check`, which finds broken links inside the site | Proposed | After [0012](0012-content-index.md) |
| `coltrane new articles/my-post` | Proposed | |
| A `justfile` from `coltrane create` ([#64](https://github.com/adamghill/coltrane/issues/64)) | Deferred | |
| One folder layout, `site/`, with optional folders for more sites | Deferred | Today it is `sites/`, `site/` or the base folder. Breaking, so 2.0 |
| Generate documentation sites ([#13](https://github.com/adamghill/coltrane/issues/13)) | Deferred | Sphinx already does this well |
| SVG sprites ([#59](https://github.com/adamghill/coltrane/issues/59)) | Deferred | An app could do this |
| Compile with mypyc ([#36](https://github.com/adamghill/coltrane/issues/36)) | Deferred | The repeated work in [0012](0012-content-index.md) costs more |

# Agent notes for coltrane

A minimal app framework for content sites, built on Django. This library follows
`../django-lib-conventions/docs/conventions.md`; `just audit ../coltrane` there reports drift.

## Layout

- `src/coltrane/__init__.py`: `initialize()` and `run()`, which set up Django for a standalone site.
- `config/`: `coltrane.toml`, the `COLTRANE` settings, sites, paths, caches and redirects.
- `renderer.py`, `retriever.py`: Markdown to HTML (with `dj-md`), and finding content and data files.
- `content_index.py`: each site's pages, kept in memory. Lists, the sitemap and RSS use it.
- `template_engines.py`: one Django template engine for each site.
- `manifest.py`, `management/commands/build.py`: the static site generator.
- `console.py`: the `coltrane` command.
- `example_*/`: example sites, which the `just serve*` recipes run.
- `docs/source/`: the Sphinx docs. `changelog.md` there includes the root `CHANGELOG.md`.

## Decisions

Read the titles in `docs/adr/README.md` before adding a feature, a setting or a dependency, and read the
records that apply. They include ideas that were rejected or deferred.

## Django internals

Re-check these for each Django release:

- `django.contrib.sitemaps.views._get_latest_lastmod` and `x_robots_tag`
- `BaseFinder._check_deprecated_find_param`
- `django.template.loader_tags.construct_relative_path`
- `django.template.base.Node` and `django.templatetags.static.StaticNode`
- `django.template.library.import_library` and `InvalidTemplateLibrary`
- `django.template.backends.django.DjangoTemplates` (`template_engines.py` subclasses it)
- `django.utils._os.safe_join`

## Commands

`just sync`, `just check` (before every commit), `just test-slow` (builds a static site, not part of
`check` or CI), `just matrix`, `just docs-build`.

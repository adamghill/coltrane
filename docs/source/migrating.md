# Migrating to 1.1

`coltrane` 1.1 renders `markdown` with [`dj-md`](https://github.com/adamghill/dj-md) instead of `mistune`. It is much faster and follows GitHub's `markdown`, but some syntax and HTML is different.

Python 3.11 and Django 5.2 are now the minimum versions.

## Version

Change the `coltrane` dependency in `pyproject.toml`. Projects made with `coltrane create` have `coltrane <= 1`, which stays on 0.40.0.

```toml
dependencies = [
    "coltrane >= 1.1.0, < 2",
]
```

There is no stable 1.0.0 release because `coltrane <= 1` allows it, so those projects would have been upgraded without a change to `pyproject.toml`. The first stable release is 1.1.0.

## Settings

Each setting now has [one place to go](configuration.md#where-settings-go).

For a standalone site, move `coltrane` settings from `.env` and `initialize()` to `coltrane.toml`, next to `app.py`.

```shell
# before: .env
COLTRANE_TITLE=My Awesome Site
COLTRANE_EXTRA_FILE_NAMES=robots.txt,sitemap.xml
```

```toml
# after: coltrane.toml
[coltrane]
title = "My Awesome Site"
extra_file_names = ["robots.txt", "sitemap.xml"]
```

- `COLTRANE_SITE_URL` and `COLTRANE_IS_SECURE` still work as environment variables. Any other setting in a `COLTRANE_*` environment variable is ignored and logs a warning.
- `initialize()` raises an error for `coltrane` settings, like `COLTRANE_TITLE` or `COLTRANE={"TITLE": ...}`. Other Django settings still work.
- `VIEW_CACHE` is `view_cache = { seconds = 900 }`.

Inside a Django project, keep using `COLTRANE` in `settings.py`. The same setting in both `COLTRANE` and `coltrane.toml` is an error.

Remove these because there is only one renderer and its features are always on:

- `MARKDOWN_RENDERER` and `MISTUNE_PLUGINS` in `COLTRANE` settings
- `COLTRANE_MARKDOWN_RENDERER` in `.env`
- `markdown_renderer` and `mistune_plugins` in `coltrane.toml`, which are now an error

## Static files

For a standalone site, use `site_static` for files in the site's `static` directory. `static` is now Django's own template tag, so it does not find them.

```html
<!-- before -->
<link href="{% static 'css/styles.css' %}" rel="stylesheet">

<!-- after -->
<link href="{% site_static 'css/styles.css' %}" rel="stylesheet">
```

Keep using `static` for files from installed apps, or inside an existing Django project.

## Compressing CSS and JavaScript

[`dj-cinch`](https://github.com/adamghill/dj-cinch) replaces `django-compressor`. The `compress` template tag and management command are the same.

- Use the `cinch` extra instead of `compressor`, e.g. `coltrane[cinch]`.
- Replace `COMPRESS_*` settings with `DJ_CINCH`. The old settings are ignored.

```python
# before
initialize(
    COMPRESS_FILTERS={
        "css": [
            "compressor.filters.css_default.CssAbsoluteFilter",
            "compressor.filters.cssmin.rCSSMinFilter",
        ],
        "js": ["compressor.filters.jsmin.rJSMinFilter"],
    },
)

# after
initialize(
    DJ_CINCH={
        "BACKENDS": {
            "css": {
                "FILTERS": [
                    "dj_cinch.filters.css_default.CssAbsoluteFilter",
                    "dj_cinch.filters.minify.CssFilter",
                ],
            },
            "js": {"FILTERS": ["dj_cinch.filters.minify.JsFilter"]},
        },
    },
)
```

Those filters are the default, so they only need to be set to change them. See [all of the differences](https://github.com/adamghill/dj-cinch/blob/main/docs/changes-from-django-compressor.md) and [how to use `django-compressor` plugins](https://github.com/adamghill/dj-cinch/blob/main/docs/django-compressor-plugins.md).

## Syntax to replace

These are no longer converted. The replacements are HTML, which can be used inside `markdown`.

| Before | After |
|---|---|
| `==highlight==` | `<mark>highlight</mark>` |
| `^^insert^^` | `<ins>insert</ins>` |
| `x^2^` | `x<sup>2</sup>` |
| `H~2~O` | `H<sub>2</sub>O` |
| `*[HTML]: Hyper Text Markup Language` | `<abbr title="Hyper Text Markup Language">HTML</abbr>` |

`~text~` with spaces around it is now strikethrough instead of subscript.

Admonitions need to be GitHub alerts. The types are `NOTE`, `TIP`, `IMPORTANT`, `WARNING`, and `CAUTION`.

`````markdown
<!-- before -->
```{note}
Remember this.
```

<!-- after -->
> [!NOTE]
> Remember this.
`````

This finds most of the old syntax:

```shell
grep -rnE '==[^= ]|\^\^|[a-zA-Z0-9]\^[^ ^]+\^|[a-zA-Z0-9]~[^ ~]+~|^\*\[|^`{3,}\{' content
```

## CSS to update

| | Before | After |
|---|---|---|
| Admonitions | `.admonition.note`, `.admonition-title` | `.markdown-alert.markdown-alert-note`, `.markdown-alert-title` |
| Footnote links | `.footnote-ref` | `.footnote-reference` |
| Footnotes | `.footnotes`, one list | `.footnote-definition`, one per footnote |
| Task lists | `.task-list-item`, `.task-list-item-checkbox` | No classes |
| Code without a language | `<code><pre>` | `<pre><code>` |

Highlighted code still uses `.codehilite`.

## Links to headings

- Raw HTML headings, like `<h2>Title</h2>`, don't get an `id` and are not in `toc`. Use `## Title`, or add an `id`.
- Repeated headings have unique ids, so the second `## Setup` is `#setup-1` instead of `#setup`.
- Headings without any letters or numbers, like `## 🎉`, have the id `section` instead of an empty id.

Set an id with `## Title {#my-id}`.

## Django template tags

- A line that only has template tags, like `{% if %}` or `{% include_md %}`, is not wrapped in a `<p>`.
- That line also ends the paragraph, list, or table before it. To loop over table rows, use an HTML `<table>`.
- Tags inside any code are displayed and never executed. `{% verbatim %}` can be removed.

## Python

`MistuneMarkdownRenderer` is now `MarkdownRenderer`.

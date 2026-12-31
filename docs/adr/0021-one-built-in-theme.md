# 0021. One good built-in theme instead of converting others

Status: Proposed · 2026-12-30 ([#11](https://github.com/adamghill/coltrane/issues/11), [#67](https://github.com/adamghill/coltrane/issues/67))

## Context
[#11](https://github.com/adamghill/coltrane/issues/11) asks for a default look, so that Markdown files look good without any templates. [#67](https://github.com/adamghill/coltrane/issues/67) started to
convert Hugo themes into Django templates.

## Decision
Improve the built-in template, and close [#67](https://github.com/adamghill/coltrane/issues/67). A theme that someone else makes is a Django app with
templates and static files, which already works.

The built-in one is for a blog or a small site: a header with the site's title and links, an article with
its title, date and table of contents, a list of articles, dark mode, and styles for highlighted code.

Its CSS is a copy of [simple.css](https://simplecss.org), a classless framework: it styles elements like `h1`
and `table`, because that is what Markdown makes. It replaces water.css. The `stylesheet` setting uses
something else instead, which is a file in the site's `static` folder or a URL:

```toml
[coltrane]
stylesheet = "css/my-styles.css"
```

A template tag returns the URL for the `<link>`, so the template doesn't need to know which one it is:

- **Not set:** the simple.css in the `coltrane` app, found like `static` does.
- **A path:** a file in the site's `static` folder, found like `site_static` does.
- **A URL**, which starts with `https://`, `http://` or `//`: used as it is.

Simple.css was chosen because it also styles the page's `header`, `nav`, `main` and `footer`, has dark mode,
and has CSS variables for colors and fonts, so a site can change those without a build step. It is one 15 KB
file with an MIT license.

## Considered options
- **Convert Hugo themes:** they are written in Go's template language and use Hugo's functions and page
  variables. Each theme needs more of Hugo to be copied, and that never ends.
- **Use Sphinx themes:** closer than Hugo, because they are Jinja templates, which Django can render. But they
  call Sphinx's functions, like `pathto()` and `toctree()`, and some include Python code that needs Sphinx to
  be running. They are also made for documentation, not for blogs.
- **Another classless framework**, like water.css, Marx or missing.css: they style the same HTML, so the choice
  matters less than the HTML around the content, which none of them have. `stylesheet` makes it easy to swap.
- **Build the theme with Tailwind:** Markdown has no classes to style, and every site would need Tailwind's
  build step to change anything. A theme app can still use Tailwind and include the CSS it built, and a site
  with its own templates can use Tailwind for them, with `stylesheet` set to the CSS it built.

## Consequences
- The CSS is served by the site, not by a CDN without a version. A comment at the top of the file has its
  version.
- Once it ships, the theme's look is frozen for 1.x, so updating Coltrane doesn't change how a site looks.
  That covers the template's HTML and simple.css. The only exception is a fix for something broken, which goes
  in the changelog. A site that wants a newer simple.css, or never wants it to change, sets `stylesheet` to its
  own copy or to a URL with a version.
- Sites that use the built-in template will look different after upgrading to the release that adds it. They
  can set `stylesheet` to water.css's URL to keep it.
- The built-in template can only use plain HTML elements, or a swapped stylesheet would miss parts of it.
  Styles for highlighted code are a separate file, so they stay when `stylesheet` changes.

## Open questions
- Whether each site in `[[sites]]` can have its own `stylesheet`, like `title`.

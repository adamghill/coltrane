# 0021. One good built-in theme instead of converting others

Status: Proposed · 2026-12-30 ([#11](https://github.com/adamghill/coltrane/issues/11), [#67](https://github.com/adamghill/coltrane/issues/67))

## Context
[#11](https://github.com/adamghill/coltrane/issues/11) asks for a default look, so that Markdown files look good without any templates. [#67](https://github.com/adamghill/coltrane/issues/67) started to
convert Hugo themes into Django templates.

## Decision
Improve the built-in template, and close [#67](https://github.com/adamghill/coltrane/issues/67). A theme that someone else makes is a Django app with
templates and static files, which already works.

The built-in one is for a blog or a small site: a header with the site's title and links, an article with
its title, date and table of contents, a list of articles, dark mode, and styles for highlighted code. It is
plain CSS that styles elements like `h1` and `table`, because that is what Markdown makes. Colors and fonts
are CSS variables, so a site can change them without a build step or new templates.

## Considered options
- **Convert Hugo themes:** they are written in Go's template language and use Hugo's functions and page
  variables. Each theme needs more of Hugo to be copied, and that never ends.
- **Use Sphinx themes:** closer than Hugo, because they are Jinja templates, which Django can render. But they
  call Sphinx's functions, like `pathto()` and `toctree()`, and some include Python code that needs Sphinx to
  be running. They are also made for documentation, not for blogs.
- **Build the theme with Tailwind:** Markdown has no classes to style, and every site would need Tailwind's
  build step to change anything. A theme app can still use Tailwind and include the CSS it built, and a site
  with its own templates can use Tailwind for them.

## Consequences
- The built-in template should stop loading its CSS from a CDN without a version.

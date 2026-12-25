# Configuration

`coltrane.toml` defines site architecture and configuration.

```{note}
In previous versions of `coltrane`, configuration was done through environment variables or a `.env` file. Now, `coltrane.toml` is used for non-sentsitive data and the `.env` file is only used for sensitive information.
```

## Example `coltrane.toml` file

```toml
[coltrane]
title = "My Awesome Site"
description = "A minimal app framework for content sites"
site_url = "https://example.com"
content_directory = "content"
data_directory = "data"
extra_file_names = ["robots.txt", "sitemap.xml"]
markdown_renderer = "mistune"
disable_wildcard_templates = false
data_json5 = false

[[sites]]
folder = ""
hosts = ["localhost:8000", "example.com"]
title = "My Site"
description = "Main site description"

[[redirects]]
from_url = "/old-url"
to_url = "/new-url"
permanent = true
```

## Keys

### coltrane

#### title

The title of the website. Used for page titles and RSS feed generation.

```toml
[coltrane]
title = "My Awesome Site"
```

#### description

The description of the website. Used for meta descriptions and RSS feed generation.

```toml
[coltrane]
description = "A minimal app framework for content sites"
```

#### site_url

The hosting domain's scheme and domain. Can be overridden by `COLTRANE_SITE_URL` environment variable.

```toml
[coltrane]
site_url = "https://example.com"
```

#### content_directory

The directory that should be used for markdown content. Relative to the base directory. Defaults to "content".

```toml
[coltrane]
content_directory = "content"
```

#### data_directory

The directory that should be used for data files. Relative to the base directory. Defaults to "data".

```toml
[coltrane]
data_directory = "data"
```

#### extra_file_names

Additional files to be processed and included in the static site build. Useful for files like `robots.txt` or `sitemap.xml`.

```toml
[coltrane]
extra_file_names = ["robots.txt", "sitemap.xml"]
```

#### markdown_renderer

The markdown renderer to use. Currently only supports "mistune". Defaults to "mistune".

```toml
[coltrane]
markdown_renderer = "mistune"
```

#### mistune_plugins

List of mistune plugins to enable when rendering markdown. Available plugins: "strikethrough", "footnotes", "table", "task_lists", "def_list", "abbr", "mark", "insert", "superscript", "subscript".

```toml
[coltrane]
mistune_plugins = ["table", "footnotes", "task_lists"]
```

#### disable_wildcard_templates

To prevent wildcard templates from being served, set this to `true`. Defaults to `false`.

```toml
[coltrane]
disable_wildcard_templates = false
```

#### data_json5

Whether data files should be parsed as [JSON5](https://json5.org). Requires installing the `json5` extras. Defaults to `false`.

```toml
[coltrane]
data_json5 = false
```

#### is_secure

Informs `coltrane` that it is served securely with SSL. Can be overridden by `COLTRANE_IS_SECURE` environment variable. Defaults to `false`.

```toml
[coltrane]
is_secure = false
```

### [[sites]] Section

Defines individual sites in a multi-site setup.

#### folder

The folder name for the site. Use empty string for the main site.

```toml
[[sites]]
folder = "blog"
```

#### hosts

List of hostnames and ports that serve this site.

```toml
[[sites]]
hosts = ["localhost:8080", "blog.example.com"]
```

#### title

Site-specific title. Overrides the global title if set.

```toml
[[sites]]
title = "Blog Site"
```

#### description

Site-specific description. Overrides the global description if set.

```toml
[[sites]]
description = "Blog description"
```

#### site_url

Site-specific URL. Overrides the global site URL if set.

```toml
[[sites]]
site_url = "https://blog.example.com"
```

#### redirects

Site-specific redirects. Overrides global redirects if set.

```toml
[[sites]]
redirects = [
  { from_url = "/old-post", to_url = "/new-post", permanent = true }
]
```

#### data

Site-specific data dictionary available in templates.

```toml
[[sites]]
data = { author = "John Doe", theme = "dark" }
```

### [[redirects]] Section

Global URL redirects that apply to all sites.

#### from_url

The source URL path to redirect from.

```toml
[[redirects]]
from_url = "/old-page"
```

#### to_url

The destination URL path to redirect to.

```toml
[[redirects]]
to_url = "/new-page"
```

#### permanent

Whether this is a permanent (301) or temporary (302) redirect. Defaults to `false`.

```toml
[[redirects]]
permanent = true
```

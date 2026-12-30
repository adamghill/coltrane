# Installation

```{note}
`uv` and `pip` examples are shown below, although most standard Python package managers can be used to install `coltrane`.
```

```{tab} uv
1. [Install `uv`](https://docs.astral.sh/uv/getting-started/installation/)
1. `mkdir new-site && cd new-site` to create a new folder
1. `uvx coltrane create` to create a new site, including a `pyproject.toml` with `coltrane` as a dependency
1. `uv run coltrane play` to install the dependencies into `.venv` and start the local development server
```

```{tab} pip
1. `mkdir new-site && cd new-site` to create a new folder
1. `python3 -m venv .venv` to create a Python virtual environment in `.venv`
1. `source .venv/bin/activate` to activate the Python virtual environment
1. `pip install "coltrane >= 1.1.0, < 2"` to install `coltrane` into the Python virtual environment
1. `coltrane create` to create a new site
1. `coltrane play` to start the local development server
```

```{note}
The rest of the documentation leaves out `uv run`, e.g. `coltrane play`. With `uv`, use `uv run coltrane play` or activate the virtual environment first.
```

```{tip}
`brew install watchman` on MacOS for a less resource-intensive local development server.
```

## Extras

`coltrane` has some additional functionality that will be enabled if extra packages are installed.

```{tab} uv
1. `uv add "coltrane[deploy,json5,cinch] >= 1.1.0, < 2"`
```

```{tab} pip
1. `pip install "coltrane[deploy,json5,cinch] >= 1.1.0, < 2"`
```

###  json5

Adds support for using [JSON5](https://json5.org) for [data](data.md) files. This allows trailing commas and comments in JSON, so it can be useful for making JSON a little more readable.

```
coltrane[json5]
```

### `cinch`

Adds support for using [`dj-cinch`](https://github.com/adamghill/dj-cinch) to combine and minify CSS and JavaScript in templates.

```
coltrane[cinch]
```

Use the `compress` templatetag like normal (no need to `load` it in the template). Use the `DJ_CINCH` setting in `initialize()` to change the [`dj-cinch` settings](https://github.com/adamghill/dj-cinch/blob/main/docs/settings.md).

```html
<head>
    {% compress css %}
    <link href="{% site_static 'css/styles.css' %}" rel="stylesheet" type="text/css">
    {% endcompress %}
</head>
```

```{warning}
Make sure to run `python app.py compress` after `collectstatic` when deploying the app so the compressed files get created as expected. See this [Dockerfile](https://github.com/adamghill/coltrane/blob/main/coltrane/default-files/Dockerfile) for an example.
```

### `deploy`

Adds support for deploying `coltrane` to a production server with `gunicorn` and `whitenoise` pre-configured. More details at [deployment.md](deployment).

```
coltrane[deploy]
```

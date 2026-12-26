# Django settings

When `coltrane` is an app inside an existing Django project, use a `COLTRANE` dictionary in the `settings.py` file.

```python
# settings.py
COLTRANE = {
    "TITLE": "My Awesome Site",
    "SITE_URL": "https://example.com",
    "EXTRA_FILE_NAMES": ["robots.txt"],
    "VIEW_CACHE": {"SECONDS": 60 * 15},
}
```

The keys are the same as the [`[coltrane]` section of `coltrane.toml`](configuration.md#coltrane), but in uppercase. For example, `content_directory` is `CONTENT_DIRECTORY`.

A setting can be in `COLTRANE` or `coltrane.toml`, but not both. See [where settings go](configuration.md#where-settings-go).

```{note}
Standalone sites use `coltrane.toml` instead. `initialize()` in `app.py` accepts any Django setting, like `LOGGING`, but it raises an error for a `coltrane` setting.
```

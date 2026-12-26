# Integration

## Linking

Django templates can link to `coltrane` markdown content with the `url` template tag and the slug of the markdown file.

```html
<!-- this will link to a route which renders the /content/about.md markdown file -->
<a href="{% url 'coltrane:content' 'about' %}">About</a>
```

## Sitemap

1. Add `"django.contrib.sitemaps",` to `INSTALLED_APPS` in the settings file
1. Make sure your `TEMPLATES` setting contains a `DjangoTemplates` backend whose `APP_DIRS` options is set to `True`.
1. Add the following to `urls.py`

```python
from django.contrib.sitemaps.views import sitemap
from coltrane.sitemaps import ContentSitemap

# Make sure that the protocol is https
ContentSitemap.protocol = "https"

sitemaps = {
    "content": ContentSitemap,
}

urlpatterns = [
    # other URL paths here
    path(
        "sitemap.xml",
        sitemap,
        {"sitemaps": sitemaps},
        name="django.contrib.sitemaps.views.sitemap",
    ),
    # other URL paths here
]
```

More details are in [the Django documentation for sitemaps](https://docs.djangoproject.com/en/stable/ref/contrib/sitemaps/#initialization).

## RSS

RSS requires an absolute URL so `coltrane` needs to know the domain for the site. The settings file needs to include something similar to the following.

```python
COLTRANE = {
    "SITE_URL": "https://example.com",
}
```

### URL Routing

1. Add the following to `urls.py`

```python
from django.urls import path
from coltrane.feeds import ContentFeed

urlpatterns = [
    path("rss.xml", ContentFeed()),
]
```

## Multiple sites

To serve [multiple sites](../custom-sites.md) from an existing Django project, put `coltrane.toml` and the folder for each site in `BASE_DIR`. Then, change the settings file.

```python
from coltrane.config.settings import get_config

MIDDLEWARE = [
    "coltrane.middleware.SiteMiddleware",
    # other middleware here
]

# This replaces the existing `TEMPLATES`
TEMPLATES = get_config(BASE_DIR).get_templates_settings()

for engine in TEMPLATES:
    # Add any other context processors that the project uses, e.g. for the Django admin
    engine["OPTIONS"]["context_processors"] += [
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]

STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
    "coltrane.finders.ColtraneSiteFinder",
]
```

- `SiteMiddleware` makes code that does not know about sites, like `django-unicorn` or Django's error views, use the current site's templates. Without it, they could use a template from another site. Put it first so that templates rendered by other middleware also use the current site.
- `TEMPLATES` needs a [template engine for each site](../custom-sites.md#templates). Shared templates go in `BASE_DIR / "templates"`.
- `ColtraneSiteFinder` finds the files for the `site_static` template tag.

A standalone site does not need any of this because `initialize()` does it automatically.

# Static Files

`Django` handles static files (e.g. CSS, JavaScript, and images) already which `coltrane` leverages as part of the [record command](cli.md#record). The [`collectstatic` management command](https://docs.djangoproject.com/en/stable/ref/contrib/staticfiles/#collectstatic) is used to copy all static files to the `output/static` directory.

## Referring to static assets

Instead of hardcoding the URL path to static assets, use the [`site_static` template tag](template-tags.md#site_static) in either `markdown` or HTML templates. The path is relative to the site's `static` directory.

```{note}
Django's `static` template tag does not look in the site's `static` directory. Use it for static files from installed apps, or when `coltrane` is inside an existing Django project.
```

The hash in the file names below lets browsers cache static files for a long time. It is added by [`whitenoise`](deployment.md#whitenoise), which the `deploy` extra installs.

**`content/index.md`**

```markdown
![music note]({% site_static 'images/music-note.svg' %})
```

**Generated `index.html`**

```html
<img src="/static/static/images/music-note.abcd1234.svg" />
```

**`templates/custom/custom-template.html`**

```html
<link rel="stylesheet" href="{% site_static 'css/styles.css' %}" />
```

**Generated HTML**

```html
<link rel="stylesheet" href="/static/static/css/styles.wxyz6789.css" />
```

With [custom sites](custom-sites.md), the URL includes the site's folder, e.g. `/static/site-1/static/css/styles.wxyz6789.css`.

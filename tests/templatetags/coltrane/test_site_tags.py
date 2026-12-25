from pathlib import Path

import pytest
from django.template import engines
from django.test import RequestFactory

from coltrane.config.settings import get_config, reset_config_cache


@pytest.fixture(params=[".", "absolute"])
def render(request, settings, tmp_path: Path, monkeypatch):
    """Render a template in a custom site, with the base directory as either `.` or an absolute path."""

    monkeypatch.chdir(tmp_path)
    base_dir = Path(".") if request.param == "." else tmp_path

    (tmp_path / "coltrane.toml").write_text('[[sites]]\nfolder = "site1"\nhosts = ["testserver"]\n')
    templates = tmp_path / "site1" / "templates"
    (templates / "partials").mkdir(parents=True)

    settings.BASE_DIR = base_dir
    settings.TEMPLATES = [
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "DIRS": [base_dir],
            "OPTIONS": {
                "builtins": ["coltrane.templatetags.coltrane_tags"],
                "context_processors": ["django.template.context_processors.request"],
            },
        }
    ]
    reset_config_cache()
    get_config(base_dir=base_dir)

    def _render(**files):
        for name, content in files.items():
            (templates / f"{name.replace('__', '/')}.html").write_text(content)

        template = engines["django"].get_template("site1/templates/index.html")

        return template.render({}, RequestFactory().get("/")).strip()

    yield _render

    reset_config_cache()


def test_site_include(render):
    assert render(index='{% site_include "a.html" %}', a="included") == "included"


def test_site_include_nested(render):
    actual = render(
        index='{% site_include "partials/a.html" %}',
        partials__a='a {% site_include "partials/b.html" %}',
        partials__b="b",
    )

    assert actual == "a b"


def test_site_extends(render):
    actual = render(
        index='{% site_extends "base.html" %}{% block content %}index{% endblock %}',
        base='{% block content %}{% endblock %} {% site_include "a.html" %}',
        a="included",
    )

    assert actual == "index included"

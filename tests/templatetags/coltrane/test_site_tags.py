import pytest
from django.template import engines
from django.test import RequestFactory

from coltrane.exceptions import MissingSiteError
from coltrane.template_engines import use_site


def _render(template_code, request=None):
    return (
        engines["django"]
        .from_string("{% load coltrane_tags %}" + template_code)
        .render({}, request)
    )


def test_site_static():
    assert _render("{% site_static 'a.css' %}", RequestFactory().get("/")).endswith("static/a.css")


def test_site_static_without_request():
    """There is only one site, so it does not need a request."""

    assert _render("{% site_static 'a.css' %}").endswith("static/a.css")


def test_site_static_without_request_two_sites(two_sites):
    with pytest.raises(MissingSiteError, match=r"a\.css"):
        _render("{% site_static 'a.css' %}")


def test_site_static_uses_current_site(two_sites):
    with use_site(two_sites["b"]):
        assert _render("{% site_static 'a.css' %}").endswith("b/static/a.css")


def test_site_static_in_include_only(two_sites):
    """`only` removes the request from the context."""

    (two_sites.base_dir / "templates/_css.html").write_text("{% site_static 'a.css' %}")

    with use_site(two_sites["b"]):
        actual = _render(
            "{% include '_css.html' only %}", RequestFactory().get("/", headers={"host": "b.com"})
        )

    assert actual.endswith("b/static/a.css")

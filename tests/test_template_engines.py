"""Two sites which use the same template names."""

import pytest
from django.core.cache import cache
from django.core.management import call_command
from django.http import HttpResponse
from django.template import TemplateDoesNotExist, engines
from django.template.loader import get_template, render_to_string
from django.test import RequestFactory
from django.urls import path

from coltrane import urls
from coltrane.template_engines import use_site

urlpatterns = [
    # How `django-unicorn` renders a component: without the name of an engine
    path("third-party", lambda request: HttpResponse(render_to_string("page.html", {}, request))),
    path(
        "from-string",
        lambda _: HttpResponse(
            engines["django"].from_string("{% include '_part.html' %}").render()
        ),
    ),
    *urls.urlpatterns,
]


@pytest.fixture
def sites(two_sites, settings):
    settings.ROOT_URLCONF = "tests.test_template_engines"
    settings.ALLOWED_HOSTS = ["*"]
    settings.MIDDLEWARE = ["coltrane.middleware.SiteMiddleware"]

    return two_sites


@pytest.fixture
def get(sites, client):
    def _get(host, url, status_code=200):
        response = client.get(url, headers={"host": f"{host}.com"})
        assert response.status_code == status_code

        return response.content.decode().strip()

    return _get


@pytest.mark.parametrize("site", ["a", "b"])
def test_include_and_extends(get, site):
    assert get(site, "/page") == f"{site} base: page [{site} part] [shared]"


@pytest.mark.parametrize("site", ["a", "b"])
def test_without_middleware(get, settings, site):
    settings.MIDDLEWARE = []

    assert get(site, "/page") == f"{site} base: page [{site} part] [shared]"


@pytest.mark.parametrize("site", ["a", "b"])
def test_markdown(get, sites, site):
    content = (
        "---\ntemplate: md.html\n---\n{% include '_part.html' %}\n\n{% include_md '_note.md' %}"
    )
    (sites.base_dir / site / "content/post.md").write_text(content)

    actual = get(site, "/post")

    assert actual.startswith(f"{site} md:")
    assert f"[{site} part]" in actual
    assert f"<strong>{site}</strong> [{site} part]" in actual


@pytest.mark.parametrize("site", ["a", "b"])
def test_lookup_without_engine_name(get, site):
    assert get(site, "/third-party") == f"{site} base: page [{site} part] [shared]"
    assert get(site, "/from-string") == f"[{site} part]"


@pytest.mark.parametrize("site", ["a", "b"])
def test_404_template(get, site):
    assert get(site, "/missing/page", status_code=404) == f"{site} 404"


def test_template_from_other_site_is_not_found(get, sites):
    (sites.base_dir / "a/templates/only-a.html").write_text("only a")

    assert get("a", "/only-a") == "only a"
    get("b", "/only-a", status_code=404)
    get("b", "/a/templates/only-a", status_code=404)

    with use_site(sites["b"]), pytest.raises(TemplateDoesNotExist):
        get_template("only-a.html")


def test_unknown_host_uses_first_site(get):
    assert get("unknown", "/page").startswith("a base")


def test_template_tags_are_per_site(sites, monkeypatch, settings):
    monkeypatch.syspath_prepend(sites.base_dir)

    for site in ["a", "b"]:
        directory = sites.base_dir / site / "templatetags"
        directory.mkdir()
        (directory / "tags_for_site.py").write_text(
            "from django import template\nregister = template.Library()\n"
            f"@register.simple_tag\ndef who():\n    return '{site} tag'\n"
        )

    settings.TEMPLATES = sites.config.get_templates_settings()

    assert engines["a"].from_string("{% who %}").render() == "a tag"
    assert engines["b"].from_string("{% who %}").render() == "b tag"


def test_build_uses_first_site(sites, settings, tmp_path, monkeypatch):
    monkeypatch.setattr("coltrane.management.commands.build.is_dj_cinch_installed", lambda: False)
    settings.COLTRANE = {
        "SITE_URL": "http://a.com",
        "OUTPUT": {"DIRECTORY": str(tmp_path / "output")},
    }
    settings.STATIC_ROOT = tmp_path / "output/static"
    settings.INSTALLED_APPS = [*settings.INSTALLED_APPS, "django.contrib.staticfiles"]
    settings.STATIC_URL = "static/"
    (sites.base_dir / "a/content/post.md").write_text(
        "---\ntemplate: md.html\n---\n{% include '_part.html' %}"
    )

    call_command("build", force=True, threads=1)

    assert (tmp_path / "output/post/index.html").read_text().startswith("a md:")


@pytest.fixture
def memory_cache(settings):
    # Unlike the dummy cache, this pickles the values
    settings.CACHES = {
        "default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "sites"}
    }
    cache.clear()
    yield
    cache.clear()


@pytest.mark.parametrize("setting", ["VIEW_CACHE", "DATA_CACHE"])
def test_cache_is_per_site(get, sites, settings, memory_cache, setting):
    settings.COLTRANE = {setting: {"SECONDS": 900}}

    for site in ["a", "b"]:
        (sites.base_dir / site / "data").mkdir()
        (sites.base_dir / site / "data/who.json").write_text(f'{{"name": "{site}"}}')
        (sites.base_dir / site / "templates/who.html").write_text(
            "{{ data.who.name }} {{ request.GET.q }}"
        )
        (sites.base_dir / site / "content/post.md").write_text(
            "---\ntemplate: md.html\n---\n{{ data.who.name }}"
        )

    # The second time is from the cache
    for query in ["1", "2"]:
        for site in ["a", "b"]:
            assert get(site, f"/who?q={query}") == f"{site} {query}"
            assert get(site, "/post") == f"{site} md: <p>{site}</p>"


@pytest.mark.parametrize(
    ("hosts_a", "hosts_b", "host", "expected"),
    [
        (["*"], ["b.com"], "b.com", "b"),
        (["*"], ["b.com"], "B.com", "b"),
        (["*"], ["b.com"], "unknown.com", "a"),
        (["a.com"], ["*"], "a.com", "a"),
        (["a.com"], ["*"], "unknown.com", "b"),
        (["a.com"], ["b.com", "*"], "unknown.com", "b"),
        (["a.com"], ["b.com"], "unknown.com", "a"),
    ],
)
def test_get_site(sites, hosts_a, hosts_b, host, expected):
    sites["a"].hosts = hosts_a
    sites["b"].hosts = hosts_b

    assert (
        sites.config.get_site(RequestFactory().get("/", headers={"host": host})).folder == expected
    )


def test_get_site_without_host(sites):
    sites["b"].hosts = ["*"]

    assert sites.config.get_site(RequestFactory().get("/")).folder == "b"

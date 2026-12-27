import pytest
from django.core.management import CommandError
from django.template import engines
from django.template.loader import get_template

from coltrane.compress import compress
from coltrane.exceptions import MissingSiteError
from coltrane.template_engines import use_site

BLOCK = "{% load compress %}{% compress css %}<link rel='stylesheet' href='{% site_static 'a.css' %}'>{% endcompress %}"


@pytest.fixture
def sites(two_sites, settings, tmp_path):
    from dj_cinch.cache import flush_offline_manifest

    settings.INSTALLED_APPS = [*settings.INSTALLED_APPS, "django.contrib.staticfiles", "dj_cinch"]
    settings.STATIC_URL = "/static/"
    settings.STATIC_ROOT = tmp_path / "static"
    settings.STATICFILES_FINDERS = [
        "coltrane.finders.ColtraneSiteFinder",
        "dj_cinch.finders.CompressorFinder",
    ]
    settings.DJ_CINCH = {"ENABLED": True, "OFFLINE": True}
    # Load the engines again, with the template tags of the new apps
    settings.TEMPLATES = two_sites.config.get_templates_settings()

    for site in ["a", "b"]:
        # Where `collectstatic` puts the file
        (settings.STATIC_ROOT / site / "static").mkdir(parents=True)
        (settings.STATIC_ROOT / site / "static/a.css").write_text(f".{site} {{ color: red }}")

    flush_offline_manifest()
    yield two_sites
    flush_offline_manifest()


def _get_css(sites, settings, folder, template_name):
    """Render the template like a request for the site and get the CSS that it links to."""

    with use_site(sites[folder]):
        html = get_template(template_name).render()

    path = html.split('href="/static/')[1].split('"')[0]

    return (settings.STATIC_ROOT / path).read_text()


def test_same_template_name(sites, settings):
    for site in ["a", "b"]:
        (sites.base_dir / site / "templates/css.html").write_text(BLOCK)

    assert compress().startswith("Compressed 2 block(s)")

    for site in ["a", "b"]:
        assert f".{site} " in _get_css(sites, settings, site, "css.html")


def test_shared_template(sites, settings):
    (sites.base_dir / "templates/css.html").write_text(BLOCK)

    assert compress().startswith("Compressed 2 block(s)")

    for site in ["a", "b"]:
        assert f".{site} " in _get_css(sites, settings, site, "css.html")


def test_no_blocks(sites):
    assert compress() == "No compress blocks found"


def test_command_line_options(sites, capsys):
    (sites.base_dir / "a/templates/css.html").write_text(BLOCK)
    (sites.base_dir / "a/templates/css.txt").write_text(BLOCK.replace("css %}<", "css inline %}<"))

    assert compress(["app.py", "compress"]).startswith("Compressed 1 block(s)")
    assert compress(["app.py", "compress", "-e", "html,txt"]).startswith("Compressed 2 block(s)")

    with pytest.raises(SystemExit):
        compress(["app.py", "compress", "--processes", "-1"])

    assert "The number of processes must be at least 1" in capsys.readouterr().err


def test_error_in_block(sites):
    (sites.base_dir / "a/templates/css.html").write_text(BLOCK.replace("a.css", "missing.css"))

    with pytest.raises(CommandError, match=r"missing\.css"):
        compress()


def test_site_static_without_site(sites):
    template = engines["django"].from_string("{% site_static 'a.css' %}")

    with pytest.raises(MissingSiteError, match=r"a\.css"):
        template.render()

    assert (
        engines["b"].from_string("{% site_static 'a.css' %}").render() == "/static/b/static/a.css"
    )

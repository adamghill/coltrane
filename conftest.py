from copy import deepcopy
from pathlib import Path

import django
import pytest
from django.conf import settings


def get_coltrane_settings():
    return {"SITE_URL": "http://localhost"}


# The last one, and `coltrane` is only imported inside of functions: typeguard can't check modules
# that are imported before it starts
@pytest.hookimpl(trylast=True)
def pytest_configure():
    from coltrane.config.coltrane import Config

    base_dir = Path(".")
    config = Config(base_dir=base_dir)

    templates = deepcopy(config.get_templates_settings())

    settings.configure(
        BASE_DIR=base_dir,
        SECRET_KEY="this-is-a-secret",
        TEMPLATES=templates,
        ROOT_URLCONF="coltrane.urls",
        INSTALLED_APPS=[
            "django.contrib.sitemaps",
            "django_fastdev.apps.FastDevConfig",
            "coltrane",
        ],
        CACHES={
            "default": {
                "BACKEND": "django.core.cache.backends.dummy.DummyCache",
            }
        },
        STATIC_ROOT=base_dir / "output" / "static",
        SETTINGS_MODULE="coltrane",
        COLTRANE=get_coltrane_settings(),
    )
    django.setup()


@pytest.fixture(autouse=True)
def reset_settings(settings):
    from coltrane.config.settings import reset_config_cache

    # Set the settings
    settings.COLTRANE = get_coltrane_settings()
    reset_config_cache()


class Sites:
    def __init__(self, config):
        self.config = config
        self.base_dir = config.base_dir

    def __getitem__(self, folder):
        return next(site for site in self.config.sites if site.folder == folder)


@pytest.fixture
def two_sites(settings, tmp_path):
    """Sites `a` and `b`, which have different templates with the same names."""

    from coltrane.config.settings import get_config

    base_dir = tmp_path / "project"
    toml = "".join(f'[[sites]]\nfolder = "{site}"\nhosts = ["{site}.com"]\n' for site in ["a", "b"])

    files = {
        "coltrane.toml": toml,
        "templates/_shared.html": "[shared]",
        "templates/_part.html": "[shared part]",
    }

    for site in ["a", "b"]:
        files |= {
            f"{site}/content/index.md": f"# {site}",
            f"{site}/templates/_part.html": f"[{site} part]",
            f"{site}/templates/_note.md": f"**{site}** {{% include '_part.html' %}}",
            f"{site}/templates/base.html": f"{site} base: {{% block content %}}{{% endblock %}}",
            f"{site}/templates/md.html": f"{site} md: {{{{ content }}}}",
            f"{site}/templates/404.html": f"{site} 404",
            f"{site}/templates/page.html": (
                "{% extends 'base.html' %}{% block content %}page {% include '_part.html' %} "
                "{% include '_shared.html' %}{% endblock %}"
            ),
        }

    for name, text in files.items():
        path = base_dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    settings.BASE_DIR = base_dir
    config = get_config(base_dir=base_dir)
    settings.TEMPLATES = config.get_templates_settings()

    return Sites(config)

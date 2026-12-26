import pytest

from coltrane.config.cache import DataCache, ViewCache
from coltrane.config.settings import get_setting, get_template_settings, reset_config_cache
from coltrane.exceptions import ColtraneSettingError


@pytest.fixture
def write_toml(settings, tmp_path):
    settings.BASE_DIR = tmp_path
    settings.COLTRANE = {}

    def _write_toml(text: str):
        (tmp_path / "coltrane.toml").write_text(f"[coltrane]\n{text}\n")
        reset_config_cache()

    yield _write_toml

    reset_config_cache()


def test_default(write_toml):
    write_toml("")

    assert get_setting("CONTENT_DIRECTORY") == "content"


def test_toml(write_toml):
    write_toml('title = "toml"')

    assert get_setting("TITLE") == "toml"


def test_django(settings, write_toml):
    write_toml('title = "toml"')
    settings.COLTRANE = {"DESCRIPTION": "django"}

    assert get_setting("TITLE") == "toml"
    assert get_setting("DESCRIPTION") == "django"


def test_django_and_toml(settings, write_toml):
    write_toml('title = "toml"')
    settings.COLTRANE = {"TITLE": "django"}

    with pytest.raises(ColtraneSettingError, match="`title` is in both"):
        get_setting("TITLE")


def test_django_and_toml_with_the_default_value(settings, write_toml):
    write_toml("data_json5 = false")
    settings.COLTRANE = {"DATA_JSON5": True}

    with pytest.raises(ColtraneSettingError):
        get_setting("DATA_JSON5")


def test_env_overrides_toml(monkeypatch, write_toml):
    monkeypatch.setenv("COLTRANE_SITE_URL", "https://env.example.com")
    write_toml('site_url = "https://toml.example.com"')

    assert get_setting("SITE_URL") == "https://env.example.com"


def test_env_overrides_django(monkeypatch, settings, write_toml):
    monkeypatch.setenv("COLTRANE_IS_SECURE", "False")
    write_toml("")
    settings.COLTRANE = {"IS_SECURE": True}

    assert get_setting("IS_SECURE") is False


def test_empty_env_is_ignored(monkeypatch, write_toml):
    monkeypatch.setenv("COLTRANE_SITE_URL", "")
    write_toml('site_url = "https://toml.example.com"')

    assert get_setting("SITE_URL") == "https://toml.example.com"


@pytest.mark.parametrize("cache_class, name", [(ViewCache, "view_cache"), (DataCache, "data_cache")])
def test_cache(write_toml, cache_class, name):
    write_toml(f"{name} = {{ seconds = 15 }}")

    cache = cache_class()

    assert cache.is_enabled
    assert cache.seconds == 15


def test_template_settings(settings, write_toml):
    write_toml('title = "toml"')
    settings.COLTRANE = {"DATA_JSON5": True, "OUTPUT": {"PATH": "test"}}

    actual = get_template_settings()

    assert actual["TITLE"] == "toml"
    assert actual["DATA_JSON5"] is True
    assert actual["OUTPUT"] == {"PATH": "test"}
    assert actual["DESCRIPTION"] == ""


def test_standalone_site_uses_toml(tmp_path):
    """`initialize()` used to add defaults to `COLTRANE` that hid the values in `coltrane.toml`."""

    import subprocess
    import sys

    (tmp_path / "coltrane.toml").write_text('[coltrane]\ntitle = "toml"\ndata_json5 = true\n')
    code = """
from coltrane import initialize
initialize(SECRET_KEY="test")
from coltrane.config.settings import get_data_json_5, get_title
print(get_title(), get_data_json_5())
"""
    result = subprocess.run(  # noqa: S603
        [sys.executable, "-c", code], cwd=tmp_path, capture_output=True, text=True, check=False
    )

    assert result.stdout.strip() == "toml True", result.stderr

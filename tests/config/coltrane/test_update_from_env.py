import pytest

from coltrane.config.coltrane import Coltrane, Config


@pytest.mark.parametrize("value, expected", [("True", True), ("true", True), ("False", False)])
def test_is_secure(monkeypatch, value, expected):
    monkeypatch.setenv("COLTRANE_IS_SECURE", value)

    config = Config(coltrane=Coltrane(is_secure=not expected))

    assert config.coltrane.is_secure is expected


def test_site_url(monkeypatch):
    monkeypatch.setenv("COLTRANE_SITE_URL", "https://env.example.com")

    config = Config(coltrane=Coltrane(site_url="https://toml.example.com"))

    assert config.coltrane.site_url == "https://env.example.com"


def test_other_settings_are_ignored(monkeypatch, caplog):
    monkeypatch.setenv("COLTRANE_TITLE", "env")

    config = Config(coltrane=Coltrane(title="toml"))

    assert config.coltrane.title == "toml"
    assert "COLTRANE_TITLE is ignored" in caplog.text

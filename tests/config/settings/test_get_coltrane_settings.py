from pathlib import Path

import pytest

from coltrane.config.settings import (
    DEFAULT_COLTRANE_SETTINGS,
    get_coltrane_settings,
    get_content_directory,
    get_data_directory,
    get_data_json_5,
    get_description,
    get_extra_file_names,
    get_is_secure,
    get_markdown_renderer,
    get_site_url,
    get_title,
)


class TestSettings:
    def test_get_coltrane_settings_none(self, settings):
        settings.COLTRANE = {}
        assert get_coltrane_settings() == {}

    def test_get_coltrane_settings_default(self, settings):
        del settings.COLTRANE
        assert get_coltrane_settings() == DEFAULT_COLTRANE_SETTINGS

    def test_get_coltrane_settings_invalid_type(self, settings):
        settings.COLTRANE = "str"

        with pytest.raises(TypeError):
            get_coltrane_settings()

    def test_get_site_url(self, settings):
        settings.COLTRANE = {"SITE_URL": "http://test-site.com"}
        assert get_site_url() == "http://test-site.com"

    def test_get_title(self, settings):
        settings.COLTRANE = {"TITLE": "test-title"}
        assert get_title() == "test-title"

    def test_get_description(self, settings):
        settings.COLTRANE = {"DESCRIPTION": "test description"}
        assert get_description() == "test description"

    def test_get_data_directory(self, settings):
        settings.COLTRANE = {"DATA_DIRECTORY": "test-data-directory"}
        assert get_data_directory() == "test-data-directory"

    def test_data_directory_default(self):
        assert get_data_directory() == "data"

    def test_content_directory(self, settings):
        settings.COLTRANE = {"CONTENT_DIRECTORY": "test-content-directory"}
        assert get_content_directory() == "test-content-directory"

    def test_content_directory_default(self):
        assert get_content_directory() == "content"

    def test_get_markdown_renderer(self, settings):
        assert get_markdown_renderer() == "mistune"

        settings.COLTRANE = {"MARKDOWN_RENDERER": "invalid-markdown-renderer"}

        with pytest.raises(AssertionError):
            get_markdown_renderer()

    def test_get_extra_file_names(self, settings):
        settings.COLTRANE = {"EXTRA_FILE_NAMES": ["robots.txt"]}
        assert get_extra_file_names() == ["robots.txt"]

    def test_get_data_json_5(self, settings):
        assert get_data_json_5() is False

        settings.COLTRANE = {"DATA_JSON5": True}
        assert get_data_json_5() is True

    def test_get_is_secure(self, settings, tmp_path: Path):
        assert get_is_secure() is False

        settings.COLTRANE = {"IS_SECURE": True}

        assert get_is_secure() is True


class TestConfig:
    def _write_text(self, tmp_path, text: str):
        (tmp_path / "coltrane.toml").write_text(f"""
[coltrane]
{text}
""")

    def test_get_site_url(self, settings, tmp_path: Path):
        settings.BASE_DIR = tmp_path
        settings.COLTRANE = {}

        self._write_text(
            tmp_path,
            'site_url = "http://test-site.com"',
        )

        assert get_site_url() == "http://test-site.com"

    def test_get_title(self, settings, tmp_path: Path):
        settings.BASE_DIR = tmp_path
        settings.COLTRANE = {}

        self._write_text(tmp_path, 'title = "test-title2"')

        assert get_title() == "test-title2"

    def test_get_description(self, settings, tmp_path: Path):
        settings.BASE_DIR = tmp_path
        settings.COLTRANE = {}

        self._write_text(tmp_path, 'description = "test description2"')

        assert get_description() == "test description2"

    def test_get_data_json_5(self, settings, tmp_path: Path):
        settings.BASE_DIR = tmp_path
        settings.COLTRANE = {}

        self._write_text(tmp_path, "data_json5 = true")

        assert get_data_json_5() is True

    def test_get_is_secure(self, settings, tmp_path: Path):
        settings.BASE_DIR = tmp_path
        settings.COLTRANE = {}

        self._write_text(tmp_path, "is_secure = true")

        assert get_is_secure() is True

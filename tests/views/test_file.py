import importlib
from pathlib import Path

import pytest
from django.test import override_settings

from coltrane.config.settings import reset_config_cache


class TestSettings:
    def test_file_with_extra_file_names_setting(self, client, settings, tmp_path: Path):
        settings.BASE_DIR = tmp_path
        settings.DEBUG = False
        settings.COLTRANE["EXTRA_FILE_NAMES"] = [
            "robots.txt",
        ]

        (tmp_path / "content").mkdir()
        (tmp_path / "content" / "robots.txt").write_text("# allow all")

        # Import module and reload it to get the right routes
        from coltrane import urls

        importlib.reload(urls)

        with override_settings(ROOT_URLCONF=urls):
            response = client.get("/robots.txt")

        assert response.status_code == 200

    def test_file_not_exists(self, client, settings, tmp_path: Path):
        settings.BASE_DIR = tmp_path
        settings.DEBUG = True
        settings.COLTRANE["EXTRA_FILE_NAMES"] = ["robots.txt"]

        # Import module and reload it to get the right routes
        from coltrane import urls

        importlib.reload(urls)

        with override_settings(ROOT_URLCONF=urls):
            response = client.get("/robots.txt")

        assert response.status_code == 404

        # This will be robots.txt because the views.file route includes the
        # whole file name in the exception
        assert "robots.txt cannot be found" in response.content.decode()

    @pytest.mark.urls("coltrane.urls")
    def test_route_not_exists(self, client, settings, tmp_path: Path):
        settings.BASE_DIR = tmp_path
        settings.DEBUG = True
        settings.COLTRANE["EXTRA_FILE_NAMES"] = [
            "robots.txt",
        ]

        # Import module and reload it to get the right routes
        from coltrane import urls

        importlib.reload(urls)

        with override_settings(ROOT_URLCONF=urls):
            response = client.get("/robots1.txt")

        assert response.status_code == 404

        # This will be robots1 and not robots1.txt because the catch-all route for markdown
        # content only includes the "slug"
        assert "robots1 cannot be found" in response.content.decode()


class TestConfig:
    def test_file_with_extra_file_names_config(self, client, settings, tmp_path: Path):
        settings.BASE_DIR = tmp_path
        settings.DEBUG = False

        (tmp_path / "coltrane.toml").write_text("""
[coltrane]
extra_file_names = ['robots.txt']
""")

        (tmp_path / "content").mkdir()
        (tmp_path / "content" / "robots.txt").write_text("# allow all")

        # Import module and reload it to get the right routes
        from coltrane import urls

        importlib.reload(urls)
        reset_config_cache()

        with override_settings(ROOT_URLCONF=urls):
            response = client.get("/robots.txt")

        assert response.status_code == 200

    def test_file_not_exists_config(self, client, settings, tmp_path: Path):
        settings.BASE_DIR = tmp_path
        settings.DEBUG = True

        (tmp_path / "coltrane.toml").write_text("""
[coltrane]
extra_file_names = ['robots.txt']
""")

        # Import module and reload it to get the right routes
        from coltrane import urls

        importlib.reload(urls)
        reset_config_cache()

        with override_settings(ROOT_URLCONF=urls):
            response = client.get("/robots.txt")

        assert response.status_code == 404

        # This will be robots.txt because the views.file route includes the
        # whole file name in the exception
        assert "robots.txt cannot be found" in response.content.decode()

    @pytest.mark.urls("coltrane.urls")
    def test_route_not_exists_config(self, client, settings, tmp_path: Path):
        settings.BASE_DIR = tmp_path
        settings.DEBUG = True

        (tmp_path / "coltrane.toml").write_text("""
[coltrane]
extra_file_names = ['robots.txt']
""")

        (tmp_path / "content").mkdir()
        (tmp_path / "content" / "robots.txt").write_text("# allow all")

        # Import module and reload it to get the right routes
        from coltrane import urls

        importlib.reload(urls)
        reset_config_cache()

        with override_settings(ROOT_URLCONF=urls):
            response = client.get("/robots1.txt")

        assert response.status_code == 404

        # This will be robots1 and not robots1.txt because the catch-all route for markdown
        # content only includes the "slug"
        assert "robots1 cannot be found" in response.content.decode()

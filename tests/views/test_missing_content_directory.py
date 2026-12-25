import pytest


@pytest.mark.parametrize("url", ["/sitemap.xml", "/rss.xml"])
def test_missing_content_directory(client, settings, tmp_path, url):
    """A site with only templates doesn't need a `content` directory."""

    settings.BASE_DIR = tmp_path

    response = client.get(url)

    assert response.status_code == 200

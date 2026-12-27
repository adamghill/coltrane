from coltrane.config.coltrane import Config, Site
from coltrane.config.settings import get_config


def test_default():
    assert Config().has_custom_sites is False


def test_site_with_folder():
    config = Config(sites=[Site(folder="site1", hosts=["*"])])

    assert config.has_custom_sites is True
    assert config.sites[0].is_custom is True


def test_project_inside_sites_directory(tmp_path):
    base_dir = tmp_path / "sites" / "project" / "site"
    base_dir.mkdir(parents=True)
    (base_dir / "coltrane.toml").write_text('[coltrane]\ntitle = "test"\n')

    config = get_config(base_dir=base_dir)

    assert config.coltrane.title == "test"
    assert config.has_custom_sites is False

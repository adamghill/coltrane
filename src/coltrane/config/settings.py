from os import getenv
from pathlib import Path

import msgspec
from django.conf import settings

from coltrane.config.coltrane import Config
from coltrane.exceptions import ColtraneConfigParseError

# List of available `mistune` plugins: https://mistune.lepture.com/en/latest/plugins.html
DEFAULT_MISTUNE_PLUGINS = [
    "strikethrough",
    "footnotes",
    "table",
    "task_lists",
    "def_list",
    "abbr",
    "mark",
    "insert",
    "superscript",
    "subscript",
]

# Used to look at environment variables to merge into settings
DEFAULT_COLTRANE_SETTINGS = {
    "TITLE": "",
    "DESCRIPTION": "",
    "SITE_URL": "",
    "MARKDOWN_RENDERER": "mistune",
    "MISTUNE_PLUGINS": DEFAULT_MISTUNE_PLUGINS,
    "EXTRA_FILE_NAMES": [],
    "CONTENT_DIRECTORY": "content",
    "DATA_DIRECTORY": "data",
    "DISABLE_WILDCARD_TEMPLATES": False,
    "IS_SECURE": False,
    "DATA_JSON5": False,
}


def get_coltrane_settings() -> dict:
    """
    Get the `COLTRANE` settings from the settings file.
    """

    if hasattr(settings, "COLTRANE"):
        if not isinstance(settings.COLTRANE, dict):
            raise TypeError("COLTRANE settings should be a dictionary")

        return settings.COLTRANE

    return DEFAULT_COLTRANE_SETTINGS


def get_markdown_renderer() -> str:
    """
    Get the markdown renderer. Defaults to "mistune".
    """

    markdown_renderer = get_coltrane_settings().get("MARKDOWN_RENDERER", get_config().coltrane.markdown_renderer)

    if markdown_renderer not in [
        "mistune",
    ]:
        raise AssertionError("Invalid markdown renderer")

    return markdown_renderer


def get_mistune_plugins() -> list[str]:
    """
    Get the `mistune` plugins.
    """

    mistune_plugins = get_coltrane_settings().get("MISTUNE_PLUGINS", [])

    # Fall back to config
    if not mistune_plugins:
        mistune_plugins = get_config().coltrane.mistune_plugins

    return mistune_plugins


def get_site_url() -> str | None:
    """
    Get the configured site.
    """

    return get_coltrane_settings().get("SITE_URL", get_config().coltrane.site_url)


def get_title() -> str | None:
    """
    Get the configured title.
    """

    return get_coltrane_settings().get("TITLE", get_config().coltrane.title)


def get_description() -> str | None:
    """
    Get the configured description.
    """

    return get_coltrane_settings().get("DESCRIPTION", get_config().coltrane.description)


def get_data_directory() -> str:
    """
    Get the configured data directory.
    """

    return get_coltrane_settings().get("DATA_DIRECTORY", get_config().coltrane.data_directory)


def get_content_directory() -> str:
    """
    Get the configured data directory.
    """

    return get_coltrane_settings().get("CONTENT_DIRECTORY", get_config().coltrane.content_directory)


def get_extra_file_names() -> list[str]:
    extra_file_names = get_coltrane_settings().get("EXTRA_FILE_NAMES", [])

    # Fall back to config
    if not extra_file_names:
        extra_file_names = get_config().coltrane.extra_file_names

    return extra_file_names


def get_disable_wildcard_templates() -> bool:
    return get_coltrane_settings().get("DISABLE_WILDCARD_TEMPLATES", get_config().coltrane.disable_wildcard_templates)


def get_is_secure() -> bool:
    return get_coltrane_settings().get("IS_SECURE", get_config().coltrane.is_secure)


def get_data_json_5() -> bool:
    return get_coltrane_settings().get("DATA_JSON5", get_config().coltrane.data_json5)


# Global config object that is cached in the module
config: Config | None = None


def reset_config_cache():
    global config  # noqa: PLW0603

    config = None


def get_config(base_dir: Path | None = None) -> Config:
    global config  # noqa: PLW0603

    if config is not None:
        return config

    if base_dir is None:
        from django.conf import settings

        base_dir = settings.BASE_DIR

    if base_dir is None:
        raise AssertionError(f"Invalid base directory: {base_dir}")

    if isinstance(base_dir, str):
        base_dir = Path(base_dir)

    config_file_name = getenv("COLTRANE_CONFIG_FILE", "coltrane.toml")
    config_file_path = Path(config_file_name)

    potential_config_file_paths = [
        base_dir / "sites" / config_file_path,
        base_dir / "site" / config_file_path,
        base_dir / config_file_path,
    ]

    for path in potential_config_file_paths:
        if path.exists():
            try:
                config = msgspec.toml.decode(path.read_bytes(), type=Config)

                config.base_dir = base_dir
                config.config_file_name = config_file_name
                config.config_file_path = path
                break
            except msgspec.ValidationError as e:
                raise ColtraneConfigParseError(str(e)) from e

    if config is None:
        config = Config(base_dir=base_dir)

    return config

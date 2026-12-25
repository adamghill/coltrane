from os import getenv
from pathlib import Path
from typing import Any

import msgspec
from django.conf import settings

from coltrane.config.coltrane import CacheConfig, Coltrane, Config
from coltrane.exceptions import ColtraneConfigParseError, ColtraneSettingError


def get_coltrane_settings() -> dict:
    """
    Get the `COLTRANE` settings from the settings file.
    """

    if hasattr(settings, "COLTRANE"):
        if not isinstance(settings.COLTRANE, dict):
            raise TypeError("COLTRANE settings should be a dictionary")

        return settings.COLTRANE

    return {}


def get_setting(key: str) -> Any:
    """
    Get a setting from, in order:

    1. a `COLTRANE_*` environment variable, only for `ENV_SETTINGS`
    2. either the `COLTRANE` Django setting or `coltrane.toml`, but not both
    3. the default
    """

    coltrane_settings = get_coltrane_settings()
    config = get_config()
    name = key.lower()

    if key in coltrane_settings and name in config.toml_keys:
        raise ColtraneSettingError(
            f"`{name}` is in both coltrane.toml and the `COLTRANE` Django setting. Remove one of them."
        )

    if key in coltrane_settings and name not in config.env_keys:
        return coltrane_settings[key]

    return getattr(config.coltrane, name)


def get_cache_settings(key: str) -> dict:
    """
    Get the settings for a cache, i.e. `VIEW_CACHE` or `DATA_CACHE`.
    """

    cache_settings = get_setting(key)

    if isinstance(cache_settings, CacheConfig):
        return {"SECONDS": cache_settings.seconds, "CACHE_NAME": cache_settings.cache_name}

    return cache_settings or {}


def get_template_settings() -> dict:
    """
    Get all settings to be used in a template.
    """

    template_settings = get_coltrane_settings().copy()

    for name in Coltrane.__struct_fields__:
        value = get_setting(name.upper())

        # Prevent "None" from being displayed in a template
        template_settings[name.upper()] = "" if value is None else value

    return template_settings


def get_site_url() -> str | None:
    """
    Get the configured site.
    """

    return get_setting("SITE_URL")


def get_title() -> str | None:
    """
    Get the configured title.
    """

    return get_setting("TITLE")


def get_description() -> str | None:
    """
    Get the configured description.
    """

    return get_setting("DESCRIPTION")


def get_data_directory() -> str:
    """
    Get the configured data directory.
    """

    return get_setting("DATA_DIRECTORY")


def get_content_directory() -> str:
    """
    Get the configured data directory.
    """

    return get_setting("CONTENT_DIRECTORY")


def get_extra_file_names() -> list[str]:
    return get_setting("EXTRA_FILE_NAMES")


def get_disable_wildcard_templates() -> bool:
    return get_setting("DISABLE_WILDCARD_TEMPLATES")


def get_is_secure() -> bool:
    return get_setting("IS_SECURE")


def get_data_json_5() -> bool:
    return get_setting("DATA_JSON5")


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
                data = path.read_bytes()
                config = msgspec.toml.decode(data, type=Config)

                config.toml_keys = set(msgspec.toml.decode(data).get("coltrane", {}))
                config.base_dir = base_dir
                config.config_file_name = config_file_name
                config.config_file_path = path
                break
            except msgspec.ValidationError as e:
                raise ColtraneConfigParseError(str(e)) from e

    if config is None:
        config = Config(base_dir=base_dir)

    return config

import logging
import sys
from contextlib import suppress
from copy import deepcopy
from os import environ, getcwd, getenv
from pathlib import Path
from typing import Any

from django import setup as django_setup
from django.conf import settings
from django.core.handlers.wsgi import WSGIHandler
from django.core.management import execute_from_command_line
from dotenv import load_dotenv

from coltrane.config.coltrane import Coltrane
from coltrane.config.settings import get_config
from coltrane.exceptions import ColtraneSettingError
from coltrane.module_finder import (
    is_dj_cinch_installed,
    is_django_unicorn_installed,
    is_minify_installed,
    is_module_available,
    is_unicorn_module_available,
    is_whitenoise_installed,
)
from coltrane.utils import dict_merge

logger = logging.getLogger(__name__)

__all__ = [
    "initialize",
    "run",
]


DEFAULT_CACHES_SETTINGS: dict[str, Any] = {
    "default": {
        "BACKEND": "django.core.cache.backends.dummy.DummyCache",
    }
}

DEFAULT_MIDDLEWARE = [
    "coltrane.middleware.IsSecureMiddleware",
    "coltrane.middleware.SiteMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.gzip.GZipMiddleware",
    "django.middleware.http.ConditionalGetMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


DEFAULT_INSTALLED_APPS = [
    "django.contrib.humanize",
    "django.contrib.sitemaps",
    "django.contrib.staticfiles",
    "django_fastdev",
    "coltrane",
]


def _get_current_command():
    if len(sys.argv) > 1:
        return sys.argv[1]


def _get_base_dir(base_dir: str | Path | None) -> Path:
    """
    Gets the base directory.
    """

    if base_dir is None:
        cwd = getcwd()

        base_dir = cwd / Path("sites")

        if not base_dir.exists():
            base_dir = cwd / Path("site")

            if not base_dir.exists():
                base_dir = Path(".")

    if isinstance(base_dir, str):
        base_dir = Path(base_dir)

    return base_dir


def _merge_installed_apps(django_settings: dict[str, Any], installed_apps: list[str]) -> list[str]:
    """
    Gets the installed apps from the passed-in settings and adds `coltrane` to it.
    """

    if "INSTALLED_APPS" in django_settings:
        # Django uses the first app that has a command, template or static file, so put custom apps first
        installed_apps = list(django_settings["INSTALLED_APPS"]) + installed_apps

        # Remove INSTALLED_APPS from django_settings since it overrides the default settings
        # that gets merged later
        del django_settings["INSTALLED_APPS"]

    return installed_apps


def _get_caches(django_settings: dict[str, Any]) -> dict:
    """Gets the configured cache. Defaults to the dummy cache."""

    caches = django_settings.get("CACHES", DEFAULT_CACHES_SETTINGS)

    if "default" not in caches:
        caches = DEFAULT_CACHES_SETTINGS

    if coltrane_cache := getenv("CACHE"):
        if coltrane_cache == "dummy":
            logging.info("Use dummy cache")

            caches["default"] = {"BACKEND": "django.core.cache.backends.dummy.DummyCache"}
        elif coltrane_cache == "memory":
            logging.info("Use local memory cache")

            caches["default"] = {
                "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                "LOCATION": getenv("CACHE_LOCATION", "unique-snowflake"),
            }
        elif coltrane_cache in ["filesystem", "redis", "memcache"]:
            if cache_locations := _get_from_env("CACHE_LOCATION"):
                cache_backend = None

                if coltrane_cache == "filesystem":
                    logging.info("Use filesystem cache")

                    cache_backend = "django.core.cache.backends.filebased.FileBasedCache"
                    cache_locations = cache_locations[0]
                elif coltrane_cache == "redis":
                    logging.info("Use redis cache")

                    cache_backend = "django.core.cache.backends.redis.RedisCache"
                elif coltrane_cache == "memcache":
                    logging.info("Use memcache cache")

                    cache_backend = "django.core.cache.backends.memcached.PyMemcacheCache"

                caches["default"] = {
                    "BACKEND": cache_backend,
                    "LOCATION": cache_locations,
                }
            else:
                raise Exception(f"Missing CACHE_LOCATION: '{coltrane_cache}'")
        else:
            raise Exception(f"Unknown cache backend: '{coltrane_cache}'")

    return caches


def _get_from_env(env_name: str) -> list[str]:
    """
    Retrieves environment value that could potentially be a list of strings.
    """

    env_values = []

    if value_from_env := getenv(env_name):
        env_values = value_from_env.split(",")

    return env_values


def _check_coltrane_settings(django_settings: dict[str, Any]) -> None:
    """
    Check that `initialize` is not passed anything that belongs in `coltrane.toml`.
    """

    for name in Coltrane.__struct_fields__:
        key = name.upper()

        if f"COLTRANE_{key}" in django_settings or key in django_settings.get("COLTRANE", {}):
            raise ColtraneSettingError(
                f"`{key}` cannot be passed to `initialize()`. Set `{name}` in coltrane.toml."
            )


def _get_dj_cinch_settings() -> dict[str, Any]:
    """
    Gets the default settings for `dj-cinch`. Minifies files if the libraries for it are installed.
    """

    dj_cinch_settings: dict[str, Any] = {"ENABLED": True}

    if is_minify_installed():
        dj_cinch_settings["BACKENDS"] = {
            "css": {
                "FILTERS": [
                    "dj_cinch.filters.css_default.CssAbsoluteFilter",
                    "dj_cinch.filters.minify.CssFilter",
                ]
            },
            "js": {"FILTERS": ["dj_cinch.filters.minify.JsFilter"]},
        }

    if _get_current_command() == "compress":
        dj_cinch_settings["OFFLINE"] = True

    return dj_cinch_settings


def _merge_settings(base_dir: Path, django_settings: dict[str, Any]) -> dict[str, Any]:
    """
    Merges the passed-in settings into the default `coltrane` settings.
    Passed-in settings will override the defaults.
    """

    # Assume that `argv[1] == "build"` means that the `build`
    # management command is currently being run
    is_build_management_command = _get_current_command() == "build"
    is_collectstatic_management_command = _get_current_command() == "collectstatic"

    debug = django_settings.get("DEBUG", getenv("DEBUG", "True") == "True")
    time_zone = django_settings.get("TIME_ZONE", getenv("TIME_ZONE", "UTC"))

    config = get_config(base_dir)

    staticfiles_dirs = []

    if not is_build_management_command and not is_collectstatic_management_command:
        # Add base directory for static files, the overriden static templatetag will handle the rest
        staticfiles_dirs = [base_dir]

    middleware = deepcopy(DEFAULT_MIDDLEWARE)
    installed_apps = deepcopy(DEFAULT_INSTALLED_APPS)

    if is_django_unicorn_installed():
        installed_apps.append("django_unicorn")

        if is_unicorn_module_available():
            installed_apps.append("unicorn")

        if config.has_custom_sites:
            for site in config.sites:
                site_unicorn_module = site.folder + ".unicorn"

                if is_module_available(site_unicorn_module):
                    installed_apps.append(site_unicorn_module)

    if is_whitenoise_installed():
        middleware.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")
        installed_apps.insert(0, "whitenoise.runserver_nostatic")

    if is_dj_cinch_installed():
        installed_apps.append("dj_cinch")

    if debug and not is_build_management_command:
        # Add settings required for django-browser-reload when appropriate
        middleware.append("django_browser_reload.middleware.BrowserReloadMiddleware")
        installed_apps.append("django_browser_reload")

        # Add content to "staticfiles" so django-browser-reload can monitor it
        content_directory = config.coltrane.content_directory

        # Add data to "staticfiles" so django-browser-reload can monitor it
        data_directory = config.coltrane.data_directory

        # Add content and data to staticfiles for each site so that they can be monitored by django-browser-reload
        for site in config.sites:
            site_content_directory = base_dir / "sites" / site.folder / content_directory

            if site_content_directory.exists():
                staticfiles_dirs.append(site_content_directory)

            site_data_directory = base_dir / "sites" / site.folder / data_directory

            if site_data_directory.exists():
                staticfiles_dirs.append(site_data_directory)

    templates = deepcopy(config.get_templates_settings())

    default_settings = {
        "BASE_DIR": base_dir,
        "ROOT_URLCONF": "coltrane.urls",
        "DEBUG": debug,
        "SECRET_KEY": getenv("SECRET_KEY"),
        "INSTALLED_APPS": _merge_installed_apps(django_settings, installed_apps),
        "CACHES": _get_caches(django_settings),
        "MIDDLEWARE": middleware,
        "TEMPLATES": templates,
        "INTERNAL_IPS": _get_from_env("INTERNAL_IPS"),
        "ALLOWED_HOSTS": _get_from_env("ALLOWED_HOSTS"),
        "CSRF_TRUSTED_ORIGINS": _get_from_env("CSRF_TRUSTED_ORIGINS"),
        "STATIC_ROOT": base_dir / "output" / "static",
        "STATIC_URL": "static/",
        "STATICFILES_DIRS": staticfiles_dirs,
        "TIME_ZONE": time_zone,
        "LOGGING": {
            "version": 1,
            "disable_existing_loggers": False,
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                },
            },
            "root": {
                "handlers": ["console"],
                "level": "ERROR",
            },
        },
        "COLTRANE": {},
        # Hard-coding `SETTINGS_MODULE` even though it kind of doesn't make sense, but
        # is needed for rendering a nice 500 page on local when debugging
        "SETTINGS_MODULE": "coltrane",
    }

    if is_whitenoise_installed():
        default_settings["WHITENOISE_MANIFEST_STRICT"] = False
        default_settings["STORAGES"] = {
            "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
            "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
        }

    default_settings["STATICFILES_FINDERS"] = (
        "django.contrib.staticfiles.finders.FileSystemFinder",
        "django.contrib.staticfiles.finders.AppDirectoriesFinder",
        "coltrane.finders.ColtraneSiteFinder",
    )

    if is_dj_cinch_installed():
        default_settings["DJ_CINCH"] = _get_dj_cinch_settings()

        default_settings["STATICFILES_FINDERS"] = (
            *default_settings["STATICFILES_FINDERS"],
            "dj_cinch.finders.CompressorFinder",
        )

        for template_settings in default_settings["TEMPLATES"]:
            template_settings["OPTIONS"]["builtins"].append("dj_cinch.templatetags.compress")

    # Make sure BASE_DIR is a `Path` if it got passed in
    if "BASE_DIR" in django_settings and isinstance(django_settings["BASE_DIR"], str):
        django_settings["BASE_DIR"] = Path(django_settings["BASE_DIR"])

    # Override STATIC_ROOT if the output directory is manually set
    with suppress(KeyError):
        django_settings["STATIC_ROOT"] = (
            Path(django_settings["COLTRANE"]["OUTPUT"]["DIRECTORY"]) / "static"
        )

    django_settings = dict_merge(
        default_settings, django_settings, destination_overrides_source=True
    )
    logger.debug(f"Merged settings: {django_settings}")

    return django_settings


def _configure_settings(django_settings: dict[str, Any]) -> None:
    """
    Configures the settings in Django.
    """

    settings.configure(**django_settings)


def _load_environment_variables(base_dir: Path, django_settings: dict[str, Any]) -> None:
    load_dotenv(base_dir / ".env")
    load_dotenv(".env")

    if "ENV" not in django_settings:
        django_settings["ENV"] = {}

    django_settings["ENV"].update(dict(environ.items()))


def initialize(**django_settings) -> WSGIHandler:
    """
    Initializes the Django static site.
    """

    _check_coltrane_settings(django_settings)

    base_dir = _get_base_dir(django_settings.get("BASE_DIR"))
    _load_environment_variables(base_dir=base_dir, django_settings=django_settings)

    django_settings = _merge_settings(base_dir, django_settings)
    _configure_settings(django_settings)

    django_setup()

    return WSGIHandler()


def run() -> None:
    """
    Run the Django management command based on `argv`.
    """

    if _get_current_command() == "compress":
        if is_dj_cinch_installed():
            from coltrane.compress import compress

            print(compress(sys.argv))  # noqa: T201 - the output of a command
        else:
            logger.error("dj-cinch is not installed.")
    else:
        execute_from_command_line()

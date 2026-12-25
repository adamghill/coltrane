import logging
from enum import Enum
from os import environ
from pathlib import Path

import msgspec
from django.http import HttpRequest
from django.template.loader import select_template

from coltrane.config.coltrane.configurators.templates import TemplatesConfigurator

logger = logging.getLogger(__name__)

ENV_SETTINGS = ("is_secure", "site_url")
"""Settings that can change for each deployment, so they can be overridden by `COLTRANE_*` environment variables."""


class Base(msgspec.Struct, forbid_unknown_fields=True, dict=True):
    pass


class CacheConfig(Base):
    seconds: int
    cache_name: str = "default"


class Coltrane(Base):
    site_url: str | None = None
    is_secure: bool = False
    extra_file_names: list[str] = msgspec.field(default_factory=list)
    data_json5: bool = False
    disable_wildcard_templates: bool = False
    content_directory: str = "content"
    data_directory: str = "data"
    description: str | None = None
    title: str | None = None
    view_cache: CacheConfig | None = None
    data_cache: CacheConfig | None = None


class Redirect(Base):
    from_url: str
    to_url: str
    permanent: bool = False


class Site(Base):
    folder: str
    hosts: list[str]
    title: str | None = None
    description: str | None = None
    site_url: str | None = None
    redirects: list[Redirect] = msgspec.field(default_factory=list)
    data: dict = msgspec.field(default_factory=dict)

    def has_host(self, request_host: str | None) -> bool:
        if not request_host:
            logger.warning("The host for the request could not be determined")

        for host in self.hosts:
            if host == "*" or (request_host and host.lower() == request_host.lower()):
                return True

        return False

    @property
    def config(self) -> "Config":
        return self._config

    @config.setter
    def config(self, value: "Config"):
        self._config = value

    @property
    def is_custom(self):
        return self.config.has_custom_sites and self.folder != ""

    def get_template_name(self, template_name: str, *, verify: bool = True):
        if template_name in ["coltrane/content.html", "coltrane/base.html"]:
            return template_name

        if self.is_custom:
            # Do not include `base_dir`, which is already a template directory. When it is ".", the name would
            # start with "./" and Django would look for it relative to the current template.
            template_name = f"{self.folder}/templates/{template_name}"

        if verify:
            selected_template = select_template([template_name])
            template_name = selected_template.template.name

        return template_name


class Config(Base):
    class SiteType(Enum):
        BASE = 1
        SITES = 2

    base_dir: Path = msgspec.field(default_factory=lambda: Path("."))
    """The base directory for the project."""

    site_type: SiteType = SiteType.BASE
    """Whether the project uses a `sites` structure or not."""

    is_debug: bool = False
    """Whether the project is in debug mode."""

    config_file_name: str | None = None
    """The name of the configuration file. Defaults to coltrane.toml."""

    coltrane: Coltrane = msgspec.field(default_factory=Coltrane)
    redirects: list[Redirect] = msgspec.field(default_factory=list)
    sites: list[Site] = msgspec.field(default_factory=lambda: [Site(folder="", hosts=["*"])])

    @property
    def config_file_path(self):
        return self._config_file_path

    @config_file_path.setter
    def config_file_path(self, value):
        self._config_file_path = value

        # TODO: Handle this a little more elegantly
        if str(self._config_file_path).startswith("sites/") or "/sites/" in str(self._config_file_path):
            self.site_type = Config.SiteType.SITES

    @property
    def has_custom_sites(self) -> bool:
        return self.site_type == Config.SiteType.SITES

    def get_site(self, request: HttpRequest) -> Site:
        request_host = request.headers.get("X-Forwarded-Host") or request.headers.get("Host")

        for site in self.sites:
            if site.has_host(request_host):
                return site

        if self.sites:
            # The first site is considered the default
            return self.sites[0]

        logger.error("Unknown site for request headers: {request.headers}")
        raise AssertionError(f"Missing default site; current sites: {self.sites}")

    def get_templates_settings(self) -> list[dict]:
        return TemplatesConfigurator(self).get_settings()

    def update_from_env(self):
        """Override the config with environment variables."""

        self.env_keys = set()

        for name in Coltrane.__struct_fields__:
            env_name = f"COLTRANE_{name.upper()}"
            value = environ.get(env_name)

            if not value:
                continue

            if name not in ENV_SETTINGS:
                logger.warning(f"{env_name} is ignored. Set `{name}` in coltrane.toml or Django settings instead.")
                continue

            if name == "is_secure":
                value = value.lower() == "true"

            setattr(self.coltrane, name, value)
            self.env_keys.add(name)

    def __post_init__(self):
        """Called after the object has been instantiated."""

        for site in self.sites:
            site.config = self

            if site.folder != "":
                self.site_type = Config.SiteType.SITES

        self.toml_keys = set()
        self.update_from_env()

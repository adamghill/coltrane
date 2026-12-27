"""One Django template engine for each site.

Each site's engine looks in the site's `templates` folder and then in the shared `templates` folder, so
Django's own `include` and `extends` find the right file. The shared engine is named "django".

Code that does not know about sites, e.g. `django-unicorn` or Django's error views, calls `get_template` without
the name of an engine and Django tries every engine in order. While a request is handled, these backends make sure
that only the engine for the current site answers.
"""

from collections.abc import Generator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import TYPE_CHECKING, cast

from django.http import HttpRequest
from django.template import Engine, TemplateDoesNotExist, engines
from django.template.backends.django import DjangoTemplates

if TYPE_CHECKING:
    from coltrane.config.coltrane import Site

_current_site: ContextVar["Site | None"] = ContextVar("coltrane_current_site", default=None)


@contextmanager
def use_site(site: "Site") -> Generator[None]:
    """Set the current site."""

    token = _current_site.set(site)

    try:
        yield
    finally:
        _current_site.reset(token)


def find_site(request: HttpRequest | None = None, engine: Engine | None = None) -> "Site | None":
    """Get the site for the request. Without a request, get the current site or the site which uses the engine."""

    from coltrane.config.settings import get_config

    if request:
        return get_config().get_site(request)

    if site := _current_site.get():
        return site

    engine_names = [
        backend.name
        for backend in engines.all()
        if engine and getattr(backend, "engine", None) is engine
    ]

    return next((site for site in get_config().sites if site.engine_name in engine_names), None)


def get_template_engine(request: HttpRequest | None = None) -> DjangoTemplates:
    """Get the template engine for the request's site."""

    site = find_site(request)

    return cast(DjangoTemplates, engines[site.engine_name if site else "django"])


class SharedTemplates(DjangoTemplates):
    """The shared templates. Hands over to the current site's engine if there is one."""

    def _get_site_engine(self) -> DjangoTemplates | None:
        site = _current_site.get()

        return cast(DjangoTemplates, engines[site.engine_name]) if site and site.is_custom else None

    def from_string(self, template_code):
        if engine := self._get_site_engine():
            return engine.from_string(template_code)

        return super().from_string(template_code)

    def get_template(self, template_name):
        if engine := self._get_site_engine():
            return engine.get_template(template_name)

        return super().get_template(template_name)


class SiteTemplates(DjangoTemplates):
    """The templates for one site. Finds nothing while a different site is the current one."""

    def get_template(self, template_name):
        site = _current_site.get()

        if site and site.engine_name != self.name:
            raise TemplateDoesNotExist(template_name, backend=self)

        return super().get_template(template_name)

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import frontmatter
from dj_md import convert_markdown
from django.conf import settings
from django.http import HttpRequest
from django.template import Engine
from django.template.context import make_context
from django.utils.html import mark_safe
from django.utils.timezone import now

from coltrane.config.coltrane import Site
from coltrane.config.paths import get_content_directory
from coltrane.config.settings import (
    get_config,
    get_site_url,
    get_template_settings,
)
from coltrane.retriever import get_data
from coltrane.template_engines import get_template_engine
from coltrane.utils import convert_to_datetime

logger = logging.getLogger(__name__)

DEFAULT_TEMPLATE = "coltrane/content.html"


@dataclass
class StaticRequest(HttpRequest):
    """
    Used to mock an HttpRequest when generating the HTML for static sites.

    Required for `coltrane.templatetags.coltrane.current_direct
    """

    path: str
    META: dict = field(default_factory=dict)
    GET: dict = field(default_factory=dict)

    def __init__(self, path: str, meta=None, get=None):
        self.path = path
        self.META = meta or {}
        self.GET = get or {}

    @property
    def site_url(self):
        site_url = get_site_url()

        if not site_url:
            raise AssertionError(
                "`site_url` is required in coltrane.toml, `COLTRANE` Django settings, or COLTRANE_SITE_URL"
            )

        return site_url

    @property
    def scheme(self) -> str:
        return str(self.site_url.split("://")[0])

    def get_host(self) -> str:
        return str(self.site_url.split("://")[1])

    def is_secure(self) -> bool:
        return self.path.startswith("https://")


def _is_draft(metadata: dict) -> bool:
    draft = metadata.get("draft")

    return draft is True or draft == "1"


def is_draft(path: Path) -> bool:
    """
    Whether the markdown file has `draft: true` in its frontmatter. Does not render the file, so an
    unfinished draft cannot raise an error.
    """

    return _is_draft(frontmatter.loads(path.read_text(encoding="utf-8")).metadata)


class MarkdownRenderer:
    _instance = None

    def _get_markdown_content_as_html(self, slug: str, site: Site) -> tuple[str, dict]:
        """
        Converts markdown file based on the slug into HTML.
        """

        path = get_content_directory(site) / f"{slug}.md"

        return self.render_markdown_path(path)

    def render_markdown_path(self, path) -> tuple[str, dict]:
        """
        Renders the markdown file located at path.
        """

        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()

            return self.render_markdown_text(text)

    def render_markdown_text(self, text: str) -> tuple[str, dict]:
        """
        Converts markdown into HTML with `dj-md`. Any Django template tags still need to be rendered.
        """

        post = frontmatter.loads(text)
        (content, toc) = self.convert(post.content)

        metadata = self.parse_metadata(post.metadata)
        metadata["now"] = now()
        metadata["toc"] = toc

        return (content, metadata)

    def convert(self, markdown: str) -> tuple[str, str | None]:
        """
        Converts markdown without frontmatter into HTML and a table of contents.
        """

        (html, toc) = convert_markdown(
            markdown, extensions=["definition_lists"], code_css_class="codehilite"
        )

        return (html, mark_safe(toc) if toc else None)  # noqa: S308 - from the site's own Markdown

    def render_html_with_django(
        self,
        html: str,
        context: dict,
        request: HttpRequest | None = None,
        engine: Engine | None = None,
    ) -> str:
        """
        Takes the rendered HTML from the markdown and use Django to fill in any template
        variables from the `context` dictionary. Uses the template engine for the request's site by default.
        """

        engine = engine or get_template_engine(request).engine
        template = engine.from_string(html)

        return str(template.render(make_context(context, request, autoescape=engine.autoescape)))

    def get_html_and_markdown(self, slug: str, site: Site) -> tuple[str, dict]:
        (html, metadata) = self._get_markdown_content_as_html(slug, site)

        if "template" not in metadata:
            metadata["template"] = DEFAULT_TEMPLATE

        metadata["slug"] = slug

        return (html, metadata)

    def render_markdown(
        self,
        slug: str,
        request: HttpRequest | StaticRequest,
    ) -> tuple[str, dict]:
        """
        Renders the markdown from the `slug` by:
        1. Rendering the markdown file into HTML
        2. Passing the HTML through Django to fill in template variables based on
            data in JSON files and markdown frontmatter

        Returns:
            Tuple of template file name (i.e. `coltrane/content.html`) and context
            dictionary.
        """

        site = get_config(base_dir=Path(".")).get_site(request)
        if not site:
            raise AssertionError("Missing site")

        (html, metadata) = self.get_html_and_markdown(slug, site)
        context: dict[str, Any] = {"debug": settings.DEBUG, "coltrane": get_template_settings()}

        # Start with any metadata from the markdown frontmatter
        context.update(metadata)

        # Add JSON data to the context
        data = get_data(site=site)
        context["data"] = data

        if request:
            context["request"] = request

        # Add rendered content to the context
        content = self.render_html_with_django(html, context, request)

        context["content"] = mark_safe(content)  # noqa: S308 - from the site's own Markdown
        template = context["template"]

        return (template, context)

    def parse_metadata(self, metadata: dict) -> dict:
        """
        Parse and/or cast existing values in metadata.
        """

        if "draft" in metadata:
            metadata["draft"] = _is_draft(metadata)

        if "publish_date" in metadata:
            metadata["publish_date"] = convert_to_datetime(metadata["publish_date"])

        return metadata

    @classmethod
    def instance(cls) -> "MarkdownRenderer":
        if cls._instance is None:
            cls._instance = cls()

        return cls._instance

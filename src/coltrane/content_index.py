from copy import deepcopy
from functools import cached_property
from pathlib import Path
from threading import Lock
from typing import Any

import frontmatter
from django.utils.functional import SimpleLazyObject
from django.utils.timezone import now

from coltrane.config.coltrane import Site
from coltrane.config.paths import get_content_directory
from coltrane.renderer import DEFAULT_TEMPLATE, MarkdownRenderer
from coltrane.retriever import get_content_paths


class PageMetadata(dict):
    """
    A page's frontmatter, plus `slug`, `template`, `now` and `toc`. The Markdown is only converted when `toc`
    is used.
    """

    def __init__(self, page: "Page"):
        super().__init__(deepcopy(page.frontmatter))

        self._page = page
        self.setdefault("template", DEFAULT_TEMPLATE)
        self["slug"] = page.slug
        self["now"] = now()
        self["toc"] = SimpleLazyObject(lambda: page.toc)

    def __getitem__(self, key: str) -> Any:
        # Templates use this, and `toc` can be `None`, which a lazy object is not
        if key == "toc":
            return self._page.toc

        return super().__getitem__(key)


class Page:
    """
    A version of a Markdown file. If the file changes, it is replaced with a new `Page`.
    """

    def __init__(self, path: Path, slug: str, version: tuple[int, int]):
        self.path = path
        self.slug = slug
        self.version = version

        with open(path, encoding="utf-8", newline="") as f:
            post = frontmatter.loads(f.read())

        self.frontmatter = MarkdownRenderer.instance().parse_metadata(post.metadata)
        self._markdown = post.content

    @cached_property
    def _html_and_toc(self) -> tuple[str, str | None]:
        return MarkdownRenderer.instance().convert(self._markdown)

    @property
    def html(self) -> str:
        """The converted Markdown. Any Django template tags still need to be rendered."""

        return self._html_and_toc[0]

    @property
    def toc(self) -> str | None:
        return self._html_and_toc[1]

    @property
    def is_draft(self) -> bool:
        return self.frontmatter.get("draft", False)

    @property
    def is_index(self) -> bool:
        return self.path.name == "index.md"

    @property
    def metadata(self) -> PageMetadata:
        """A new copy, so that changing it doesn't change the index."""

        return PageMetadata(self)


class ContentIndex:
    """
    The pages of a site. Each file is read once, and again when its modified time or size changes.
    """

    def __init__(self, site: Site | None = None):
        self._site = site
        self._content_directory = get_content_directory(site=site)
        self._pages: dict[Path, Page] = {}
        self._lock = Lock()

    def get_pages(self, directory: str | None = None) -> list[Page]:
        """
        Gets every page that isn't a draft, or only the ones directly in `directory`.
        """

        with self._lock:
            pages = self._update(directory)

        return [page for page in pages if not page.is_draft]

    def _update(self, directory: str | None) -> list[Page]:
        is_everything = directory is None
        pages = {}

        for path in get_content_paths(slug=directory, site=self._site, recursive=is_everything):
            try:
                pages[path] = self._get_page(path)
            except FileNotFoundError:
                # Deleted after it was found
                continue

        if is_everything:
            self._pages = pages
        else:
            parent = self._content_directory / (directory or "")
            others = {path: page for path, page in self._pages.items() if path.parent != parent}
            self._pages = others | pages

        return list(pages.values())

    def _get_page(self, path: Path) -> Page:
        # Get this before reading the file, so that a change in between is noticed the next time
        stat = path.stat()
        version = (stat.st_mtime_ns, stat.st_size)
        page = self._pages.get(path)

        if page is None or page.version != version:
            slug = path.relative_to(self._content_directory).with_suffix("").as_posix()
            page = Page(path=path, slug=slug, version=version)

        return page


_indexes: dict[Path, ContentIndex] = {}


def get_content_index(site: Site | None = None) -> ContentIndex:
    """
    Gets the index of a site's content. Each process has its own.
    """

    content_directory = get_content_directory(site=site).absolute()

    # `setdefault` is atomic, so every thread gets the same index
    return _indexes.setdefault(content_directory, ContentIndex(site))

import json
import logging
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from django.http import HttpRequest

from coltrane.config.cache import DataCache
from coltrane.config.coltrane import Site
from coltrane.config.paths import get_content_directory, get_data_directory
from coltrane.config.settings import get_config, get_data_json_5
from coltrane.utils import dict_merge

if TYPE_CHECKING:
    from coltrane.content_index import Page

logger = logging.getLogger(__name__)


def _add_data_from_path(data, data_directory, path):
    if path.is_file():
        directory_without_base_and_file_name = (
            (str(path)).replace(str(data_directory), "").replace(path.name, "")
        )

        # TODO: Check that .json5/.json is an extension first
        file_name = path.name.replace(".json5", "").replace(".json", "")
        value = None

        if get_data_json_5():
            try:
                import pyjson5

                try:
                    value = pyjson5.decode_buffer(path.read_bytes(), wordlength=0)
                except pyjson5.Json5DecoderException:
                    logger.exception(f"Invalid JSON5: '{file_name}'")
            except ImportError:
                pass
        else:
            try:
                value = json.loads(path.read_bytes())
            except json.decoder.JSONDecodeError:
                logger.exception(f"Invalid JSON: '{file_name}'")

        if value:
            new_data = {file_name: value}

            # For each part of the path between BASE_DIR/data and the JSON file,
            # add a new level (i.e. key) in the data dictionary; for example:
            # base_dir/data/some/new/test/here.json with {"one": "two"} becomes
            # `{"some": {"new": {"test": {"here": {"one": "two"}}}}}`
            for key in reversed(directory_without_base_and_file_name.split("/")):
                if key:
                    new_data = {key: new_data}

            data = dict_merge(data, new_data)


def get_data(site: Site) -> dict:
    """
    Get and merge data from any JSON files recursively found in the `data` directory.
    """

    data = {}
    data_cache = DataCache()
    cache_key = ""

    if data_cache.is_enabled:
        cache_key = f"{data_cache.cache_key_namespace}{site.folder}:data"
        data = data_cache.cache.get(cache_key, {})

        if data:
            return data

    data_directory = get_data_directory(site=site)

    for path in data_directory.rglob("*.json5"):
        _add_data_from_path(data, data_directory, path)

    for path in data_directory.rglob("*.json"):
        _add_data_from_path(data, data_directory, path)

    if data_cache.is_enabled:
        data_cache.cache.set(cache_key, data, timeout=data_cache.seconds)

    return data


def get_content_paths(
    request: HttpRequest | None = None,
    slug: str | None = None,
    site: Site | None = None,
    *,
    recursive: bool = True,
) -> Iterable[Path]:
    """
    Yield `Path`s for all markdown content in the content directory, or in its `slug` directory. Nested
    directories are included unless `recursive` is `False`.
    """

    if not site and request:
        site = get_config().get_site(request)

    directory = get_content_directory(site=site)

    if slug:
        directory = directory / slug

    if not directory.exists():
        if not slug:
            # A site with only templates might not have a content directory
            return

        raise FileNotFoundError(f"Directory does not exist: {directory}")

    paths = directory.rglob("*.md") if recursive else directory.glob("*.md")

    for path in paths:
        if path.is_file():
            yield path


@dataclass
class ContentItem:
    path: Path
    metadata: dict
    relative_url: str
    page: "Page"

    @property
    def html(self) -> str:
        return self.page.html


def get_content_items(site: Site | None = None) -> list[ContentItem]:
    """
    Get the content for the sitemap and RSS, without drafts.
    """

    from coltrane.content_index import get_content_index

    return [
        ContentItem(
            path=page.path,
            metadata=page.metadata,
            relative_url=f"/{page.slug}".removesuffix("/index"),
            page=page,
        )
        for page in get_content_index(site).get_pages()
    ]

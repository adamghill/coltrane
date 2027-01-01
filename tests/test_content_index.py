import os
from pathlib import Path
from unittest.mock import patch

import pytest
from django.template import engines

from coltrane.content_index import get_content_index
from coltrane.renderer import MarkdownRenderer, StaticRequest
from coltrane.retriever import get_content_items
from coltrane.templatetags.coltrane_tags import directory_contents


@pytest.fixture
def content(settings, tmp_path: Path) -> Path:
    settings.BASE_DIR = tmp_path
    content = tmp_path / "content"
    (content / "a").mkdir(parents=True)
    (content / "top.md").write_text("---\ntitle: Top\ntags: [one]\n---\n\n# Heading")
    (content / "a/nested.md").write_text("---\ntitle: Nested\n---\n\nNo headings")

    return content


@pytest.fixture
def convert():
    with patch.object(
        MarkdownRenderer, "convert", autospec=True, side_effect=MarkdownRenderer.convert
    ) as mock:
        yield mock


def get_titles(directory=None):
    return sorted(page.frontmatter["title"] for page in get_content_index().get_pages(directory))


def test_get_pages(content):
    assert get_titles() == ["Nested", "Top"]
    assert get_titles("") == ["Top"]
    assert get_titles("a") == ["Nested"]


def test_get_pages_missing_directory(content):
    with pytest.raises(FileNotFoundError):
        get_content_index().get_pages("missing")


def test_unchanged_page_is_kept(content):
    first = get_content_index().get_pages("a")
    get_content_index().get_pages("")

    assert get_content_index().get_pages("a")[0] is first[0]
    assert first[0] in get_content_index().get_pages()


def test_changed_file(content):
    [nested] = get_content_index().get_pages("a")
    [top] = get_content_index().get_pages("")

    (content / "top.md").write_text("---\ntitle: Changed title\n---\n")

    assert get_titles() == ["Changed title", "Nested"]
    assert nested in get_content_index().get_pages()
    assert top not in get_content_index().get_pages()


def test_changed_file_with_same_size(content):
    get_titles()
    path = content / "top.md"
    mtime = path.stat().st_mtime_ns

    path.write_text(path.read_text().replace("Top", "New"))
    os.utime(path, ns=(mtime + 1_000_000_000, mtime + 1_000_000_000))

    assert get_titles("") == ["New"]


def test_new_and_deleted_files(content):
    get_titles()

    (content / "new.md").write_text("---\ntitle: New\n---\n")
    (content / "top.md").unlink()

    assert get_titles("") == ["New"]
    assert get_titles() == ["Nested", "New"]


@pytest.mark.parametrize("directory", [None, ""])
def test_deleted_file_is_forgotten(content, directory):
    index = get_content_index()
    index.get_pages()
    (content / "top.md").unlink()

    index.get_pages(directory)

    assert [path.name for path in index._pages] == ["nested.md"]


def test_file_deleted_after_it_is_found(content):
    paths = [content / "gone.md", content / "top.md"]

    with patch("coltrane.content_index.get_content_paths", return_value=paths):
        assert get_titles() == ["Top"]


def test_draft_changes(content):
    get_titles()

    (content / "top.md").write_text("---\ntitle: Top\ndraft: true\n---\n")
    assert get_titles() == ["Nested"]

    (content / "top.md").write_text("---\ntitle: Top\ndraft: false\n---\n")
    assert get_titles() == ["Nested", "Top"]


def test_metadata_is_a_copy(content):
    [page] = get_content_index().get_pages("")
    metadata = page.metadata
    metadata["title"] = "Changed"
    metadata["tags"].append("two")

    assert page.metadata["title"] == "Top"
    assert page.metadata["tags"] == ["one"]


def test_lists_do_not_convert_markdown(content, convert):
    directory_contents({"request": StaticRequest("/")}, order_by="title")
    get_content_items()

    convert.assert_not_called()


def test_toc_is_converted_once(content, convert):
    template = engines.all()[0].from_string(
        "{% load coltrane_tags %}{% directory_contents as contents %}"
        "{% for content in contents %}{{ content.toc }}{% endfor %}"
    )
    context = {"request": StaticRequest("/")}

    first = template.render(context)

    assert '<a href="#heading">' in first
    assert template.render(context) == first
    assert convert.call_count == 1


def test_toc_without_headings(content):
    [metadata] = directory_contents({"request": StaticRequest("/")}, directory="a")

    assert metadata["toc"] is None
    assert metadata.get("toc") == None  # noqa: E711 - a lazy object


def test_content_item_html(content):
    [item] = [item for item in get_content_items() if item.relative_url == "/top"]

    assert "Heading</h1>" in item.html


def test_sites_have_their_own_pages(two_sites):
    for folder in ["a", "b"]:
        [page] = get_content_index(two_sites[folder]).get_pages()

        assert folder in page.html


def test_index_is_kept(content):
    assert get_content_index() is get_content_index()

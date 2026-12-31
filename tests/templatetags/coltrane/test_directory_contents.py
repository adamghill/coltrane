from pathlib import Path
from unittest.mock import ANY

from django.utils.safestring import SafeString

from coltrane.renderer import StaticRequest
from coltrane.templatetags.coltrane_tags import directory_contents


def test_directory_contents(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content").mkdir()
    (tmp_path / "content/test.md").write_text("test data")

    context = {"request": StaticRequest("/")}
    expected = [
        {
            "template": "coltrane/content.html",
            "toc": ANY,
            "slug": "test",
            "now": ANY,
        }
    ]
    actual = directory_contents(context)

    assert actual == expected


def test_directory_contents_subdirectory_content(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content").mkdir()
    (tmp_path / "content/test1").mkdir()
    (tmp_path / "content/test1/test2.md").write_text("test data")

    context = {"request": StaticRequest("/test1")}
    expected = [
        {
            "template": "coltrane/content.html",
            "toc": ANY,
            "slug": "test1/test2",
            "now": ANY,
        }
    ]
    actual = directory_contents(context)

    assert actual == expected


def test_directory_contents_index_not_included(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content").mkdir()
    (tmp_path / "content/test").mkdir()
    (tmp_path / "content/test/index.md").write_text("index")

    context = {"request": StaticRequest("/test")}
    expected = []
    actual = directory_contents(context)

    assert actual == expected


def test_directory_contents_explicit_directory(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content").mkdir()
    (tmp_path / "content/test").mkdir()
    (tmp_path / "content/test/test.md").write_text("index")

    context = {"request": StaticRequest("/")}
    expected = [
        {
            "template": "coltrane/content.html",
            "toc": ANY,
            "slug": "test/test",
            "now": ANY,
        }
    ]
    actual = directory_contents(context, directory="test")

    assert actual == expected


def test_directory_contents_title(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content").mkdir()
    (tmp_path / "content/test.md").write_text(
        """---
title: this is a title
---

index
"""
    )

    context = {"request": StaticRequest("/")}
    expected = [
        {
            "template": "coltrane/content.html",
            "toc": ANY,
            "slug": "test",
            "title": "this is a title",
            "now": ANY,
        }
    ]
    actual = directory_contents(context)

    assert actual == expected


def test_directory_contents_safe_string_subdirectory_content(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content").mkdir()
    (tmp_path / "content/test1").mkdir()
    (tmp_path / "content/test1/test2.md").write_text("test data")

    context = {"request": StaticRequest("/test1")}
    expected = [
        {
            "template": "coltrane/content.html",
            "toc": ANY,
            "slug": "test1/test2",
            "now": ANY,
        }
    ]
    actual = directory_contents(context, directory=SafeString("test1"))

    assert actual == expected


def test_directory_contents_exclude(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content").mkdir()
    (tmp_path / "content/test.md").write_text("test data")
    (tmp_path / "content/another-test.md").write_text("another test")

    context = {"request": StaticRequest("/")}
    expected = [
        {
            "template": "coltrane/content.html",
            "toc": ANY,
            "slug": "test",
            "now": ANY,
        }
    ]
    actual = directory_contents(context, exclude="another-test")

    assert actual == expected


def test_directory_contents_exclude_with_slash(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content").mkdir()
    (tmp_path / "content/test.md").write_text("test data")
    (tmp_path / "content/another-test.md").write_text("another test")

    context = {"request": StaticRequest("/")}
    expected = [
        {
            "template": "coltrane/content.html",
            "toc": ANY,
            "slug": "test",
            "now": ANY,
        }
    ]
    actual = directory_contents(context, exclude="/another-test")

    assert actual == expected


def test_directory_contents_exclude_with_comma_delimited_string(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content").mkdir()
    (tmp_path / "content/test.md").write_text("test data")
    (tmp_path / "content/another-test.md").write_text("another test")
    (tmp_path / "content/yet-more-test.md").write_text("another test")

    context = {"request": StaticRequest("/")}
    expected = [
        {
            "template": "coltrane/content.html",
            "toc": ANY,
            "slug": "test",
            "now": ANY,
        }
    ]
    actual = directory_contents(context, exclude="/another-test , yet-more-test")

    assert actual == expected


def test_directory_contents_order_by(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content").mkdir()
    (tmp_path / "content/test.md").write_text("test data")
    (tmp_path / "content/another-test.md").write_text("another test")
    (tmp_path / "content/yet-more-test.md").write_text("another test")

    context = {"request": StaticRequest("/")}
    expected = [
        {
            "template": "coltrane/content.html",
            "toc": None,
            "slug": "another-test",
            "now": ANY,
        },
        {
            "template": "coltrane/content.html",
            "toc": None,
            "slug": "test",
            "now": ANY,
        },
        {
            "template": "coltrane/content.html",
            "toc": None,
            "slug": "yet-more-test",
            "now": ANY,
        },
    ]
    actual = directory_contents(context, order_by="slug")

    assert actual == expected


def test_directory_contents_order_by_reversed(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content").mkdir()
    (tmp_path / "content/test.md").write_text("test data")
    (tmp_path / "content/another-test.md").write_text("another test")
    (tmp_path / "content/yet-more-test.md").write_text("another test")

    context = {"request": StaticRequest("/")}
    expected = [
        {
            "template": "coltrane/content.html",
            "toc": None,
            "slug": "yet-more-test",
            "now": ANY,
        },
        {
            "template": "coltrane/content.html",
            "toc": None,
            "slug": "test",
            "now": ANY,
        },
        {
            "template": "coltrane/content.html",
            "toc": None,
            "slug": "another-test",
            "now": ANY,
        },
    ]
    actual = directory_contents(context, order_by="-slug")

    assert actual == expected


def test_directory_contents_draft_not_included(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content").mkdir()
    (tmp_path / "content/test1.md").write_text("---\ndraft: true\n---\ntest data")
    (tmp_path / "content/test2.md").write_text("---\ndraft: false\n---\ntest data")

    actual = directory_contents({"request": StaticRequest("/")})

    assert [content["slug"] for content in actual] == ["test2"]


def test_directory_contents_nested_directory_not_included(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content/a/b").mkdir(parents=True)
    (tmp_path / "content/a/top.md").write_text("top")
    (tmp_path / "content/a/b/deep.md").write_text("deep")

    actual = directory_contents({"request": StaticRequest("/")}, directory="a")

    assert [content["slug"] for content in actual] == ["a/top"]


def test_directory_contents_nested_directory_with_same_file_name(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content/a/b").mkdir(parents=True)
    (tmp_path / "content/a/deep.md").write_text("not nested")
    (tmp_path / "content/a/b/deep.md").write_text("nested")

    actual = directory_contents({"request": StaticRequest("/")}, directory="a")

    assert [content["slug"] for content in actual] == ["a/deep"]


def test_directory_contents_root_without_nested_directories(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content/a").mkdir(parents=True)
    (tmp_path / "content/top.md").write_text("top")
    (tmp_path / "content/a/nested.md").write_text("nested")

    actual = directory_contents({"request": StaticRequest("/")})

    assert [content["slug"] for content in actual] == ["top"]


def test_directory_contents_trailing_slash(settings, tmp_path: Path):
    settings.BASE_DIR = tmp_path
    (tmp_path / "content/a").mkdir(parents=True)
    (tmp_path / "content/a/one.md").write_text("one")
    (tmp_path / "content/a/two.md").write_text("two")

    actual = directory_contents({"request": StaticRequest("/a/")}, exclude="a/two")

    assert [content["slug"] for content in actual] == ["a/one"]

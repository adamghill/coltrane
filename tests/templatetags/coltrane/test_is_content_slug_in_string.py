import pytest
from typeguard import suppress_type_checks

from coltrane.templatetags.coltrane_tags import _is_content_slug_in_string


def test_is_content_slug_in_string():
    with suppress_type_checks(), pytest.raises(TypeError) as e:
        _is_content_slug_in_string("content-slug", 1)  # type: ignore

    assert e.exconly() == "TypeError: Slugs must be a string"

import re

import pytest

from tests.management.commands.build_command.test_static_files import APP, _run, _write_files


@pytest.mark.parametrize(
    ("output", "args"),
    [
        ("output", []),
        ("public", ["--output", "public"]),
    ],
)
def test_build_hashed_static_files(tmp_path, output, args):
    _write_files(
        tmp_path,
        {
            "app.py": APP,
            "content/index.md": "{% site_static 'css/site.css' %}",
            "content/compressed.md": "---\ntemplate: compressed.html\n---\ntest",
            "templates/compressed.html": (
                '{% compress css %}<link rel="stylesheet" href="{% site_static \'css/site.css\' %}">{% endcompress %}'
            ),
            "static/css/site.css": "body { color: red; }",
        },
    )

    _run(tmp_path, "app.py", "build", *args)

    output_dir = tmp_path / output
    match = re.search(
        r"/static/static/css/site\.[0-9a-f]+\.css", (output_dir / "index.html").read_text()
    )

    assert match
    assert (output_dir / match[0].removeprefix("/")).exists()
    assert (output_dir / "static" / "staticfiles.json").exists()

    match = re.search(
        r"/static/CACHE/css/[^\"]+\.css", (output_dir / "compressed" / "index.html").read_text()
    )

    assert match
    assert "red" in (output_dir / match[0].removeprefix("/")).read_text()

    # Nothing is written to the default directory when there is a different one
    assert (tmp_path / "output").exists() == (output == "output")

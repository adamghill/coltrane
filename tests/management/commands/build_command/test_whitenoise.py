import re

from tests.management.commands.build_command.test_static_files import APP, _run, _write_files


def test_build_hashed_static_files(tmp_path):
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

    _run(tmp_path, "app.py", "build")

    output_dir = tmp_path / "output"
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

import os
import re
import subprocess
import sys

import pytest

APP = """
from coltrane import initialize, run

wsgi = initialize(SECRET_KEY="this-is-a-secret")

if __name__ == "__main__":
    run()
"""


def _write_files(base_dir, files):
    for name, text in files.items():
        path = base_dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def _run(cwd, app, *args):
    """Run `app.py` in its own process, because the static files settings depend on the command in `argv`."""

    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(("COLTRANE_", "DJANGO_"))
    }
    env["COLTRANE_SITE_URL"] = "http://localhost"

    result = subprocess.run(
        [sys.executable, app, *args], cwd=cwd, env=env, capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr


def _get_css_files(output_dir):
    return sorted(path.relative_to(output_dir).as_posix() for path in output_dir.rglob("site.css"))


@pytest.mark.parametrize("folder", ["project", "sites/project"])
def test_build_standalone_static_files(tmp_path, folder):
    # The same layout as `coltrane create`
    project_dir = tmp_path / folder
    base_dir = project_dir / "site"
    _write_files(
        base_dir,
        {
            "app.py": APP,
            "coltrane.toml": "",
            "content/index.md": "{% site_static 'css/site.css' %}",
            "static/css/site.css": "body {}",
        },
    )

    # Build more than once to make sure that the output directory is not copied into itself
    for _ in range(2):
        _run(project_dir, "site/app.py", "build", "--force")

        assert _get_css_files(base_dir / "output") == ["static/static/css/site.css"]

    # The URL in the HTML is where the file is, which has a hash if `whitenoise` is installed
    html = (base_dir / "output" / "index.html").read_text()
    match = re.search(r"/static/static/css/site(\.[0-9a-f]+)?\.css", html)

    assert match
    assert (base_dir / "output" / match[0].removeprefix("/")).exists()


def test_collectstatic_custom_sites(tmp_path):
    base_dir = tmp_path / "sites"
    _write_files(
        base_dir,
        {
            "app.py": APP,
            "coltrane.toml": '[[sites]]\nfolder = "a"\nhosts = ["a.com"]\n[[sites]]\nfolder = "b"\nhosts = ["*"]\n',
            "a/static/site.css": "a {}",
            "b/static/site.css": "b {}",
        },
    )

    _run(base_dir, "app.py", "collectstatic", "--noinput")

    assert _get_css_files(base_dir / "output") == [
        "static/a/static/site.css",
        "static/b/static/site.css",
    ]

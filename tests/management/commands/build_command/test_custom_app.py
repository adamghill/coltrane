from tests.management.commands.build_command.test_static_files import (
    APP,
    _get_css_files,
    _run,
    _write_files,
)

BUILD_COMMAND = """
from pathlib import Path

from coltrane.management.commands.build import Command as BuildCommand


class Command(BuildCommand):
    def handle(self, *args, **options):
        super().handle(*args, **options)
        Path("custom-build.txt").write_text("custom build")
"""


def test_build_custom_app_overrides_default_apps(tmp_path):
    _write_files(
        tmp_path,
        {
            "app.py": APP.replace("initialize(", 'initialize(INSTALLED_APPS=["custom"], '),
            "content/index.md": "test",
            "static/css/site.css": "body {}",
            "custom/__init__.py": "",
            "custom/management/__init__.py": "",
            "custom/management/commands/__init__.py": "",
            "custom/management/commands/build.py": BUILD_COMMAND,
            "custom/static/custom/site.css": "p {}",
            "custom/templates/coltrane/content.html": "custom template {{ content }}",
        },
    )

    _run(tmp_path, "app.py", "build")

    assert (tmp_path / "custom-build.txt").exists()
    assert "custom template <p>test</p>" in (tmp_path / "output" / "index.html").read_text()

    # The static files of the site and the app are both collected
    assert _get_css_files(tmp_path / "output") == [
        "static/custom/site.css",
        "static/static/css/site.css",
    ]

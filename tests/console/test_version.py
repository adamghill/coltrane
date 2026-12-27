from importlib.metadata import version

from click.testing import CliRunner

from coltrane.console import cli


def test_version():
    result = CliRunner().invoke(cli, ["--version"])

    assert result.exit_code == 0
    assert version("coltrane") in result.output

from contextlib import redirect_stdout
from io import StringIO

from dj_cinch.exceptions import OfflineGenerationError
from dj_cinch.management.commands.compress import Command
from django.core.management import call_command

from coltrane.config.settings import get_config


class CompressCommand(Command):
    """The `compress` management command from `dj-cinch` for custom sites.

    This is not in `management/commands` because it would replace the command in every Django project that has
    `coltrane` in `INSTALLED_APPS`.
    """

    def get_backends(self):
        """Skip the engine for the shared templates if no site uses it.

        Every site's engine also has the shared templates, but only those engines know the site for `site_static`.
        """

        engine_names = {site.engine_name for site in get_config().sites}

        return [backend for backend in super().get_backends() if backend.name in engine_names]


def compress(argv: list[str] | None = None) -> str:
    """Compress the files in all templates and return what happened. Uses the options in `argv`, if there are any."""

    stdout = StringIO()

    try:
        # The command writes to stdout directly
        with redirect_stdout(stdout):
            if argv:
                CompressCommand().run_from_argv(argv)
            else:
                call_command(CompressCommand(), verbosity=1)
    except OfflineGenerationError as e:
        if "No 'compress' template tags found in templates." in str(e):
            return "No compress blocks found"

        raise

    return stdout.getvalue().replace("Compressing... done\n", "").strip()

import logging
from pathlib import Path
from typing import TYPE_CHECKING

from django.template.library import InvalidTemplateLibrary, import_library

from coltrane.module_finder import is_dj_angles_installed

if TYPE_CHECKING:
    from coltrane.config.coltrane import Config

logger = logging.getLogger(__name__)


class TemplatesConfigurator:
    def __init__(self, config: "Config", *args, **kwargs):  # noqa: ARG002
        self.config = config

    def _get_template_tag_module_name(self, file: Path) -> str:
        """
        Get a dot notation module name if a particular file path is a template tag.
        """

        base_dir = self.config.base_dir

        # TODO: Cleaner way to convert a string path to a module dot notation?
        module_name = str(file)

        if str(base_dir) != ".":
            module_name = module_name.replace(str(base_dir), "")

        module_name = module_name.replace("/", ".")

        if module_name.startswith("."):
            module_name = module_name[1:]

        if module_name.endswith(".py"):
            module_name = module_name[:-3]
        else:
            raise InvalidTemplateLibrary()

        import_library(module_name)

        return module_name

    def _get_template_tags(self, templatetags_dir: Path) -> list[str]:
        """
        Get the module names of the template tags in a directory.
        """

        template_tags = []

        for template_tag_path in templatetags_dir.rglob("*.py"):
            if template_tag_path.is_file():
                try:
                    template_tags.append(self._get_template_tag_module_name(template_tag_path))
                except InvalidTemplateLibrary as e:
                    logger.debug(e)

        return template_tags

    def _get_engine_settings(self, *, name: str, backend: str, directories: list[Path]) -> dict:
        """
        Get the settings for an engine that uses the `templates` and `templatetags` in the directories.
        """

        template_tags = []

        # The first directory with a template wins, but the last template tag with the same name does
        for directory in reversed(directories):
            template_tags.extend(self._get_template_tags(directory / "templatetags"))

        engine_settings: dict = {
            "BACKEND": backend,
            "NAME": name,
            "APP_DIRS": True,
            "DIRS": [directory / "templates" for directory in directories],
            "OPTIONS": {
                "builtins": [
                    "django.contrib.humanize.templatetags.humanize",
                    "django.templatetags.static",
                    "coltrane.templatetags.coltrane_tags",
                    *template_tags,
                ],
                "context_processors": [
                    "django.template.context_processors.request",
                    "django.template.context_processors.debug",
                    "django.template.context_processors.static",
                    "coltrane.context_processors.coltrane",
                ],
            },
        }

        if is_dj_angles_installed():
            del engine_settings["APP_DIRS"]

            loaders: list = [
                "dj_angles.template_loader.Loader",
                "django.template.loaders.filesystem.Loader",
                "django.template.loaders.app_directories.Loader",
            ]

            if not self.config.is_debug:
                loaders = [("django.template.loaders.cached.Loader", loaders)]

            engine_settings["OPTIONS"]["loaders"] = loaders

        return engine_settings

    def get_settings(self) -> list[dict]:
        """
        Gets default template settings, including templates and built-in template tags.

        The first engine has the shared templates. Each custom site also gets its own engine.
        """

        base_dir = self.config.base_dir
        custom_sites = [site for site in self.config.sites if site.is_custom]

        if not custom_sites:
            return [
                self._get_engine_settings(
                    name="django",
                    backend="django.template.backends.django.DjangoTemplates",
                    directories=[base_dir],
                )
            ]

        return [
            self._get_engine_settings(
                name="django",
                backend="coltrane.template_engines.SharedTemplates",
                directories=[base_dir],
            ),
            *(
                self._get_engine_settings(
                    name=site.engine_name,
                    backend="coltrane.template_engines.SiteTemplates",
                    directories=[base_dir / site.folder, base_dir],
                )
                for site in custom_sites
            ),
        ]

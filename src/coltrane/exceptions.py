class ColtraneConfigParseError(Exception):
    pass


class ColtraneSettingError(Exception):
    """A setting is in the wrong place, or in more than one place."""


class MissingSiteError(Exception):
    """The site is needed, but there is no request to get it from."""

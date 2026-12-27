"""Test matrix: py3.11-3.15 x django 5.2/6.0/6.1.

nox -s tests        # the whole supported matrix
nox -s tests-3.13   # one interpreter, all django versions
nox -s lint
"""

import nox

nox.options.default_venv_backend = "uv"

# (python, django) pairs Django itself supports
_MATRIX = {
    "3.11": ["django>=5.2,<6.0"],
    "3.12": ["django>=5.2,<6.0", "django>=6.0,<6.1", "django>=6.1,<7.0"],
    "3.13": ["django>=5.2,<6.0", "django>=6.0,<6.1", "django>=6.1,<7.0"],
    "3.14": ["django>=5.2,<6.0", "django>=6.0,<6.1", "django>=6.1,<7.0"],
    "3.15": ["django>=6.1,<7.0"],
}
_DJANGOS = sorted({d for v in _MATRIX.values() for d in v})


@nox.session(python=list(_MATRIX))
@nox.parametrize("django", _DJANGOS)
def tests(session, django):
    if django not in _MATRIX[session.python]:
        session.skip(f"django {django} doesn't support python {session.python}")
    session.install("-e", ".", "--group", "dev", django)
    session.run("pytest", *session.posargs)


@nox.session
def lint(session):
    session.install("ruff")
    session.run("ruff", "check", "src", "tests", "conftest.py", "noxfile.py")
    session.run("ruff", "format", "--check", "src", "tests", "conftest.py", "noxfile.py")

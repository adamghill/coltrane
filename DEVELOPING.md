# Developing

This library follows [django-lib-conventions](https://github.com/adamghill/django-lib-conventions).
Check it out beside this repo to get the `release` recipe and the Claude Code hooks.

## Initial setup

1. Install [`uv`](https://docs.astral.sh/uv/) and [`just`](https://just.systems/man/en/packages.html)
1. `just sync` to set up `.venv` and the git hooks
1. `just check` to lint, type-check and test

`just --list` shows the other recipes.

## Release

1. Add the notes to `CHANGELOG.md` under `## Unreleased`
1. `just test-slow && just matrix && just docs-build`
1. `just release X.Y.Z` to set the version, commit and tag
1. `git push origin main X.Y.Z`, which publishes to PyPI and creates the GitHub release

Versions are `X.Y.Z`: `just release` and `release.yml` don't support release candidates.

# :gear: Central CI/CD Workflows

[![GitHub Actions](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)](https://docs.github.com/en/actions)
[![Python tests](https://img.shields.io/badge/helper%20tests-Python%203.11-blue?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Validate helpers](https://github.com/KolyaMetallist/nabazhenov-ci-cd-workflows/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/KolyaMetallist/nabazhenov-ci-cd-workflows/actions/workflows/validate.yml)
[![License](https://img.shields.io/badge/license-Apache%202.0-green.svg?style=flat-square)](LICENSE)

Reusable GitHub Actions workflows for the `personal-vault-organizer` and
`telegram-search-mcp` repositories.

## :test_tube: Python tests

In the calling repository, create `.github/workflows/tests.yml`:

```yaml
name: Tests
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  workflow_dispatch:
jobs:
  tests:
    uses: KolyaMetallist/nabazhenov-ci-cd-workflows/.github/workflows/python-tests.yml@main
    with:
      project_type: requirements
```

`requirements` installs `requirements.txt`, compile-checks `scripts/` and
`bin/vault`, and runs `unittest` against `tests/`. Set `python_versions` to a
JSON array to override the default `["3.11", "3.12", "3.13"]`.

For `telegram-search-mcp`, set `project_type: pyproject`. This reads
`requires-python` from `pyproject.toml`, uses uv to enumerate stable installable
Python versions, installs `.[pdf,dev]`, and runs pytest.

## :package: Releases

The calling repository must have a Keep a Changelog `CHANGELOG.md` and an
existing tag. Its `.github/workflows/release.yml` can be:

```yaml
name: Release
on:
  push:
    tags: ["v*"]
  workflow_dispatch:
    inputs:
      tag:
        description: Existing tag to release
        required: true
        type: string
permissions:
  contents: write
jobs:
  release:
    uses: KolyaMetallist/nabazhenov-ci-cd-workflows/.github/workflows/release.yml@main
    with:
      tag: ${{ inputs.tag || github.ref_name }}
    permissions:
      contents: write
```

The workflow extracts the matching changelog section; if none exists, GitHub
generates release notes. The tag must already exist.

## :label: Automatic tags

For a project with `[project].version` in `pyproject.toml`, the caller can
dispatch its release workflow after a version bump:

```yaml
name: Auto Tag on Version Bump
on:
  push:
    branches: [main]
  workflow_dispatch:
permissions:
  contents: write
  actions: write
jobs:
  auto-tag:
    uses: KolyaMetallist/nabazhenov-ci-cd-workflows/.github/workflows/auto-tag.yml@main
    permissions:
      contents: write
      actions: write
```

The caller must define the `release.yml` dispatch input shown above. A tag
created with `GITHUB_TOKEN` does not trigger a tag-push workflow, so auto-tag
explicitly dispatches the caller's release workflow. An existing tag without a
release is reused.

> [!WARNING]
> The workflows and their helper scripts are both resolved from `main`.
> Changes to `main` therefore affect all callers immediately.

## :white_check_mark: Local validation

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q .github/scripts tests
```

## :handshake: Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md) for development and validation guidance.
This project is licensed under the [Apache License 2.0](LICENSE).

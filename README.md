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

Every caller declares its supported Python range in `pyproject.toml`:

```toml
[project]
requires-python = ">=3.11,<3.14"
```

The workflow reads that PEP 440 range and builds a matrix of all stable,
installable CPython minor versions whose latest patch satisfies it. A missing
upper bound means the matrix continues through the newest stable version uv can
install. There is no hard-coded Python version list.

`project_type: requirements` still installs `requirements.txt`, compile-checks
`scripts/` and `bin/vault`, and runs `unittest` against `tests/`; it also needs
the `pyproject.toml` range declaration above.

For packaged projects, set `project_type: pyproject`. This installs the project
and selected optional dependencies with uv, then runs pytest. The `extras`
input defaults to `dev`; for example, `telegram-search-mcp` uses
`extras: pdf,dev`, and `personal-vault-organizer` uses `extras: recognition,dev`.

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

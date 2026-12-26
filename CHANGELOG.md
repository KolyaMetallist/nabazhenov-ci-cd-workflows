# Changelog

All notable changes are documented here using the
[Keep a Changelog](https://keepachangelog.com/en/1.0.0/) format.

## [Unreleased]

### Added

- Apache License 2.0 and contribution guidance.
- Reusable Python testing workflows for requirements and pyproject projects.
- Python test matrices now use all installable stable CPython minor versions matched by the caller's `project.requires-python` range, including its configured upper bound.
- Reusable GitHub release and pyproject version-based auto-tag workflows.
- Helpers for Python matrix generation and changelog release notes.
- Local helper tests and a workflow to run them.

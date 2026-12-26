"""Tests for the reusable workflow helpers."""

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / ".github" / "scripts"


def load_script(name: str):
    """Load a workflow helper by file name."""
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


matrix = load_script("compute_python_matrix")
changelog = load_script("extract_changelog")


class HelperTests(unittest.TestCase):
    """Exercise helper behavior against representative inputs."""

    def test_extracts_only_requested_release(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "CHANGELOG.md"
            path.write_text(
                "# Changelog\n\n## [Unreleased]\n\nNew work\n\n"
                "## [0.2.0] - 2026-01-01\n\n### Added\n\n- Feature\n\n"
                "## [0.1.0] - 2025-01-01\n\n- Old\n\n"
                "[0.1.0]: https://example.com\n",
                encoding="utf-8",
            )
            self.assertEqual(changelog.extract_notes(path, "v0.2.0"), "### Added\n\n- Feature")
            self.assertEqual(changelog.extract_notes(path, "v1.0.0"), "")

    def test_matrix_filters_versions_below_floor(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "pyproject.toml").write_text(
                '[project]\nrequires-python = ">=3.10"\n', encoding="utf-8"
            )
            floor = matrix.read_min_version(folder / "pyproject.toml")
            output = folder / "output"
            with (
                patch.object(matrix, "fetch_installable_minors", return_value=[(3, 9), (3, 10), (3, 11)]),
                patch.dict(os.environ, {"GITHUB_OUTPUT": str(output)}),
                patch.object(matrix, "read_min_version", return_value=floor),
            ):
                self.assertEqual(matrix.main(), 0)
            self.assertEqual(json.loads(output.read_text().split("=", 1)[1]), ["3.10", "3.11"])

    def test_requires_python_must_exist(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "pyproject.toml"
            path.write_text("[project]\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                matrix.read_min_version(path)


if __name__ == "__main__":
    unittest.main()

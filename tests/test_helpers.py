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

    def test_matrix_uses_project_floor_and_exclusive_maximum(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "pyproject.toml").write_text(
                '[project]\nrequires-python = ">=3.10,<3.13"\n', encoding="utf-8"
            )
            specifiers = matrix.read_python_specifiers(folder / "pyproject.toml")
            output = folder / "output"
            with (
                patch.object(
                    matrix,
                    "fetch_installable_versions",
                    return_value=[
                        (3, 9, 13),
                        (3, 10, 14),
                        (3, 11, 9),
                        (3, 12, 8),
                        (3, 13, 0),
                    ],
                ),
                patch.dict(os.environ, {"GITHUB_OUTPUT": str(output)}),
                patch.object(matrix, "read_python_specifiers", return_value=specifiers),
            ):
                self.assertEqual(matrix.main(), 0)
            self.assertEqual(
                json.loads(output.read_text().split("=", 1)[1]),
                ["3.10", "3.11", "3.12"],
            )

    def test_matrix_respects_excluded_minor(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "pyproject.toml").write_text(
                '[project]\nrequires-python = ">=3.10,<3.14,!=3.11.*"\n',
                encoding="utf-8",
            )
            specifiers = matrix.read_python_specifiers(folder / "pyproject.toml")
            output = folder / "output"
            with (
                patch.object(
                    matrix,
                    "fetch_installable_versions",
                    return_value=[(3, 10, 14), (3, 11, 9), (3, 12, 8), (3, 13, 0)],
                ),
                patch.dict(os.environ, {"GITHUB_OUTPUT": str(output)}),
                patch.object(matrix, "read_python_specifiers", return_value=specifiers),
            ):
                self.assertEqual(matrix.main(), 0)
            self.assertEqual(
                json.loads(output.read_text().split("=", 1)[1]),
                ["3.10", "3.12", "3.13"],
            )

    def test_matrix_with_open_upper_bound_uses_all_available_minors(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "pyproject.toml").write_text(
                '[project]\nrequires-python = ">=3.10"\n', encoding="utf-8"
            )
            specifiers = matrix.read_python_specifiers(folder / "pyproject.toml")
            output = folder / "output"
            with (
                patch.object(
                    matrix,
                    "fetch_installable_versions",
                    return_value=[(3, 10, 14), (3, 11, 9), (3, 12, 8)],
                ),
                patch.dict(os.environ, {"GITHUB_OUTPUT": str(output)}),
                patch.object(matrix, "read_python_specifiers", return_value=specifiers),
            ):
                self.assertEqual(matrix.main(), 0)
            self.assertEqual(
                json.loads(output.read_text().split("=", 1)[1]),
                ["3.10", "3.11", "3.12"],
            )

    def test_requires_python_must_exist(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "pyproject.toml"
            path.write_text("[project]\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                matrix.read_python_specifiers(path)

    def test_rejects_unsupported_requires_python_specifier(self):
        with self.assertRaises(ValueError):
            matrix.parse_python_specifiers(">=3.10,~=3.11.0rc1")


if __name__ == "__main__":
    unittest.main()

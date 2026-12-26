"""Compute the installable stable CPython matrix from requires-python."""

import json
import os
import re
import subprocess
import tomllib
from dataclasses import dataclass
from pathlib import Path

FINAL_RELEASE = re.compile(r"^\d+\.\d+\.\d+$")
SPECIFIER = re.compile(r"^(===|~=|==|!=|<=|>=|<|>)(\d+(?:\.\d+){1,2})(\.\*)?$")


@dataclass(frozen=True)
class PythonSpecifier:
    """A supported PEP 440 Python version constraint."""

    operator: str
    version: tuple[int, ...]
    wildcard: bool = False

    def accepts(self, candidate: tuple[int, int, int]) -> bool:
        """Return whether a stable CPython version satisfies this constraint."""
        target = self.version + (0,) * (3 - len(self.version))
        if self.wildcard:
            matches = candidate[: len(self.version)] == self.version
            return matches if self.operator == "==" else not matches
        if self.operator == "~=":
            upper = (
                (self.version[0] + 1, 0, 0)
                if len(self.version) == 2
                else (self.version[0], self.version[1] + 1, 0)
            )
            return candidate >= target and candidate < upper
        return {
            "===": candidate == target,
            "==": candidate == target,
            "!=": candidate != target,
            "<": candidate < target,
            "<=": candidate <= target,
            ">": candidate > target,
            ">=": candidate >= target,
        }[self.operator]


def parse_python_specifiers(value: str) -> list[PythonSpecifier]:
    """Parse common numeric PEP 440 specifiers used by `requires-python`.

    Args:
        value: Comma-separated Python version constraints.

    Returns:
        Parsed comparison and compatible-release constraints.

    Raises:
        ValueError: If a constraint is empty or outside the supported numeric syntax.
    """
    specifiers = []
    for raw in value.split(","):
        match = SPECIFIER.fullmatch(raw.strip())
        if not match:
            raise ValueError(f"Unsupported requires-python specifier: {raw!r}")
        operator, raw_version, wildcard = match.groups()
        if wildcard and operator not in {"==", "!="}:
            raise ValueError(f"Wildcard is not supported with {operator}: {raw!r}")
        specifiers.append(
            PythonSpecifier(
                operator=operator,
                version=tuple(int(part) for part in raw_version.split(".")),
                wildcard=bool(wildcard),
            )
        )
    return specifiers


def read_python_specifiers(pyproject_path: Path) -> list[PythonSpecifier]:
    """Read Python version constraints from a project's pyproject.toml."""
    with pyproject_path.open("rb") as file:
        pyproject = tomllib.load(file)
    requires_python = pyproject.get("project", {}).get("requires-python")
    if not isinstance(requires_python, str) or not requires_python.strip():
        raise ValueError("Could not find project.requires-python in pyproject.toml")
    return parse_python_specifiers(requires_python)


def fetch_installable_versions() -> list[tuple[int, int, int]]:
    """Return installable stable CPython versions listed by uv."""
    result = subprocess.run(
        ["uv", "python", "list", "--only-downloads", "--all-versions", "--output-format", "json"],
        capture_output=True,
        text=True,
        check=True,
    )
    entries = json.loads(result.stdout)
    return sorted(
        {
            tuple(int(part) for part in entry["version"].split("."))
            for entry in entries
            if entry.get("implementation", "cpython") == "cpython"
            and FINAL_RELEASE.match(entry["version"])
        }
    )


def main() -> int:
    """Write the Python version matrix to GITHUB_OUTPUT."""
    try:
        specifiers = read_python_specifiers(Path("pyproject.toml"))
    except (OSError, tomllib.TOMLDecodeError, ValueError) as exc:
        print(f"::error::{exc}")
        return 1

    latest_by_minor: dict[tuple[int, int], tuple[int, int, int]] = {}
    for version in fetch_installable_versions():
        minor = version[:2]
        latest_by_minor[minor] = max(version, latest_by_minor.get(minor, version))
    matrix = [
        f"{major}.{minor}"
        for (major, minor), version in sorted(latest_by_minor.items())
        if all(specifier.accepts(version) for specifier in specifiers)
    ]
    if not matrix:
        print("::error::No installable stable CPython versions match project.requires-python")
        return 1
    print(f"Matrix: {matrix}")
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as file:
            file.write(f"versions={json.dumps(matrix)}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

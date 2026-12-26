"""Compute the installable CPython matrix from a project's minimum version."""

import json
import os
import re
import subprocess
from pathlib import Path

FINAL_RELEASE = re.compile(r"^\d+\.\d+\.\d+$")


def read_min_version(pyproject_path: Path) -> tuple[int, int]:
    """Read the minimum Python version from pyproject.toml."""
    text = pyproject_path.read_text(encoding="utf-8")
    match = re.search(r'requires-python\s*=\s*"[^\d]*(\d+)\.(\d+)', text)
    if not match:
        raise ValueError("Could not find requires-python in pyproject.toml")
    return int(match.group(1)), int(match.group(2))


def fetch_installable_minors() -> list[tuple[int, int]]:
    """Return stable CPython minor versions listed by uv."""
    result = subprocess.run(
        ["uv", "python", "list", "--only-downloads", "--all-versions", "--output-format", "json"],
        capture_output=True,
        text=True,
        check=True,
    )
    entries = json.loads(result.stdout)
    return sorted(
        {
            tuple(int(part) for part in entry["version"].split(".")[:2])
            for entry in entries
            if FINAL_RELEASE.match(entry["version"])
        }
    )


def main() -> int:
    """Write the Python version matrix to GITHUB_OUTPUT."""
    floor = read_min_version(Path("pyproject.toml"))
    matrix = [
        f"{major}.{minor}"
        for major, minor in fetch_installable_minors()
        if major == floor[0] and (major, minor) >= floor
    ]
    if not matrix:
        print(f"::error::No installable Python versions found at or above {floor[0]}.{floor[1]}")
        return 1
    print(f"Matrix: {matrix}")
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as file:
            file.write(f"versions={json.dumps(matrix)}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

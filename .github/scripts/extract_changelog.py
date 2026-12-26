"""Extract release notes for a given git tag from CHANGELOG.md."""

import os
import re
from pathlib import Path


def extract_notes(changelog_path: Path, tag: str) -> str:
    """Return the matching Keep a Changelog section, or an empty string."""
    version = tag.removeprefix("v")
    text = changelog_path.read_text(encoding="utf-8")
    header = re.compile(rf"^## \[{re.escape(version)}\](?:\s*-.*)?$")
    collecting = False
    notes: list[str] = []
    for line in text.splitlines():
        if not collecting:
            if header.match(line):
                collecting = True
            continue
        if line.startswith("## [") or re.match(r"^\[[^\]]+\]:\s", line):
            break
        notes.append(line)
    return "\n".join(notes).strip()


def main() -> int:
    """Write release notes and report whether a matching section exists."""
    tag = os.environ["TAG"]
    content = extract_notes(Path("CHANGELOG.md"), tag)
    if content:
        Path("RELEASE_NOTES.md").write_text(content + "\n", encoding="utf-8")
    else:
        print(f"::warning::No CHANGELOG.md entry found for version {tag.removeprefix('v')}")
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as file:
            file.write(f"has_notes={'true' if content else 'false'}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

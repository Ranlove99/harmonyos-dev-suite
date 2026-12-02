#!/usr/bin/env python3
"""Package the harmonyos-dev-suite skill folder into a distributable .skill zip.

Unlike the upstream `harmony-next/scripts/package_skill.py`, this packager does
NOT require a git repository: the suite is assembled from a plain directory
tree, so `git rev-parse` has nothing to report. Build provenance is therefore
derived from the bundled sources instead.

Usage:
    python3 scripts/package_skill.py [output-dir]

The output is written as `<output-dir>/harmonyos-dev-suite.skill.zip` with the
skill folder preserved as the archive root directory.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path

SKILL_NAME = "harmonyos-dev-suite"

EXCLUDE_DIRS = {"__pycache__", "node_modules", ".git"}
EXCLUDE_GLOBS = {"*.pyc", "*.pyo"}
EXCLUDE_FILES = {".DS_Store"}


def should_exclude(rel_path: Path) -> bool:
    """Return True when a path must not be shipped in the archive."""
    if any(part in EXCLUDE_DIRS for part in rel_path.parts):
        return True
    name = rel_path.name
    if name in EXCLUDE_FILES:
        return True
    return any(fnmatch.fnmatch(name, pattern) for pattern in EXCLUDE_GLOBS)


def read_skill_version(skill_root: Path) -> str:
    text = (skill_root / "SKILL.md").read_text(encoding="utf-8")
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("version:"):
            return stripped.partition(":")[2].strip().strip('"')
    raise ValueError("Could not find metadata.version in SKILL.md")


def git_commit(path: Path) -> str | None:
    """Best-effort git commit for a bundled source tree, None when not a repo."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=path,
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip() or None


def directory_digest(skill_root: Path) -> str:
    """Stable sha256 over the shipped file set, used as a content fingerprint."""
    digest = hashlib.sha256()
    for path in sorted(skill_root.rglob("*")):
        if not path.is_file() or should_exclude(path.relative_to(skill_root)):
            continue
        digest.update(path.relative_to(skill_root).as_posix().encode("utf-8"))
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def build_info(skill_root: Path) -> dict[str, object]:
    arkui_root = skill_root / "hmos-arkui-develop-skill"
    harmony_root = skill_root / "harmony-next"
    return {
        "name": SKILL_NAME,
        "version": read_skill_version(skill_root),
        "builtAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "contentDigest": directory_digest(skill_root),
        "components": {
            "hmos-arkui-develop-skill": {
                "role": "ArkTS/ArkUI coding constraints and API quick reference",
                "source": "Ranlove99/harmonyos-app-expert",
                "git": git_commit(arkui_root),
            },
            "harmony-next": {
                "role": "HarmonyOS API offline snapshot and DevEco/emulator automation scripts",
                "source": "linhay/harmony-next.skills",
                "version": read_skill_version(harmony_root),
                "git": git_commit(harmony_root),
            },
            "references": {
                "role": "Build/install playbook and runtime pitfalls verified on a real device",
            },
        },
    }


def package_skill(skill_root: Path, output: Path) -> dict[str, object]:
    info = build_info(skill_root)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()

    count = 0
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(skill_root.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(skill_root)
            if should_exclude(rel):
                continue
            archive.write(path, (Path(skill_root.name) / rel).as_posix())
            count += 1
        archive.writestr(f"{skill_root.name}/BUILD_INFO.json", json.dumps(info, ensure_ascii=False, indent=2) + "\n")

    return {"output": str(output), "fileCount": count, "buildInfo": info}


def main() -> int:
    parser = argparse.ArgumentParser(description="Package the harmonyos-dev-suite skill.")
    parser.add_argument(
        "--skill-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Skill folder to package (default: parent of this script).",
    )
    parser.add_argument("--output-dir", type=Path, default=Path.cwd(), help="Directory for the .skill.zip.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable package metadata.")
    args = parser.parse_args()

    skill_root = args.skill_root.resolve()
    output = args.output_dir.resolve() / f"{SKILL_NAME}.skill.zip"
    payload = package_skill(skill_root, output)

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"Packaged {payload['output']} ({payload['fileCount']} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

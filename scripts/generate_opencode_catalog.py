#!/usr/bin/env python3
"""Build the OpenCode catalog from the skill files tracked by Git."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
INDEX = SKILLS / "index.json"


def entry(directory):
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z", "--", "SKILL.md", "references", "scripts", "assets"],
        cwd=directory,
    )
    files = sorted(tracked.decode().split("\0")[:-1])
    if "SKILL.md" not in files:
        raise SystemExit(f"Stage skills/{directory.name}/SKILL.md before generating the catalog")

    version = hashlib.sha256()
    for name in files:
        version.update(name.encode() + b"\0")
        version.update(hashlib.sha256((directory / name).read_bytes()).digest())

    return {"name": directory.name, "version": version.hexdigest()[:16], "files": files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if skills/index.json is stale")
    args = parser.parse_args()

    skills = [entry(path.parent) for path in sorted(SKILLS.glob("*/SKILL.md"))]
    catalog = json.dumps({"skills": skills}, indent=2) + "\n"
    if args.check:
        if not INDEX.exists() or INDEX.read_text() != catalog:
            raise SystemExit("Run python3 scripts/generate_opencode_catalog.py to update skills/index.json")
    else:
        INDEX.write_text(catalog)


if __name__ == "__main__":
    main()

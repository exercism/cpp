#!/usr/bin/env python3
"""Check that the files declared in an exercise's .meta/config.json really exist.

The paths in the "files" object (solution, test, example, editor, ...) are relative to
the exercise folder. This checker reads that object directly, resolves every path,
rejects paths that leave the exercise folder, and checks that every declared file exists.

Usage:
    python3 tools/course_checks/r20-t058.py [EXERCISE_DIR]

EXERCISE_DIR defaults to exercises/practice/crypto-square.
Exit code 0 means valid, 1 means invalid.
"""
import json
import sys
from pathlib import Path, PurePosixPath

REPO = Path(__file__).resolve().parents[2]
DEFAULT_EXERCISE = REPO / "exercises" / "practice" / "crypto-square"
REQUIRED_KEYS = ("solution", "test", "example")


def validate(exercise_dir):
    """Return a list of problems. An empty list means the metadata is valid."""
    exercise = Path(exercise_dir).resolve()
    config_path = exercise / ".meta" / "config.json"
    if not config_path.is_file():
        return [f"missing config file: {config_path}"]

    try:
        config = json.loads(config_path.read_text())
    except json.JSONDecodeError as err:
        return [f"config.json is not valid JSON: {err}"]

    files = config.get("files")
    if not isinstance(files, dict):
        return ["config.json has no 'files' object"]

    problems = []
    for key in REQUIRED_KEYS:
        if not files.get(key):
            problems.append(f"files.{key}: missing or empty")

    for key, entries in files.items():
        if not isinstance(entries, list):
            problems.append(f"files.{key}: must be a list of paths")
            continue
        for entry in entries:
            if not isinstance(entry, str) or not entry:
                problems.append(f"files.{key}: '{entry}' is not a valid path")
                continue
            parts = PurePosixPath(entry)
            if parts.is_absolute() or ".." in parts.parts:
                problems.append(f"files.{key}: '{entry}' escapes the exercise folder")
                continue
            resolved = (exercise / entry).resolve()
            try:
                resolved.relative_to(exercise)
            except ValueError:
                problems.append(f"files.{key}: '{entry}' escapes the exercise folder")
                continue
            if not resolved.is_file():
                problems.append(f"files.{key}: '{entry}' does not exist")
    return problems


def main(argv):
    exercise = Path(argv[1]) if len(argv) > 1 else DEFAULT_EXERCISE
    problems = validate(exercise)
    if problems:
        print(f"INVALID: {exercise}")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print(f"OK: every file declared in {exercise}/.meta/config.json exists inside the exercise")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
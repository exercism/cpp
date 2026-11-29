#!/usr/bin/env python3
"""Task R20-T058 (crypto-square): validate the metadata checker and the reference build.

Run from anywhere:  python3 work/R20-T058/check.py
Exits 0 only if every check passes. Any problem exits non-zero.

It checks that:
  1. the learner files are unchanged
  2. the real config.json passes tools/course_checks/r20-t058.py
  3. three deliberately invalid copies fail for the intended reason
     (missing reference, missing test, path outside the exercise)
  4. the reference passes every test, built in a temporary copy
     with -DEXERCISM_RUN_ALL_TESTS=ON, including the three named cases
  5. docs/maintenance/crypto-square.md names the real paths and the generated artifacts
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent  # work/R20-T058
REPO = HERE.parents[1]  # repository root
EXERCISE = REPO / "exercises" / "practice" / "crypto-square"
CHECKER = REPO / "tools" / "course_checks" / "r20-t058.py"
DOC = REPO / "docs" / "maintenance" / "crypto-square.md"
CMAKE_FLAG = "-DEXERCISM_RUN_ALL_TESTS=ON"
PASS_LINE = re.compile(r"All tests passed \((\d+) assertions? in (\d+) test cases?\)")

# If one is reported missing, copy the exact name from the list the error prints.
NAMED_CASES = [
    "empty plaintext results in an empty ciphertext",
    "normalization results in empty plaintext",
    "Lowercase",
]


class CheckError(Exception):
    """Raised when any check fails."""


def need(condition, message):
    if not condition:
        raise CheckError(message)


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def run_checker(exercise_dir):
    return run([sys.executable, str(CHECKER), str(exercise_dir)], REPO)


def count_enabled_cases(tests_toml):
    """Count the [uuid] sections in tests.toml that are not marked include = false."""
    count, enabled = 0, None
    for raw in tests_toml.read_text().splitlines():
        line = raw.strip()
        if re.fullmatch(r"\[[0-9a-fA-F-]{36}\]", line):
            if enabled:
                count += 1
            enabled = True
        elif re.fullmatch(r"include\s*=\s*false", line):
            enabled = False
    if enabled:
        count += 1
    return count


def save_tool_versions():
    lines = []
    for cmd in (["cmake", "--version"], ["g++", "--version"], [sys.executable, "--version"]):
        result = run(cmd, REPO)
        lines.append("$ " + " ".join(cmd))
        lines.append((result.stdout + result.stderr).strip())
        lines.append("")
    (HERE / "tool_versions.txt").write_text("\n".join(lines))


def check_metadata(files):
    """The real config passes; three invalid copies fail for the intended reason."""
    need(CHECKER.exists(), f"missing {CHECKER}")

    real = run_checker(EXERCISE)
    need(real.returncode == 0, f"the real metadata should pass but failed:\n{real.stdout}{real.stderr}")
    results = {"real_config": {"exit_code": real.returncode, "output": real.stdout.strip()}}

    reference_rel = files["example"][0]
    test_rel = files["test"][0]

    def delete_reference(copy, root):
        (copy / reference_rel).unlink()

    def delete_test(copy, root):
        (copy / test_rel).unlink()

    def add_outside_path(copy, root):
        (root / "outside.txt").write_text("this file exists, but outside the exercise\n")
        config_path = copy / ".meta" / "config.json"
        config = json.loads(config_path.read_text())
        config["files"]["example"].append("../outside.txt")
        config_path.write_text(json.dumps(config, indent=2))

    fixtures = [
        ("missing_reference", delete_reference,
         f"files.example: '{reference_rel}' does not exist"),
        ("missing_test", delete_test,
         f"files.test: '{test_rel}' does not exist"),
        ("outside_exercise", add_outside_path,
         "files.example: '../outside.txt' escapes the exercise folder"),
    ]
    for name, mutate, expected_text in fixtures:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            copy = root / EXERCISE.name
            shutil.copytree(EXERCISE, copy)
            mutate(copy, root)
            result = run_checker(copy)
        output = result.stdout + result.stderr
        need(result.returncode != 0, f"fixture '{name}' should be rejected but passed")
        need(
            expected_text in output,
            f"fixture '{name}' failed for the wrong reason. Wanted: {expected_text}\nGot:\n{output}",
        )
        results[name] = {"exit_code": result.returncode, "expected_reason": expected_text}
    return results


def build_and_test_reference(files, expected_cases):
    """Build the exercise in a temporary copy with the reference swapped in, then run its tests."""
    reference = {sol: EXERCISE / ex for sol, ex in zip(files["solution"], files["example"])}
    with tempfile.TemporaryDirectory() as tmp:
        # Keep the folder name: CMake names the test program after it.
        copy = Path(tmp) / EXERCISE.name
        shutil.copytree(EXERCISE, copy)  # copies dotfiles such as .meta and .docs too
        for name, source in reference.items():
            shutil.copyfile(source, copy / name)

        step = run(["cmake", "-S", ".", "-B", "build", CMAKE_FLAG], copy)
        need(step.returncode == 0, f"cmake configure failed:\n{step.stdout}{step.stderr}")

        step = run(["cmake", "--build", "build"], copy)
        need(step.returncode == 0, f"build failed:\n{step.stdout}{step.stderr}")

        exe = copy / "build" / EXERCISE.name
        need(exe.exists(), f"test program not found at {exe}")

        result = run([str(exe)], copy)
        output = result.stdout + result.stderr
        (HERE / "reference_test_output.txt").write_text(output)
        need(result.returncode == 0, f"tests failed (exit code {result.returncode}):\n{output}")

        match = PASS_LINE.search(output)
        need(match, f"could not find the 'All tests passed' summary:\n{output}")
        cases = int(match.group(2))
        need(cases > 0, "zero test cases ran")
        need(cases == expected_cases, f"expected {expected_cases} test cases but {cases} ran")

        listing = run([str(exe), "--list-test-names-only"], copy)
        names = [line.strip() for line in listing.stdout.splitlines() if line.strip()]
        named = {}
        for case in NAMED_CASES:
            need(case in names, f"named case '{case}' not found. Test names are: {names}")
            single = run([str(exe), case], copy)
            single_out = single.stdout + single.stderr
            found = PASS_LINE.search(single_out)
            need(
                single.returncode == 0 and found and int(found.group(2)) == 1,
                f"named case '{case}' did not pass on its own:\n{single_out}",
            )
            named[case] = "passed"

        return {
            "exit_code": result.returncode,
            "expected_cases": expected_cases,
            "actual_cases": cases,
            "assertions": int(match.group(1)),
            "named_cases": named,
        }


def check_doc(files):
    need(DOC.exists(), f"missing {DOC}")
    text = DOC.read_text()
    prefix = "exercises/practice/crypto-square/"
    for key in ("solution", "test", "example"):
        for rel in files[key]:
            need(prefix + rel in text, f"the maintenance doc must name {prefix + rel}")
    for command in ("python3 tools/course_checks/r20-t058.py", "python3 work/R20-T058/check.py"):
        need(command in text, f"the maintenance doc must show the command: {command}")
    need("generated" in text.lower(), "the maintenance doc must distinguish generated artifacts")


def main():
    config = json.loads((EXERCISE / ".meta" / "config.json").read_text())
    files = config["files"]

    # The learner stub and test files must stay exactly as they are in git.
    # (config.json may change, but only if the check proves a real mismatch.)
    protected = [str(EXERCISE / name) for name in files["solution"] + files["test"]]
    status = run(["git", "status", "--porcelain", "--", *protected], REPO)
    need(status.returncode == 0, f"git status failed: {status.stderr}")
    need(status.stdout.strip() == "", f"learner files were modified:\n{status.stdout}")

    toml_cases = count_enabled_cases(EXERCISE / ".meta" / "tests.toml")
    test_source = (EXERCISE / files["test"][0]).read_text()
    expected = len(re.findall(r"^\s*TEST_CASE\(", test_source, re.M))
    need(expected > 0, "found no TEST_CASE in the test file")
    if toml_cases != expected:
        print(f"NOTE: tests.toml lists {toml_cases} enabled cases but the test file has {expected}")

    save_tool_versions()
    metadata = check_metadata(files)
    build = build_and_test_reference(files, expected)
    check_doc(files)

    evidence = {
        "inputs": {
            "declared_files": files,
            "checker": str(CHECKER.relative_to(REPO)),
            "doc": str(DOC.relative_to(REPO)),
            "cmake_flag": CMAKE_FLAG,
        },
        "expected_cases": expected,
        "tests_toml_enabled": toml_cases,
        "metadata_checks": metadata,
        "reference_build": build,
    }
    (HERE / "evidence.json").write_text(json.dumps(evidence, indent=2))

    print("metadata: real config passed; " + ", ".join(
        f"{name} rejected" for name in metadata if name != "real_config"))
    print(f"reference: {build['actual_cases']} test cases ran "
          f"({build['assertions']} assertions), expected {build['expected_cases']}, "
          f"exit code {build['exit_code']}")
    print("named cases: " + ", ".join(f"{k} {v}" for k, v in build["named_cases"].items()))
    print("PASS: metadata checker, reference tests and maintenance doc all agree")


if __name__ == "__main__":
    try:
        main()
    except CheckError as err:
        print(f"FAIL: {err}")
        sys.exit(1)
    except OSError as err:
        print(f"FAIL: could not run a required tool or read a file: {err}")
        sys.exit(1)
        
# crypto-square maintenance

This note maps every file of the `crypto-square` practice exercise to its role, and gives
a command that checks the metadata is consistent.

## File-role map

| Path | Role |
|---|---|
| `exercises/practice/crypto-square/crypto_square.cpp` | Learner stub (the `solution` file). Must stay unsolved. |
| `exercises/practice/crypto-square/crypto_square.h` | Learner stub header (the `solution` file). Must stay unsolved. |
| `exercises/practice/crypto-square/crypto_square_test.cpp` | The tests (the `test` file). |
| `exercises/practice/crypto-square/.meta/example.cpp` | Reference implementation (the `example` file). |
| `exercises/practice/crypto-square/.meta/example.h` | Reference header (the `example` file). |
| `exercises/practice/crypto-square/.meta/config.json` | Declares the files above in its `files` object. |
| `exercises/practice/crypto-square/.meta/tests.toml` | Which canonical test cases are enabled. Maintained with `configlet sync`. |
| `exercises/practice/crypto-square/.docs/instructions.md` | The problem description. |
| `exercises/practice/crypto-square/CMakeLists.txt` | Build definition. The test program is named after the exercise folder. |

The `files` object in `config.json` is the source of truth. Its paths are relative to the
exercise folder: `files.solution` lists the stub, `files.test` the tests, `files.example`
the reference, and `files.editor` (if present) extra files offered in the online editor.
Tools that need these files should read that object instead of guessing from file names.

## Generated artifacts

These are produced by running tools and are never edited by hand or committed to the exercise:

- the `build/` directory and the `crypto-square` test program created by CMake
- `work/R20-T058/` evidence files (`tool_versions.txt`, `evidence.json`, `reference_test_output.txt`), which are coursework evidence and stay out of any upstream PR
- `exercises/practice/crypto-square/.meta/tests.toml` is synced by `configlet`, so change it through that tool

## Reproducible validation

Check that every path declared in `config.json` exists inside the exercise and does not escape it:

```bash
python3 tools/course_checks/r20-t058.py
```

Exit code 0 means valid, 1 means invalid. The full course check, which also tests the
checker against broken fixtures and builds and runs the reference tests, is:

```bash
python3 work/R20-T058/check.py
```
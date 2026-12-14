# Trial 19 fresh CTest output roots

[Compiler issue #2231](https://github.com/wakairo/NewLang_Compiler/issues/2231) authorized a standalone launcher and compact reproduction. The inspected Compiler revision was [68e541f70ba39a0ef09000a675d9b9f2f0b444ee](https://github.com/wakairo/NewLang_Compiler/tree/68e541f70ba39a0ef09000a675d9b9f2f0b444ee). Its README documents a frontend-only CMake build and CTest entry point. Its top-level CMake file registers CTest cases with source paths, binaries and Python executables. The compact reproduction below uses a synthetic CTest case.

## Use with an owned scratch parent

Choose byte and inode headroom for the requested configure, build, and tests. Create an owned scratch parent with no group or world write access. Supply canonical executable directories from the approved local toolchain in search order. Include every directory containing a checked symlink’s target, if those targets are approved. The launcher replaces inherited `PATH`, checks the supplied names with `--require` and verifies that the launch executable resolves to an approved directory. It fails before starting the command if a requested tool or resource headroom is missing.

The front-end example below opts in to a separate build for the public `p930_ordinary_cli.integration` test. `SOURCE` and the tool directories are absolute paths. `RUN_PARENT` is an existing owned directory. Add `--tool-dir` for an approved Python installation when the approved Python is separate. Each invocation creates a new owner-only child directory.

```sh
python3 fresh-run.py \
  --root "$RUN_PARENT" \
  --tool-dir "$APPROVED_TOOLCHAIN_BIN" --tool-dir /usr/bin \
  --min-free-bytes "$REQUIRED_BYTES" --min-free-inodes "$REQUIRED_INODES" \
  --require cmake --require ctest --require make --require gcc-13 --require python3 \
  -- sh -c '
    cmake -S "$1" -B "$NEWLANG_BUILD_DIR" -G "Unix Makefiles" \
      -DCMAKE_BUILD_TYPE=Debug -DNEWLANG_FRONTEND_ONLY=ON \
      -DCMAKE_C_COMPILER=gcc-13 -DPython3_EXECUTABLE="$(command -v python3)" &&
    cmake --build "$NEWLANG_BUILD_DIR" --parallel 2 --target newlangc &&
    ctest --test-dir "$NEWLANG_BUILD_DIR" -j2 --timeout 60 --no-tests=error \
      -R "^p930_ordinary_cli[.]integration$" --output-on-failure
  ' sh "$SOURCE"
```

The launcher prints `NEWLANG_RUN_DIR`. The child starts in that new directory. CMake’s `-B` and CTest’s `--test-dir` point at `NEWLANG_BUILD_DIR`, so generated binaries, CMake state and CTest’s `Testing/Temporary` go inside the new run. Tests that accept an explicit output root can use `NEWLANG_OUTPUT_DIR`; the fixture below sets that at configure time. Tools that honor `TMPDIR`, `TMP` or `TEMP` use the new run’s temporary directory. Tests retain ordinary source and relative-import paths through the source tree. Explicit external output paths, hard-coded paths, and test-internal cache settings still follow the test configuration and ordinary filesystem permissions.

The launcher keeps the original combined stdout/stderr in `first.raw` and the exit status in `first.status`. It returns the child’s exit status, or 125 for a preflight failure. An initial capacity failure prints the diagnostic and returns 125 before allocating a run. Once allocated, the run’s raw log and status are retained on errors. `preflight.json` records capacity and verified resolution before launch. The launcher has no cleanup path.

## Reproduce the evidence

With an approved CMake/CTest installation, `make`, and `sh`, run:

```sh
python3 self-test.py --root "$RUN_PARENT" \
  --tool-dir "$APPROVED_CMAKE_BIN" --tool-dir /usr/bin
```

The self-test creates its own source, output, and logs below a fresh child of `RUN_PARENT`. It configures a no-language CMake project and runs the same `t19.same_name` test throughout, with at most two CTest workers and a 10-second per-test timeout. Running it again creates another self-test root.

## Initial measured Cloud execution

Python 3.12.14 and CMake/CTest 3.31.10. The wheel was installed in the owned scratch area after an initial temporary staging attempt returned ENOSPC. Shell initialization had independently returned ENOSPC before launch on the default overlay. A scoped scratch filesystem allowed the reproduction to proceed without deleting either run or any existing files.

| Check | Observed |
| --- | --- |
| Shared directory, first run | 0, 0.008 s |
| Shared directory, second run | 8, 0.007 s, “stale output already exists” |
| Launcher, first fresh root | 0, 0.074 s, 8,919,904,256 free bytes and 2,295,951 free inodes at preflight |
| Launcher, second fresh root | 0, 0.074 s, 8,919,048,192 free bytes and 2,295,724 free inodes at preflight |
| Approved PATH missing a prerequisite present on ambient PATH | 125 before dispatch |
| Child emits stdout/stderr and exits 73 | Exit 73 and an exact `stdout\nstderr\n` first log |
| Unsatisfiable byte limit and unsatisfiable inode limit | 125 for each before run allocation |
| Original fixture source, relative import, and two existing output files | Byte-for-byte unchanged |
| CMake cache, CTest log, and generated output | Present under each fresh root |

The self-test retained its automatically recorded logs and status files. SHA-256 from the original local records appears below. Public receipts omit local scratch and tool paths.

- Shared stale CTest raw: `445d164ffbb54399eabfb0c67e21c5b32d8509e54e5155d7e3da9fa6fd3cfd15`.
- First fresh run raw: `866ec13c879c9bb3467eb5866ff572554a271ded4411a2eb087a75d8f4b3f96b`.
- Second fresh run raw: `7f8e1d087a0d90ffe8d3a866c887c5167a41d2faca2389e6824b3c7ec071ae4f`.

[Compiler evidence and disk policy](https://github.com/wakairo/NewLang_Compiler/blob/68e541f70ba39a0ef09000a675d9b9f2f0b444ee/docs/NewLang_Evidence_Archive_and_Codex_Cloud_Disk_Policy.md)

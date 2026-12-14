#!/usr/bin/env python3
"""Verify the fresh-run launcher with a small, repeatable CTest fixture."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time


CMAKELISTS = """cmake_minimum_required(VERSION 3.28)
project(Trial19Fixture NONE)
include(CTest)
add_test(NAME t19.same_name COMMAND "${CMAKE_COMMAND}"
  "-DOUTPUT_DIR=${TRIAL19_OUTPUT}" -P "${CMAKE_CURRENT_SOURCE_DIR}/fixture.cmake")
"""

FIXTURE = """include("${CMAKE_CURRENT_LIST_DIR}/fixture-import.cmake")
if(EXISTS "${OUTPUT_DIR}/result.txt")
  message(FATAL_ERROR "stale output already exists")
endif()
if(NOT READ_ONLY_INPUT STREQUAL "original import")
  message(FATAL_ERROR "relative source import changed")
endif()
file(WRITE "${OUTPUT_DIR}/result.txt" "created exactly once\\n")
"""

RUN_CTEST = """
cmake -S "$1" -B "$NEWLANG_BUILD_DIR" -DBUILD_TESTING=ON \
  "-DTRIAL19_OUTPUT=$NEWLANG_OUTPUT_DIR" &&
ctest --test-dir "$NEWLANG_BUILD_DIR" -j2 --timeout 10 --no-tests=error \
  -R '^t19[.]same_name$' --output-on-failure
"""


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def observe(command, record, env):
    start = time.monotonic()
    result = subprocess.run(command, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, env=env, check=False,
                            timeout=50)
    elapsed = time.monotonic() - start
    with record.with_suffix(".raw").open("xb") as raw:
        raw.write(result.stdout)
    with record.with_suffix(".status").open("x") as status:
        status.write(f"{result.returncode}\n")
    return result, elapsed


def run_path(result):
    prefix = "NEWLANG_RUN_DIR="
    lines = result.stdout.decode().splitlines()
    require(bool(lines) and lines[0].startswith(prefix), "missing run directory")
    return Path(lines[0].removeprefix(prefix))


def inspect_result(run, expected_status, expected_output):
    require((run / "first.status").read_text() == f"{expected_status}\n", "wrong status file")
    raw = (run / "first.raw").read_bytes()
    require(expected_output in raw, "missing expected text in first.raw")
    return digest(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--tool-dir", required=True, action="append")
    args = parser.parse_args()
    work = Path(tempfile.mkdtemp(prefix="t19-self-test-", dir=args.root.resolve(strict=True)))
    print(f"SELF_TEST_ROOT={work}", flush=True)
    runs = work / "runs"
    source = work / "source"
    shared_build = work / "stale-build"
    shared_output = work / "stale-output"
    ambient_bin = work / "ambient-bin"
    for path in (runs, source, shared_output, ambient_bin):
        path.mkdir()
    (source / "CMakeLists.txt").write_text(CMAKELISTS)
    fixture = source / "fixture.cmake"
    fixture.write_text(FIXTURE)
    relative_import = source / "fixture-import.cmake"
    relative_import.write_text('set(READ_ONLY_INPUT "original import")\n')
    sentinel = shared_output / "sentinel.txt"
    sentinel.write_bytes(b"existing sentinel\n")
    missing_name = "newlang-trial19-missing-tool-2231"
    for tool in ("ctest", missing_name):
        shadow = ambient_bin / tool
        shadow.write_text("#!/bin/sh\nexit 99\n")
        shadow.chmod(0o700)
    allowed_path = os.pathsep.join(args.tool_dir)
    env = os.environ | {"PATH": allowed_path}
    fixture_files = (source / "CMakeLists.txt", fixture, relative_import, sentinel)
    originals = {path: path.read_bytes() for path in fixture_files}
    for tool in ("cmake", "ctest", "make", "sh"):
        require(shutil.which(tool, path=allowed_path) is not None, f"missing test tool: {tool}")

    config, _ = observe(
        ["cmake", "-S", str(source), "-B", str(shared_build), "-DBUILD_TESTING=ON",
         f"-DTRIAL19_OUTPUT={shared_output}"], work / "control-config", env,
    )
    require(config.returncode == 0, "control did not configure")
    ctest = ["ctest", "--test-dir", str(shared_build), "-j2", "--timeout", "10",
             "--no-tests=error", "-R", "^t19[.]same_name$", "--output-on-failure"]
    clean, clean_time = observe(ctest, work / "control-clean", env)
    stale, stale_time = observe(ctest, work / "control-stale", env)
    require(clean.returncode == 0, "first shared run failed")
    require(stale.returncode == 8 and b"stale output already exists" in stale.stdout,
            "second shared run did not reproduce stale output")
    originals[shared_output / "result.txt"] = b"created exactly once\n"
    print(f"shared root: {clean.returncode} then {stale.returncode}; "
          f"{clean_time:.3f}s then {stale_time:.3f}s; stale raw sha256={digest(stale.stdout)}")

    launcher = Path(__file__).with_name("fresh-run.py").resolve()
    base = [sys.executable, str(launcher), "--root", str(runs)]
    for directory in args.tool_dir:
        base.extend(("--tool-dir", directory))
    capacity = ["--min-free-bytes", "67108864", "--min-free-inodes", "1024"]
    target = ["--require", "cmake", "--require", "ctest", "--require", "make",
              "--", "sh", "-c", RUN_CTEST, "sh", str(source)]
    hostile_env = env | {"PATH": str(ambient_bin) + os.pathsep + allowed_path}
    fresh_roots = set()
    for index in (1, 2):
        result, elapsed = observe(base + capacity + target, work / f"fresh-{index}", hostile_env)
        require(result.returncode == 0, f"fresh run {index} exit {result.returncode}")
        run = run_path(result)
        require(run.parent == runs and run not in fresh_roots, "run root was reused")
        fresh_roots.add(run)
        raw_hash = inspect_result(run, 0, b"100% tests passed")
        require((run / "output" / "result.txt").read_bytes() == b"created exactly once\n",
                "fixture output missing from fresh root")
        require((run / "build" / "CMakeCache.txt").is_file(), "missing isolated CMake cache")
        require((run / "build" / "Testing" / "Temporary" / "LastTest.log").is_file(),
                "missing isolated CTest log")
        recorded = json.loads((run / "preflight.json").read_bytes())
        require(str(ambient_bin) not in recorded["path"], "ambient PATH leaked into child")
        print(f"fresh root {index}: {result.returncode}; {elapsed:.3f}s; "
              f"raw sha256={raw_hash}; free bytes/inodes="
              f"{recorded['capacity']['free_bytes']}/{recorded['capacity']['free_inodes']}")

    missing, _ = observe(base + capacity + ["--require", missing_name, "--", "sh", "-c",
                         "exit 99"], work / "missing", hostile_env)
    require(missing.returncode == 125, "missing tool did not stop dispatch")
    inspect_result(run_path(missing), 125, b"missing executable on approved PATH")

    failure, _ = observe(base + capacity + ["--", "sh", "-c",
                         "printf 'stdout\\n'; printf 'stderr\\n' >&2; exit 73"],
                         work / "child-failure", hostile_env)
    require(failure.returncode == 73, "child exit did not pass through")
    failure_run = run_path(failure)
    require((failure_run / "first.raw").read_bytes() == b"stdout\nstderr\n", "raw bytes changed")
    inspect_result(failure_run, 73, b"stdout\nstderr\n")

    before = set(runs.iterdir())
    for check, thresholds in (
            ("space", ["--min-free-bytes", str(10**30), "--min-free-inodes", "1"]),
            ("inodes", ["--min-free-bytes", "1", "--min-free-inodes", str(10**30)])):
        low, _ = observe(base + thresholds + ["--", "sh", "-c", "exit 99"],
                         work / f"low-{check}", hostile_env)
        require(low.returncode == 125 and b"capacity needs" in low.stdout,
                f"insufficient {check} did not stop dispatch")
    require(before == set(runs.iterdir()), "capacity failure modified the run parent")
    require(all(path.read_bytes() == before for path, before in originals.items()),
            "original source, import, stale output, or sentinel changed")
    print("missing tool: 125; child failure: 73 with original stdout/stderr; "
          "bytes/inodes gates: 125/125 before allocation; source/import/sentinel unchanged")
    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

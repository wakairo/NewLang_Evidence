# P6 #2199 LiveTail IF entry rework verification

The first measurement used the unmodified public c169304 compiler and
p2193-owned probe copied into first/. The source, stage oracle and SHA-256 are
in first/inputs and first/oracle.json. evidence/first/run.sh captured CHECK,
C17 stdout and the named-output sentinel. The same path and input bytes were
used for the candidate 397287a. Positives compare the CLI with the ordinary
public checked-owned API, including exact C17 output.

Run from the P root with the pinned toolchain on PATH.

    cmake --build frontend -j3
    ctest --test-dir frontend --tests-from-file "$PWD/evidence/live-tail-if-entry/final/selected-ctest.names" --output-on-failure -j4
    ctest --test-dir frontend --output-on-failure -j5

Run both tests/p2199/run.py and tests/p2193/run.py with the final Release
compiler and p2193_owned_probe. Pass gcc and clang separately and -O0 and -O2
separately. The p2193 runner also takes source/tests/fixtures. The CTest
sanitizer runs use Debug Clang with NEWLANG_FRONTEND_ONLY=ON and
NEWLANG_SANITIZER=address or undefined. The build targets are newlangc,
p2193_owned_probe, p733_driver_test, custody_source_test and p2199_owned_view.
The CTest selection is ^p219[39]_. ASAN_OPTIONS enables leak detection and
halts on error. UBSAN_OPTIONS halts on error.

For the composed LiveTail case and the existing R1-then-true fixture, run
each build's p733_driver_test oom and custody_source_test codegen-oom.
The logs retain the actual driver/emit failure points, classifications,
rollback, no-clobber checks and successful retry result.

The full frontend test invocation reused the Release build directory. Tests
that create their own output directories initially encountered older output.
The original CTest log retains each failure. For p1227_oom.unit, the
registered Python script, executable and working directory were first
exercised with an unused output directory. p1227-rerun-command.txt,
p1227-rerun.status, p1227-rerun.log and p1227-rerun-raw record that separate
388-point sweep. The registered CTest retries then use the original
arguments after the older outputs are moved aside. The retry selection
includes the p1227 alias test that reads the census.

    cd source
    bash scripts/check-format.sh
    git diff --check c16930441fa1976b0f455f32a678cc8b5faf6a01 HEAD

The fixed R materials were not accessed. The P-side verification uses its
own source adaptations and the already published matrix. The protected main
and its CURRENT_SPEC remain pinned to Draft17.48; the unchanged candidate
spec commit 977d5f7b adds Draft17.49 §18.1e to this Draft.

# Commands for this cohort

FIRST uses the SHA-256-pinned old newlangc and the files in first/inputs.

    bash first/measure.sh first/newlangc first/inputs /existing/empty/raw
    first/owned-probe first/inputs/known-ok.nl

Use the project-pinned LLVM 23.1.3 SDK via .deps/activate.sh and CMake
3.31.10. The final build was a GCC Release frontend-only configuration.

    cmake -S source -B frontend -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON
    cmake --build frontend -j3
    ctest --test-dir frontend --show-only=json-v1
    ctest --test-dir frontend --output-on-failure -j5 --output-junit full.xml

Run tests/p2204/run.py from the exact final source with arguments
newlangc, p2204_result_probe, p733_driver_test, CC, none, -O0 or -O2,
for gcc and clang. The two sanitizer builds use -DCMAKE_C_COMPILER=clang,
Debug, FRONTEND_ONLY, and NEWLANG_SANITIZER=address or undefined.
Build newlangc, p2204_result_probe, p733_driver_test, return_test,
p2193_owned_probe, custody_source_test, p2199_owned_view, sum_slice_test,
and sum_frontend_test. Then:

    ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 UBSAN_OPTIONS=halt_on_error=1 \
      ctest --test-dir <sanitizer-build> -R '^(p2204_|p2199_|p2193_|p9_|p6_)' \
      --output-on-failure -j3 --output-junit <mode>.xml

Known generated output directories from the preceding Draft full run
were moved outside the test working directory before repeating the full
suite. Names appear in held-ctest-outputs.tsv. Check clean output locations
when reusing a build directory. LLVM backend was outside this local build.

The initial full suite reused the build directory and returned CTest status 8.
Its full.log/full.xml show 1,475 successes and 19 existing runners that
stopped at Python mkdir with FileExistsError before invoking the compiler.
The recovery script checks each failed path against its CTest invocation
and moves only those prior output directories. fresh-outputs.log and
fresh-outputs.xml record the same binary tested in the empty destinations.
The qualification report accounts for each test in its first successful
attempt and keeps the original failure records.

# Reproduce this evidence

Build cb2002a34b108909861193af359587398295994a using the pinned SDK
(.deps/activate.sh) and CMake in a separate, empty frontend-only build:

    cmake -S source -B build -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON
    cmake --build build --target newlangc -j3
    mkdir -p first/raw
    bash first/measure.sh build/newlangc first/inputs first/raw

The first probe was linked against that revision's static
newlang_semantic, parser, lexer, checked, syntax, source and diagnostic
libraries, using the C test in tests/p2208/probe.c. Run it with the
source path and --first to log the actual public revalidation status.
The final registered probe expects successful public validation.

From the fixed candidate use a fresh build as above, build all targets
and record CTest inventory/full output:

    ctest --test-dir build --show-only=json-v1
    ctest --test-dir build --output-on-failure -j5 --output-junit full.xml

Run the p2208 Python driver with paths to newlangc,
p2208_writer_result_probe and p733_driver_test, then host CC,
sanitizer and optional optimization. Repeat on gcc and clang at
-O0 and -O2. The driver exercises normal and named entry points and
strict C17; copying/observation in the temporary C is test-only.

Configure Debug frontend-only sanitizer builds with
CMAKE_C_COMPILER=clang and NEWLANG_SANITIZER=address or undefined.
Build newlangc, p2208_writer_result_probe, p733_driver_test,
p2204_result_probe, p1393_probe, p1393_owned and p718_public_probe.
Run:

    ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 UBSAN_OPTIONS=halt_on_error=1 \
      ctest --test-dir <build> -R '^(p2208_|p2204_|p2032_|p1975_|p2095_|p1863_)' \
      --output-on-failure -j3 --output-junit <mode>.xml

The local configuration covers frontend/C17. LLVM backend is part of
the independently identified hosted matrix.

The exact full GCC build supplies the already registered p1304_cli_oom
driver. Run python3 final/named-oom.py "$PWD" from the evidence workspace
to measure first/middle/last allocation failures through the named-output
CLI, using the two frozen Trial 14 inputs and both destination states.

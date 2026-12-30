"""Compile the public C17 outputs and compare actual resource traces."""
import os
from pathlib import Path
import re
import subprocess
import sys

lab, trace_c, clang = map(Path, sys.argv[1:])
output = lab / "native-results"
output.mkdir()
positives = lab / "first-public"
controls = lab / "first-control-normal"
trial = ("A1:1 F1", "N1:1")
exchange = ("A1:40 A2:40 F1 F2", "N1:40", "A1:40 N2:40 F1")
cases = {
    positives / "u1_unentered_arm_calls_function.c": ("",),
    positives / "holding-exchange-helper.c": exchange,
    positives / "holding-exchange-lexical.c": exchange,
    positives / "pub-11_inline_false.c": trial,
    controls / "outer-live-owner.c": trial,
    controls / "runtime-tag-owner.c": trial,
    controls / "unentered-explicit-return.c": ("",),
    lab / "unentered-old-value.c": ("A1:2 F1", "N1:2"),
}

def save(result, path):
    path.with_suffix(".stdout").write_bytes(result.stdout)
    path.with_suffix(".stderr").write_bytes(result.stderr)

for unentered in (positives / "u1_unentered_arm_calls_function.c",
                  controls / "unentered-explicit-return.c"):
    assert not re.search(rb"\b(?:malloc|calloc|free)\s*\(", unentered.read_bytes()), unentered

print("input\tcompiler\toptimization\tsanitizer\tfailed\ttrace", flush=True)
for cc in ("gcc-14", str(clang)):
    for opt in ("-O0", "-O2"):
        for sanitizer in ("none", "address,undefined"):
            prefix = f"{Path(cc).name}-{opt[1:]}-{sanitizer}"
            flags = ["-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror", opt]
            if sanitizer != "none":
                flags += [f"-fsanitize={sanitizer}", "-fno-sanitize-recover=all"]
            for source, traces in cases.items():
                binary = output / f"{prefix}-{source.stem}"
                compile_result = subprocess.run(
                    [cc, *flags, source, trace_c, "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free", "-o", binary],
                    capture_output=True, timeout=30)
                save(compile_result, binary)
                if compile_result.returncode:
                    raise SystemExit(f"{binary.name}: {compile_result}")
                for fail, expected in enumerate(traces):
                    env = {**os.environ, "P2507_FAIL": str(fail),
                           "ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1",
                           "UBSAN_OPTIONS": "halt_on_error=1"}
                    result = subprocess.run([binary], env=env, capture_output=True, timeout=30)
                    save(result, output / f"{binary.name}-failure-{fail}")
                    if result.returncode or result.stderr or result.stdout.split() != expected.encode().split():
                        raise SystemExit(f"{binary.name} failure {fail}: expected {expected!r}, got {result}")
                    print(source.stem, Path(cc).name, opt, sanitizer, fail,
                          " ".join(result.stdout.decode().split()), sep="\t", flush=True)

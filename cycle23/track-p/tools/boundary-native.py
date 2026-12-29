"""Compare the legitimate post-exchange owner and foreign call paths."""
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
compiler = Path(sys.argv[1]).resolve()
out = root / sys.argv[2]
out.mkdir(exist_ok=True)
fixtures = root / "boundary"
trace = Path("/workspace/scratch/cycle23-p-exchange/tests/p2507/trace.c")
sdk = Path("/workspace/scratch/cycle7-p/.deps/toolchains/"
           "debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin")
freed = [(0, "A1:8x1 A2:1x1 F1 F2"), (1, "N1:8x1"), (2, "A1:8x1 N2:1x1 F1")]
cases = {
    "failed-exchange-keeps-old-value": dict(freed),
    "sum-value-transfer": dict(freed),
    "extern-fresh-span": {index: trace + " result=" + result
                          for (index, trace), result in zip(freed, ("1", "255", "8"), strict=True)},
}
env = os.environ | {"ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1",
                    "UBSAN_OPTIONS": "halt_on_error=1:print_stacktrace=1"}


def call(label, *args, fail=0):
    result = subprocess.run(args, capture_output=True, text=True, timeout=60,
                            env=env | {"P2507_FAIL": str(fail)})
    (out / (label + ".stdout")).write_text(result.stdout)
    (out / (label + ".stderr")).write_text(result.stderr)
    assert result.returncode == 0, (label, result.returncode, result.stderr)
    return result


print("source\thost\topt\tsanitizer\tfail\toracle")
for name, cases_by_failure in cases.items():
    present = fixtures / f"{name}.nl"
    call(name + ".check", compiler, "--check", present)
    current = out / name
    current.mkdir(exist_ok=True)
    options = []
    if name == "extern-fresh-span":
        call(name + ".library", compiler, "--emit-c-library", current / "lib",
             present, "--c-header", "foreign.h")
        generated = current / "lib.c"
        options = ["-I", current, "-I", fixtures, current / "lib_extern.c",
                   fixtures / "foreign-use.c"]
    else:
        generated = current / "program.c"
        call(name + ".c17", compiler, "--emit-c17-to", generated, present)
    for cc in (Path("/usr/bin/gcc-14"), sdk / "clang-23"):
        for opt in ("-O0", "-O2"):
            for config, flags in (
                ("none", []),
                ("asan-ubsan", ["-fsanitize=address,undefined",
                                "-fno-sanitize-recover=all", "-fno-omit-frame-pointer",
                                "-fno-pie", "-no-pie"]),
            ):
                key = f"{name}.{cc.name}.{opt[1:]}.{config}"
                executable = current / key
                call(key + ".build", cc, "-std=c17", opt, "-Wall", "-Wextra", "-Werror",
                     *flags, generated, *options, trace,
                     "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free", "-o", executable)
                for fail, oracle in cases_by_failure.items():
                    result = call(f"{key}.failure-{fail}", executable, fail=fail)
                    assert not result.stderr and result.stdout.split() == oracle.split(), (
                        name, cc, opt, config, fail, result.stdout, result.stderr)
                    print(name, cc.name, opt, config, fail, oracle, sep="\t")

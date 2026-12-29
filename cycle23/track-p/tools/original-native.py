"""Check and render the unchanged positive originals, then verify allocation traces."""
import os
import re
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
compiler = Path(sys.argv[1]).resolve()
out = root / sys.argv[2]
out.mkdir(exist_ok=True)
sdk = Path("/workspace/scratch/cycle7-p/.deps/toolchains/"
           "debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin")
trace = Path("/workspace/scratch/cycle23-p-exchange/tests/p2507/trace.c")
env = os.environ | {"P2507_FAIL": "0", "ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1",
                    "UBSAN_OPTIONS": "halt_on_error=1:print_stacktrace=1"}


def record(name, *args, native=False):
    proc = subprocess.run(args, capture_output=True, text=True, env=env, timeout=120)
    (out / f"{name}.stdout").write_text(proc.stdout)
    (out / f"{name}.stderr").write_text(proc.stderr)
    assert proc.returncode == 0, (name, proc.returncode, proc.stderr)
    if native:
        assert not proc.stderr, (name, proc.stderr)
    return proc.stdout.strip()


def allocations(line):
    pending = set()
    allocated = released = 0
    for word in line.split():
        event = re.fullmatch(r"([AF])(\d+)(?::\d+(?:x\d+)?)?", word)
        assert event, line
        kind, slot = event[1], int(event[2])
        if kind == "A":
            allocated += 1
            assert slot == allocated and slot not in pending, line
            pending.add(slot)
        else:
            pending.remove(slot)
            released += 1
    assert not pending and allocated == released, line
    return allocated, released


print("source\thost\toptimization\tsanitizer\tallocations\treleases")
for name, count in (("G07", 14), ("V07", 18)):
    source = root / "originals" / f"{name}.nl"
    generated = out / f"{name}.c"
    record(f"{name}.check", compiler, "--check", source)
    record(f"{name}.c17", compiler, "--emit-c17-to", generated, source)
    for cc in (Path("/usr/bin/gcc-14"), sdk / "clang-23"):
        for opt in ("-O0", "-O2"):
            for config, flags in (
                ("none", []),
                ("asan-ubsan", ["-fsanitize=address,undefined",
                                "-fno-sanitize-recover=all", "-fno-omit-frame-pointer",
                                "-fno-pie", "-no-pie"]),
            ):
                key = f"{name}.{cc.name}.{opt[1:]}.{config}"
                native = out / key
                record(key + ".build", cc, "-std=c17", opt, "-Wall", "-Wextra",
                       "-Werror", *flags, generated, trace,
                       "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free", "-o", native)
                attempted, ended = allocations(record(key + ".native", native, native=True))
                assert attempted == ended == count, (key, attempted, ended)
                print(name, cc.name, opt, config, attempted, ended, sep="\t")

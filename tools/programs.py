"""Replay the named C17 program path, including exact value and heap events."""
from pathlib import Path
import os
import re
import subprocess
import sys

compiler, inputs, allocator, clang, out = (Path(a).resolve() for a in sys.argv[1:])
out.mkdir()
diagnostic = re.compile(rb"error(?:\([^\n]*?\))?\[([^\]\n]+)\]")
sentinel = b"F32 keep program output\n"


def run(folder, label, args, mask=0):
    p = subprocess.run(args, env=dict(os.environ, LC_ALL="C", F31_FAIL=str(mask)),
                       capture_output=True, timeout=60)
    (folder / f"{label}.stdout").write_bytes(p.stdout)
    (folder / f"{label}.stderr").write_bytes(p.stderr)
    match = diagnostic.search(p.stderr)
    return p, match[1].decode() if match else "-"


print("source\tcheck\tcheck_code\temit\temit_code\tprotected\tgcc\tclang\tsan")
for source in sorted(inputs.glob("program-*.nl")):
    folder = out / source.stem
    folder.mkdir()
    destination = folder / "program.c"
    destination.write_bytes(sentinel)
    stat = destination.stat()
    check, check_code = run(folder, "check", [compiler, "--check", source])
    emit, emit_code = run(folder, "emit", [compiler, "--emit-c17-to", destination, source])
    protected = "-"
    results = ["-"] * 3
    if emit.returncode:
        missing = folder / "missing.c"
        absent, absent_code = run(folder, "absent", [compiler, "--emit-c17-to", missing, source])
        after = destination.stat()
        protected = (not missing.exists() and absent.returncode == emit.returncode
                     and absent_code == emit_code and not (emit.stdout or absent.stdout)
                     and destination.read_bytes() == sentinel and after.st_ino == stat.st_ino
                     and after.st_mtime_ns == stat.st_mtime_ns)
        assert protected, source
    else:
        expected_value = int(source.stem.rsplit("-", 1)[-1])
        masks = [mask for mask in range(8) if (0 if mask & 4 else 7) == expected_value]
        results = []
        for mode, cc, flags in (
            ("gcc", "gcc-14", []),
            ("clang", clang, []),
            ("san", "gcc-14", ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                              "-fno-pie", "-no-pie"]),
        ):
            executable = folder / mode
            built, _ = run(folder, mode + "-build", [cc, "-std=c17", "-Wall", "-Wextra", "-Werror",
                           "-Wpedantic", "-O2", *flags, destination, allocator, "-Wl,--wrap=malloc",
                           "-Wl,--wrap=calloc", "-Wl,--wrap=free", "-o", executable])
            if built.returncode:
                results.append(f"build-{built.returncode}")
                continue
            passed = 0
            for mask in masks:
                events = [f"{'N' if mask & (1 << (i - 1)) else 'A'}{i}:1" for i in (1, 2)]
                events.extend(f"F{i}" for i in (1, 2) if not mask & (1 << (i - 1)))
                events.append("N3:1" if mask & 4 else "A3:1")
                if not mask & 4:
                    events.append("F3")
                execution, _ = run(folder, f"{mode}-{mask}", [executable], mask)
                passed += (execution.returncode == 0 and not execution.stderr and
                           execution.stdout.split() == " ".join(events).encode().split())
            results.append(f"{passed}/{len(masks)}")
    print(source.name, check.returncode, check_code, emit.returncode, emit_code,
          protected, *results, sep="\t", flush=True)

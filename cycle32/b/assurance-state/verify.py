"""Replay the public branch-ownership contrasts against a pinned compiler."""
import csv
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys

here = Path(__file__).resolve().parent
compiler = Path(sys.argv[1]).resolve()
cc = sys.argv[2]
output = Path(sys.argv[3]).resolve()
output.mkdir()
inputs = here / "inputs"
sentinel = b"sentinel\n"

def run(args, **options):
    return subprocess.run(args, capture_output=True, text=True, timeout=60, **options)

def logged(source, label, result):
    lines = result.stdout + result.stderr
    (output / f"{source.stem}.{label}.log").write_text(lines.replace(str(inputs), "inputs"))
    match = re.search(r"\b[A-Z]+[0-9]*(?:-[A-Z0-9]+)+\b", lines)
    return match[0] if match else "-"

def link(label, reference, traced, mode):
    binary = output / f"{label}.{mode}"
    options = ["-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-no-pie"] if mode == "sanitized" else []
    return binary, run([
        cc, "-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror", *options,
        str(reference), str(traced), str(here / "trace.c"),
        "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free", "-o", str(binary),
    ])

entry_rows = []
native_rows = []
for source in sorted(inputs.glob("*.nl")):
    check = run([compiler, "--check", source])
    check_name = logged(source, "check", check)
    product = output / source.stem
    library = not source.stem.endswith("-loop")
    suffixes = ("c", "h") if library else ("c",)
    paths = [product.with_suffix(f".{suffix}") for suffix in suffixes]
    for path in paths:
        path.write_bytes(sentinel)
    command = ["--emit-c-library", product] if library else ["--emit-c17-to", paths[0]]
    emit = run([compiler, *command, source])
    emit_name = logged(source, "c17", emit)
    preserved = "-"
    if emit.returncode:
        assert all(path.read_bytes() == sentinel for path in paths), source
        preserved = "yes"
        for path in paths:
            path.unlink()
        retry = run([compiler, *command, source])
        assert retry.returncode == emit.returncode and not any(path.exists() for path in paths), source
    entry_rows.append((source.name, hashlib.sha256(source.read_bytes()).hexdigest(),
                       check.returncode, check_name, emit.returncode, emit_name, preserved))
    if not library or emit.returncode:
        continue

    harness = output / f"{source.stem}.driver.c"
    harness.write_text(f'#include "{source.stem}.h"\n' + (here / "driver.inc").read_text())
    for mode in ("strict", "sanitized"):
        binary, built = link(source.stem, paths[0], harness, mode)
        assert not built.returncode, built.stderr
        for i, chosen in ((2, 1), (3, 2)):
            for mask in range(4):
                env = dict(os.environ, PANK_FAIL_MASK=str(mask), ASAN_OPTIONS="detect_leaks=1")
                observed = run([binary, str(i)], env=env)
                assert not observed.returncode and not observed.stderr, observed
                trace = re.sub(r":\d+(?:x\d+)?", "", observed.stdout).split()
                allocs = ["N" if mask & (1 << (name - 1)) else "A" for name in (1, 2)]
                order = [3 - chosen, chosen]
                expected_value = 0 if allocs[chosen - 1] == "N" else chosen + 4
                expected_trace = [f"{kind}{name}" for name, kind in enumerate(allocs, 1)]
                expected_trace.extend(f"F{name}" for name in order if allocs[name - 1] == "A")
                expected_trace.append(f"V{expected_value}")
                assert trace == expected_trace, (source, mode, i, mask, trace, expected_trace)
                native_rows.append((source.name, mode, i, mask, " ".join(trace)))

for name, heading, rows in (
    ("entries.tsv", ("source", "sha256", "check", "check_diagnostic", "c17", "c17_diagnostic", "preserved"), entry_rows),
    ("native.tsv", ("source", "mode", "input", "failed_alloc_mask", "trace"), native_rows),
):
    with (output / name).open("w") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(heading)
        writer.writerows(rows)
print(f"{len(entry_rows)} entry comparisons, {len(native_rows)} native observations")

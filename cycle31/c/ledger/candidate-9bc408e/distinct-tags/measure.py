"""Check the actual returned tag value and release order for all failure masks."""
import os
from pathlib import Path
import subprocess
import sys


compiler = Path(sys.argv[1])
tools = sys.argv[2:]
work = Path(__file__).resolve().parent
expected = [
    (5, "A1:1 A2:1 A3:2x1 F3 F2 F1"),
    (0, "N1:1 A2:1 A3:2x1 F3 F2"),
    (5, "A1:1 N2:1 A3:2x1 F3 F1"),
    (0, "N1:1 N2:1 A3:2x1 F3"),
    (6, "A1:1 A2:1 N3:2x1 F1 F2"),
    (6, "N1:1 A2:1 N3:2x1 F2"),
    (1, "A1:1 N2:1 N3:2x1 F1"),
    (1, "N1:1 N2:1 N3:2x1"),
]
for source in sorted(work.glob("*.nl")):
    subprocess.run([compiler, "--check", source], check=True, timeout=30)
    subprocess.run([compiler, "--emit-c17-to", source.with_suffix(".c"), source], check=True, timeout=30)
for index, cc in enumerate(tools):
    flags = ["-std=c17", "-O2", "-Wall", "-Wextra", "-Wpedantic", "-Werror"]
    if "clang" in Path(cc).name:
        flags.extend(["-fsanitize=address", "-fno-sanitize-recover=all"])
    for source in sorted(work.glob("tag-value-*.c")):
        subprocess.run([cc, *flags, source, work / "trace.c",
                        "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free",
                        "-o", source.with_suffix(f".case-{index}")], check=True, timeout=30)
    for mask, (value, trace) in enumerate(expected):
        call = subprocess.run([work / f"tag-value-{value}.case-{index}"],
                              env=dict(os.environ, PANK_FAIL_MASK=str(mask)),
                              text=True, capture_output=True, timeout=30)
        if (call.returncode, call.stderr, call.stdout.split()) != (0, "", trace.split()):
            raise SystemExit(f"{cc} mask={mask:03b}: expected value={value} {trace}; got {call}")
        print(f"{Path(cc).name}\t{mask:03b}\t{value}\t{trace}")

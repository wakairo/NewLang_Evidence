"""Verify the pinned P inputs on the final compiler and retain native logs."""

import json
from pathlib import Path
import resource
import subprocess
import sys


resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
ROOT = Path(__file__).resolve().parent
STAGE = ROOT / "raw" / "final"
COMPILER = ROOT / "build/newlangc"
CLANG = Path(sys.argv[1])
rows = []

for source in sorted((ROOT / "first").glob("*.nl")):
    path = STAGE / source.stem
    measured = json.loads((path / "summary.json").read_text())
    outputs = measured["results"]
    assert outputs["check"]["stdout_bytes"] == 0, measured
    if source.name.startswith(("05_", "06_")):
        assert all(row["rc"] == 3 and row["stdout_bytes"] == 0
                   and "SPAN-ELEMENT-BOUNDS" in row["diagnostic"][0]
                   for row in outputs.values()), measured
        assert measured["prior_preserved"] and not measured["absent_exists"], measured
        continue

    assert all(row["rc"] == 0 and not row["diagnostic"]
               for row in outputs.values()), measured
    generated = path / "c17.stdout"
    assert generated.read_bytes() == (path / "prior.c").read_bytes()
    assert generated.read_bytes() == (path / "absent.c").read_bytes()
    for host in ("gcc", str(CLANG)):
        for level in ("-O0", "-O2"):
            exe = ROOT / "scratch" / "verify-native"
            build = subprocess.run(
                [host, "-x", "c", "-std=c17", "-pedantic-errors",
                 "-Wall", "-Wextra", "-Werror", level, generated, "-o", exe],
                capture_output=True, timeout=90,
            )
            result = subprocess.run([exe], capture_output=True, timeout=30) if build.returncode == 0 else None
            tag = f"{Path(host).name}-{level[1:]}"
            (path / f"{tag}.build.stderr").write_bytes(build.stderr)
            if result:
                (path / f"{tag}.native.stdout").write_bytes(result.stdout)
                (path / f"{tag}.native.stderr").write_bytes(result.stderr)
            assert build.returncode == 0 and not build.stderr, (source, host, level, build)
            assert result and result.returncode == 0 and not (result.stdout or result.stderr), (
                source, host, level, result,
            )
            exe.unlink()
            rows.append({"file": source.name, "host": Path(host).name,
                         "flags": level, "c17": 0, "native": 0})
print(json.dumps(rows, indent=2))

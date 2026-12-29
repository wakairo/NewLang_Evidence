#!/usr/bin/env python3
"""Run the predeclared Track F controls or the named public comparison files."""
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time

cases = Path(__file__).resolve().parent
compiler, output, trace = (Path(p).resolve() for p in sys.argv[1:4])
output.mkdir(parents=True, exist_ok=True)


def measure(directory, label, args, env=None):
    start = time.monotonic()
    stdout = directory / (label + ".stdout")
    stderr = directory / (label + ".stderr")
    with stdout.open("wb") as out, stderr.open("wb") as err:
        proc = subprocess.Popen(args, stdout=out, stderr=err, env=env, start_new_session=True)
        timed_out = False
        while True:
            pid, status, stats = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            if time.monotonic() - start > 150:
                timed_out = True
                os.killpg(proc.pid, signal.SIGKILL)
                _, status, stats = os.wait4(proc.pid, 0)
                break
            time.sleep(.003)
        proc.returncode = os.waitstatus_to_exitcode(status)
    diagnostics = stderr.read_text(errors="replace")
    errors = re.findall(r'error[^\[\n]*\[([^\]]+)\]', diagnostics)
    return {
        "exit": proc.returncode, "timeout": timed_out, "wall_seconds": time.monotonic() - start,
        "max_rss_kib": stats.ru_maxrss, "first_error": errors[0] if errors else None,
        "stderr_first": diagnostics.splitlines()[:2],
        "stdout_sha256": hashlib.sha256(stdout.read_bytes()).hexdigest(),
    }


def run_case(name, source, oracle):
    p = output / name
    p.mkdir(exist_ok=True)
    rows = {}
    rows["check"] = measure(p, "check", [compiler, "--check", source])
    library = "lib" in oracle or "export(c)" in source.read_text(errors="replace")
    target = p / ("out.c" if library else "program.c")
    paths = [target, p / "out.h"] if library else [target]
    for path in paths:
        path.write_text("previous\n")
    before = [(path.stat().st_ino, path.stat().st_mtime_ns) for path in paths]
    emit = [compiler, "--emit-c-library", p / "out", source] if library else [
        compiler, "--emit-c17-to", target, source]
    rows["emit"] = measure(p, "emit", emit)
    if rows["emit"]["exit"]:
        rows["existing_output_preserved"] = all(
            path.read_text() == "previous\n" and (path.stat().st_ino, path.stat().st_mtime_ns) == old
            for path, old in zip(paths, before))
    if not oracle.get("reject") and rows["emit"]["exit"] == 0 and ("lib" in oracle or oracle.get("program")):
        extras = []
        if library:
            harness = p / "harness.c"
            harness.write_text('#include "out.h"\n#include <assert.h>\nint main(void) { ' +
                               oracle["lib"] + ' return 0; }\n')
            extras.append(harness)
        else:
            extras += [trace, "-fno-builtin-malloc", "-fno-builtin-free", "-Wl,--wrap=malloc,--wrap=free"]
        for opt in ("-O0", "-O2"):
            exe = p / ("native" + opt)
            rows["host"+opt] = measure(p, "host"+opt, ["/usr/bin/gcc-14", "-std=c17", "-Wall",
                "-Wextra", "-Wpedantic", "-Werror", opt, target, *extras, "-o", exe])
            if rows["host"+opt]["exit"]:
                continue
            for mask, expected in oracle.get("traces", {"0":""}).items():
                fail = {"0":"0", "1":"1", "2":"2", "3":"1"}[mask]
                env = dict(os.environ, P2429_FAIL=fail, P2429_LATER=str(int(mask == "3")))
                label = "native"+opt+"-"+mask
                row = measure(p, label, [exe], env)
                row["trace_matches"] = " ".join((p/(label+".stdout")).read_text().split()) == expected
                rows[label] = row
    return rows


if len(sys.argv) == 4:
    inputs = json.loads((cases / "oracle.json").read_text())["cases"]
    selected = [(name, cases / "inputs" / (name+".nl"), oracle) for name,oracle in inputs.items()]
else:
    selected = [(Path(path).stem, Path(path).resolve(), {}) for path in sys.argv[4:]]
result = {}
for name, path, oracle in selected:
    result[name] = run_case(name, path, oracle)
    (output / "matrix.json").write_text(json.dumps(result, indent=2) + "\n")
    print(name, [(k, v["exit"]) for k,v in result[name].items() if isinstance(v, dict)], flush=True)

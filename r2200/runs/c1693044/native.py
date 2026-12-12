from hashlib import sha256
from pathlib import Path
import os
import re
import subprocess

matrix = Path("successor-evidence/matrix")
observer = Path("exact-r-evidence/observer")
drivers = {"gcc": "gcc", "clang": "./isolated-clang-apt/clang-private"}

def execute(command, output, tag, **settings):
    result = subprocess.run(command, capture_output=True, **settings)
    (output / (tag + ".stdout")).write_bytes(result.stdout)
    (output / (tag + ".stderr")).write_bytes(result.stderr)
    (output / (tag + ".exit")).write_text(str(result.returncode) + "\n")
    if result.returncode != 0 or result.stderr:
        raise SystemExit(f"STOP {output.name}/{tag}: {result.returncode}, {result.stderr.decode()[:450]}")
    return result.stdout

cases = sorted(p for p in matrix.iterdir() if (p / "ordinary.sha256").exists())
assert len(cases) == 15
byte_matches = []
for folder in cases:
    name = folder.name
    path = folder / "ordinary.c"
    content = path.read_bytes()
    assert sha256(content).hexdigest() == (folder / "ordinary.sha256").read_text().strip()
    previous = Path("exact-r-evidence/calibrated-matrix") / name / "ordinary.c"
    if name == "n2-raw-true":
        previous = Path("exact-r-evidence/calibrated-first/ordinary.c")
    if previous.exists() and previous.read_bytes() == content:
        byte_matches.append(name)
    trace_flags = []
    if name.startswith("r1-"):
        marker = "83" if name.startswith("r1-then") else "147"
        lines = content.decode().splitlines()
        markers = [i for i, line in enumerate(lines) if re.fullmatch(r"uint8_t \w+ = " + marker + ";", line)]
        assert len(markers) == 1
        sequence = lines[markers[0] + 1:markers[0] + 4]
        assert re.fullmatch(r"uint8_t nl_b_5_10 = \w+;", sequence[0])
        assert sequence[2] == "NL_NODE_BIND(5, 10, 4, &nl_b_5_10);"
        trace_flags = ["-DR_TRIAL12_WATCH_CONTINUATION=1"]
    native = folder / "native"
    native.mkdir()
    for label, driver in drivers.items():
        for optimization in ("-O0", "-O2"):
            target = label + optimization
            common = [driver, "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror", optimization]
            main_exec = native / target
            assert not execute(common + [path, "-o", main_exec], native, target + ".compile")
            assert not execute([main_exec], native, target + ".run")
            observed = native / ("observed-" + target)
            compile_cmd = common + [
                "-fno-builtin-malloc", "-fno-builtin-free", "-I" + str(observer),
                '-DNEWLANG_HEAP_OBSERVER="r_heap.h"', '-DNEWLANG_NODE_OBSERVER="r_nodes.h"',
            ] + trace_flags + [path, "-Wl,--wrap=malloc", "-Wl,--wrap=free", "-o", observed]
            assert not execute(compile_cmd, native, observed.name + ".compile")
            for failing_attempt in ("0", "1", "2"):
                mode = {**os.environ, "R_TRIAL12_FAIL_AT": failing_attempt}
                activity = observed.name + "-" + failing_attempt
                execute([observed], native, activity, env=mode)
                verification = subprocess.run([
                    "python3", observer / "verify-trial.py", name, failing_attempt,
                    native / (activity + ".stdout"), native / (activity + ".exit"),
                    native / (activity + ".stderr"),
                ], capture_output=True)
                if verification.returncode != 0:
                    raise SystemExit(f"STOP {name}/{activity}: observer verification {verification.stderr.decode()[:380]}")
    assert path.read_bytes() == content
    print(f"{name}: 4 ordinary and 12 observed successor native runs match", flush=True)
print(f"ordinary C bytes unchanged from prior exact head on {len(byte_matches)}/14 frozen Boolean positives", flush=True)

import json
import os
from pathlib import Path
import subprocess
import sys


def run(arguments, **options):
    return subprocess.run(arguments, capture_output=True, timeout=30, **options)


def result(process):
    return {"exit": process.returncode, "diagnostic": process.stderr.decode().strip()}


compiler, host, trace, output = map(Path, sys.argv[1:5])
output.mkdir(parents=True, exist_ok=True)
expected = {
    0: "A1 A2 A3 F2 F3 F1",
    1: "N1",
    2: "A1 N2 F1",
    3: "A1 A2 N3 F2 F1",
}

cases = {}
for source in map(Path, sys.argv[5:]):
    outcomes = cases[source.name] = {}
    checked = run([compiler, "--check", source])
    outcomes["check"] = result(checked)
    if checked.returncode:
        continue

    emitted = run([compiler, source])
    outcomes["emit"] = result(emitted)
    if emitted.returncode:
        continue

    generated = output / f"{source.stem}.c"
    generated.write_bytes(emitted.stdout)
    for optimization in ("O0", "O2"):
        executable = output / f"{source.stem}-{optimization}"
        compiled = run([
            host, "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror",
            f"-{optimization}", "-Wl,--wrap=malloc,--wrap=free", generated,
            trace, "-o", executable,
        ])
        observations = outcomes[optimization] = {"build": result(compiled)}
        if compiled.returncode:
            continue

        scenarios = [(0, 0)] + [(fail, later) for fail in (1, 2, 3) for later in (0, 1)]
        for fail, later in scenarios:
            observation = run([executable], env={
                **os.environ, "P2429_FAIL": str(fail), "P2429_LATER": str(later),
            })
            actual = " ".join(observation.stdout.decode().split())
            observations[f"fail_{fail}_and_later_{later}"] = {
                **result(observation), "expected": expected[fail], "actual": actual,
                "match": observation.returncode == 0 and actual == expected[fail],
            }

print(json.dumps(cases, indent=2))

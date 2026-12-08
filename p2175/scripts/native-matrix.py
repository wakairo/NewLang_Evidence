"""Record strict native specimens at both optimization levels for the fixed CLI."""

import json
from pathlib import Path
import runpy
import subprocess
import sys


compiler, out, clang = map(Path, sys.argv[1:4])
source_tree = Path(sys.argv[4]) if len(sys.argv) > 4 else Path("source")
suite = runpy.run_path(str(source_tree / "tests/p2167/run.py"))
out.mkdir()
rows = []

for name, expected in suite["CASES"].items():
    folder = out / name
    folder.mkdir()
    src = folder / "input.nl"
    src.write_text(suite["source"](name))
    emit = subprocess.run([compiler, src], capture_output=True, check=True)
    assert not emit.stderr
    c17 = folder / "generated.c"
    c17.write_bytes(emit.stdout)
    observed = folder / "observation.c"
    observed.write_bytes(suite["annotated"](emit.stdout, (b"uint8_t", b"size_t", b"_Bool")))
    for cc in (Path("/usr/bin/gcc"), clang):
        for opt in ("-O0", "-O2"):
            for source, stdout in ((c17, b""), (observed, expected.encode())):
                stem = f"{cc.name}-{opt[1:]}-{source.stem}"
                executable = folder / (stem + ".bin")
                argv = [str(cc), "-std=c17", "-pedantic-errors", "-Wall", "-Wextra",
                        "-Werror", opt, str(source), "-o", str(executable)]
                built = subprocess.run(argv, capture_output=True)
                (folder / (stem + ".build.stderr")).write_bytes(built.stderr)
                assert built.returncode == 0 and not (built.stdout or built.stderr), built
                run = subprocess.run([executable], capture_output=True)
                (folder / (stem + ".stdout")).write_bytes(run.stdout)
                (folder / (stem + ".stderr")).write_bytes(run.stderr)
                assert run.returncode == 0 and run.stdout == stdout and not run.stderr, run
                executable.unlink()
                rows.append({"case": name, "argv": argv, "build": built.returncode,
                             "run": run.returncode, "stdout": run.stdout.decode()})

(out / "matrix.json").write_text(json.dumps(rows, indent=2) + "\n")
print(f"{len(rows)} strict C17 compile and native run pairs, GCC/Clang O0/O2")

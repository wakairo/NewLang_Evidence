"""Record the original inputs' exact CHECK, emission and native outcome."""
import hashlib
import json
import os
from pathlib import Path
import resource
import subprocess
import sys

resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
build, out = map(Path, sys.argv[1:3])
out.mkdir(parents=True)
compiler = build / "newlangc"
observer = build / "p2227_observe"
host = os.environ.get("CC", "gcc")

def capture(path, name, *cmd, timeout=15):
    command = [str(x) for x in cmd]
    try:
        child = subprocess.run(command, capture_output=True, timeout=timeout)
        code, stdout, stderr = child.returncode, child.stdout, child.stderr
    except subprocess.TimeoutExpired as err:
        code, stdout, stderr = "timeout", err.stdout or b"", err.stderr or b""
    (path / (name + ".stdout")).write_bytes(stdout)
    (path / (name + ".stderr")).write_bytes(stderr)
    status = {"command": command, "status": code, "stdout_bytes": len(stdout),
              "stderr_bytes": len(stderr)}
    (path / (name + ".json")).write_text(json.dumps(status) + "\n")
    return code, stdout, stderr

inputs = sorted(Path("originals").glob("*/*.nl"))
inputs.extend(sorted(Path("controls").glob("*.nl")))
table = []
for source in inputs:
    case = out / source.parent.name / source.stem
    case.mkdir(parents=True)
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    (case / "sha256.txt").write_text(sha + "  " + str(source) + "\n")
    modes = [("default", ())]
    if source.name.startswith(("01-", "02-", "03-")):
        modes += [("assume", ("--contracts=assume",))]
    for mode, flag in modes:
        stub = case / mode
        stub.mkdir()
        check, _, diag = capture(stub, "check", compiler, *flag, "--check", source)
        owned_flags = ("--names-only",) if source.name.startswith((
            "01-", "02-", "nonending-")) else ()
        owned = (capture(stub, "owned", observer, *owned_flags, source)[0]
                 if check == 0 and observer.is_file() else None)
        emit, c, cdiag = capture(stub, "emit", compiler, *flag, source)
        output = stub / "program.c"
        keep = b"unchanged named output\n"
        output.write_bytes(keep)
        inode = output.stat().st_ino
        named, named_out, _ = capture(stub, "named", compiler, *flag,
                                     "--emit-c17-to", output, source)
        kept = output.read_bytes() == keep and inode == output.stat().st_ino
        results = []
        if emit == 0 and named == 0 and output.read_bytes() == c:
            for opt in ("0", "2"):
                exe = stub / ("native-O" + opt)
                made, _, _ = capture(stub, "host-O" + opt, host, "-std=c17",
                                     "-pedantic-errors", "-Wall", "-Wextra",
                                     "-Werror", "-O" + opt, output, "-o", exe)
                ran = (capture(stub, "native-O" + opt, exe, timeout=2)[0]
                       if made == 0 else None)
                results.append((made, ran))
                exe.unlink(missing_ok=True)
        entry = {"case": str(source), "sha256": sha, "mode": mode, "check": check,
                 "owned": owned, "emit": emit, "bytes": len(c), "named": named,
                 "retained_on_failure": kept, "named_stdout_bytes": len(named_out),
                 "native_O0_O2": results,
                 "first_diagnostic": (diag or cdiag).decode().splitlines()[:1]}
        table.append(entry)
        print(entry, flush=True)
(out / "results.json").write_text(json.dumps(table, indent=2) + "\n")

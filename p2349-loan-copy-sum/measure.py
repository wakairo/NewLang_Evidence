import hashlib
import json
from pathlib import Path
import re
import resource
import subprocess
import sys

resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
root = Path(__file__).resolve().parents[1]
binary, destination = map(Path, sys.argv[1:])
destination.mkdir(parents=True, exist_ok=True)
sources = root / "first"
for line in (sources / "inputs.sha256").read_text().splitlines():
    expected, filename = line.split()
    assert hashlib.sha256((sources / filename).read_bytes()).hexdigest() == expected


def run(label, folder, args):
    result = subprocess.run(args, capture_output=True, timeout=90)
    (folder / (label + ".stdout")).write_bytes(result.stdout)
    (folder / (label + ".stderr")).write_bytes(result.stderr)
    return {
        "status": result.returncode,
        "diagnostic": re.findall(r"\[([^\]\n]+)\]", result.stderr.decode()),
        "stdout_bytes": len(result.stdout),
    }


def snapshot(path):
    stat = path.stat()
    return (path.read_bytes(), stat.st_ino, stat.st_mtime_ns, stat.st_ctime_ns)


data = {}
for source in sorted(sources.glob("*.nl")):
    folder = destination / source.stem
    folder.mkdir(exist_ok=True)
    named, absent = folder / "existing.c", folder / "absent.c"
    absent.unlink(missing_ok=True)
    named.write_bytes(b"previous complete C17\n")
    before = snapshot(named)
    row = {
        "bytes": source.stat().st_size,
        "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "check": run("check", folder, [binary, "--check", source]),
        "c17": run("c17", folder, [binary, source]),
        "named": run("named", folder, [binary, "--emit-c17-to", named, source]),
        "absent": run("absent", folder, [binary, "--emit-c17-to", absent, source]),
    }
    row["files_preserved"] = before == snapshot(named) and not absent.exists() and not list(folder.glob("*.tmp.*"))
    if row["c17"]["status"] == 0:
        assert named.read_bytes() == (folder / "c17.stdout").read_bytes() == absent.read_bytes()
        row["native"] = {}
        for opt in ("-O0", "-O2"):
            output = folder / "guest"
            build = run("compile" + opt, folder, ["cc", "-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror", opt, named, "-o", output])
            guest = run("native" + opt, folder, [output]) if build["status"] == 0 else None
            output.unlink(missing_ok=True)
            row["native"][opt] = {"compile": build["status"], "native": guest}
    else:
        assert row["files_preserved"] and row["c17"]["stdout_bytes"] == 0
    data[source.stem] = row
    print(source.stem, row["check"], row["c17"], row.get("native"), flush=True)
(destination / "measured.json").write_text(json.dumps(data, indent=2) + "\n")

"""Record exact CLI results and compile/run controls only after complete output."""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import os
import subprocess
import sys

root = Path(__file__).resolve().parent.parent
build = root / sys.argv[1]
batch = root / sys.argv[2]
batch.mkdir(parents=True, exist_ok=True)
sources = root / sys.argv[3]
data = {p.stem: {"row": "compatibility", "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
        for p in sources.glob(sys.argv[4])}
binary = build / "newlangc"
sentinel = b"complete prior result\n"


def run(directory, label, cmd):
    p = subprocess.run(cmd, capture_output=True, timeout=120)
    (directory / (label + ".stdout")).write_bytes(p.stdout)
    (directory / (label + ".stderr")).write_bytes(p.stderr)
    return {"cmd": list(map(str, cmd)), "status": p.returncode, "bytes": len(p.stdout),
            "sha": hashlib.sha256(p.stdout).hexdigest(), "stderr": p.stderr.decode(errors="replace")}


def measure(item):
    name, oracle = item
    n = batch / name
    n.mkdir()
    src = sources / (name + ".nl")
    assert hashlib.sha256(src.read_bytes()).hexdigest() == oracle["sha256"]
    existing, absent = n / "prior.c", n / "program.c"
    existing.write_bytes(sentinel)
    previous = existing.stat()
    check = run(n, "check", [binary, "--check", src])
    c = run(n, "stdout", [binary, src])
    named = run(n, "named", [binary, "--emit-c17-to", existing, src])
    fresh = run(n, "fresh", [binary, "--emit-c17-to", absent, src])
    owner = run(n, "owned", [build / "p2227_observe", src]) if (build / "p2227_observe").exists() and check["status"] == 0 else None
    stats = dict(check=check, c17=c, named=named, fresh=fresh, owned=owner)
    assert named["status"] == fresh["status"] == c["status"] and not named["bytes"] and not fresh["bytes"], (name, stats)
    if not c["status"]:
        assert existing.read_bytes() == absent.read_bytes() == (n / "stdout.stdout").read_bytes()
        assert c["bytes"] and not c["stderr"]
        stats["native"] = {}
        for host in ("gcc", "clang"):
            for opt in ("-O0","-O2"):
                tag = host+opt
                exe = n / "guest"
                log = run(n, tag + "-build", [host, "-std=c17", "-pedantic-errors", "-Wall", "-Wextra",
                                               "-Werror", opt, absent, "-o", exe])
                stats["native"][tag] = [log, None]
                if not log["status"]:
                    stats["native"][tag][1] = run(n, tag + "-run", [exe])
                    exe.unlink()
    else:
        now = existing.stat()
        assert not c["bytes"] and not absent.exists() and existing.read_bytes() == sentinel
        assert (previous.st_ino, previous.st_mtime_ns, previous.st_ctime_ns) == (now.st_ino, now.st_mtime_ns, now.st_ctime_ns)
    print(name, oracle["row"], check["status"], c["status"],
          "; ".join([f"{k}:{v[0]['status']}/{v[1]['status'] if v[1] else '-'}" for k,v in stats.get("native", {}).items()]),
          (check["stderr"] or c["stderr"]).splitlines()[:1], flush=True)
    return name, stats


with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    result = dict(pool.map(measure, data.items()))
(batch / "results.json").write_text(json.dumps(result, indent=2) + "\n")

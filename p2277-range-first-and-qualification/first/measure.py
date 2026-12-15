"""Record the CHECK, owned, C17 and native stages of each frozen input."""
from hashlib import sha256
import json
from pathlib import Path
import re
import resource
import runpy
import subprocess
import sys

repo, compiler, observer, frozen, destination = [Path(s).resolve() for s in sys.argv[1:6]]
hosts = sys.argv[6:]
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
destination.mkdir()
oracle = json.loads((frozen / "oracle.json").read_text())
harness = runpy.run_path(str(repo / "tests/p2271/run.py"))
support = harness["SUPPORT"]
rows = []

def state(path):
    if not path.exists():
        return None
    stat = path.stat()
    raw = path.read_bytes()
    return {"stat": [stat.st_ino, stat.st_mtime_ns, stat.st_ctime_ns], "bytes": len(raw),
            "sha256": sha256(raw).hexdigest()}

def invoke(work, label, *args):
    argv = list(map(str, args))
    result = subprocess.run(argv, capture_output=True, timeout=60)
    (work / (label + ".command")).write_text("\n".join(argv) + "\n")
    (work / (label + ".stdout")).write_bytes(result.stdout)
    (work / (label + ".stderr")).write_bytes(result.stderr)
    (work / (label + ".status")).write_text(f"{result.returncode}\n")
    diag = re.search(rb"(?:error|warning)\([^)]*\)\[([^]]+)\]", result.stderr)
    return {"argv": argv, "status": result.returncode, "bytes": len(result.stdout),
            "diagnostic": diag[1].decode() if diag else None}

for case in oracle:
    name, expected = case["id"], case["expected"]
    work = destination / name
    work.mkdir()
    path = frozen / "frozen" / (name + ".pank")
    contents = path.read_bytes()
    assert len(contents) == case["bytes"] and sha256(contents).hexdigest() == case["sha256"]
    source = work / "source.pank"
    source.write_bytes(contents)
    named, absent = work / "existing.c", work / "absent.c"
    sentinel = b"/* Original complete named C17 output */\n"
    named.write_bytes(sentinel)
    before = state(named)
    stages = {
        "check": invoke(work, "check", compiler, "--check", source),
        "emit": invoke(work, "emit", compiler, source),
        "named": invoke(work, "named", compiler, "--emit-c17-to", named, source),
        "absent": invoke(work, "absent", compiler, "--emit-c17-to", absent, source),
    }
    after = state(named)
    if stages["check"]["status"] == 0:
        stages["owned"] = invoke(work, "owned", observer, "--names-only", source)
    result = dict(id=name, oracle=expected, source_sha256=case["sha256"], stages=stages,
                  original_output=before, final_output=after, absent_output=state(absent),
                  temporary_files=sorted(p.name for p in work.glob("*.tmp.*")))
    result["no_clobber"] = (before == after and named.read_bytes() == sentinel and
                             not absent.exists() and not result["temporary_files"])
    if stages["emit"]["status"] == 0:
        code = (work / "emit.stdout").read_bytes()
        assert code and named.read_bytes() == absent.read_bytes() == code
        result["c17_sha256"] = sha256(code).hexdigest()
        if not isinstance(expected, str) and stages["owned"]["status"] == 0:
            for host in hosts:
                target = work / Path(host).name
                target.mkdir()
                if expected is None:
                    harness["expect_trap"](target, host, "none", code)
                else:
                    support["native"](target, source, host, "none", "pristine", code, b"")
                    observed = support["observe_scalar_results"](
                        code.decode(), (work / "owned.stdout").read_bytes(), {"observed": expected})
                    support["native"](target, source, host, "none", "observed", observed.encode(), b"")
            result["native"] = "PASS"
    rows.append(result)
    (work / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    print(name, "oracle", expected, " / ".join(f"{k} {v['status']} {v['diagnostic'] or '-'}"
                                                 for k,v in stages.items()),
          "preserved", result["no_clobber"], "native", result.get("native", "unreached"), flush=True)
(destination / "summary.json").write_text(json.dumps(rows, indent=2) + "\n")

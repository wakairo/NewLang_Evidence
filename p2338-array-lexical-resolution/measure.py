from hashlib import sha256
import json
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory


PRIOR = b"/* prior output */\n"
STRICT = ("-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror")


def run(path, label, *argv):
    outcome = subprocess.run(argv, capture_output=True, timeout=120)
    (path / (label + ".stdout")).write_bytes(outcome.stdout)
    (path / (label + ".stderr")).write_bytes(outcome.stderr)
    (path / (label + ".json")).write_text(json.dumps({
        "argv": list(map(str, argv)), "status": outcome.returncode,
        "stdout_bytes": len(outcome.stdout), "stderr_bytes": len(outcome.stderr),
    }) + "\n")
    return outcome


def measure(home, phase, driver, hosts, filename, expected):
    source = home / "first" / filename
    assert len(source.read_bytes()) == expected["bytes"]
    assert sha256(source.read_bytes()).hexdigest() == expected["sha256"]
    path = home / "raw" / phase / source.stem
    path.mkdir(parents=True)
    checks = {
        "check": run(path, "check", driver, "--check", source),
        "c17": run(path, "c17", driver, source),
    }
    old = path / "previous.c"
    absent = path / "absent.c"
    old.write_bytes(PRIOR)
    before = old.stat()
    checks["named_prior"] = run(path, "named_prior", driver, "--emit-c17-to", old, source)
    checks["named_absent"] = run(path, "named_absent", driver, "--emit-c17-to", absent, source)
    result = {
        "source": filename,
        "status": {key: call.returncode for key, call in checks.items()},
        "first_diagnostic": checks["check"].stderr.decode().splitlines()[:1],
    }
    baseline = phase.endswith("original")
    if not baseline:
        assert all(call.returncode == expected["status"] for call in checks.values()), result
    if checks["c17"].returncode == 0:
        code = checks["c17"].stdout
        assert code and old.read_bytes() == absent.read_bytes() == code
        assert all(not call.stderr for call in checks.values()), result
        assert not any(checks[key].stdout for key in ["check", "named_prior", "named_absent"])
        result["c17_sha256"] = sha256(code).hexdigest()
        result["native"] = {}
        with TemporaryDirectory() as temp:
            for host in hosts:
                for opt in ("-O0", "-O2"):
                    label = host.name + opt
                    binary = Path(temp) / label
                    built = run(path, label + ".strict", host, *STRICT, opt, old, "-o", binary)
                    assert built.returncode == 0 and not (built.stdout or built.stderr), (label, built)
                    native = run(path, label + ".native", binary)
                    assert native.returncode == 0 and not (native.stdout or native.stderr), (label, native)
                    result["native"][label] = native.returncode
    else:
        assert not any(call.stdout for call in checks.values()), result
        assert old.read_bytes() == PRIOR and not absent.exists()
        after = old.stat()
        assert (after.st_ino, after.st_mtime_ns) == (before.st_ino, before.st_mtime_ns)
        result["preserved"] = True
        if not baseline:
            for call in checks.values():
                assert f"[{expected['reason']}]".encode() in call.stderr, (result, call)
    return result


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    workspace = Path(__file__).resolve().parent
    phase, driver, *hosts = sys.argv[1:]
    manifest_name = "append-manifest.json" if phase.startswith("append") else "manifest.json"
    manifest = json.loads((workspace / "first" / manifest_name).read_text())
    for filename, expected in manifest.items():
        print(json.dumps(measure(workspace, phase, Path(driver), list(map(Path, hosts)),
                                 filename, expected)), flush=True)

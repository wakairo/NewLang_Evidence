"""Use the existing whole-CLI injection probe on the fixed Trial 18 inputs."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


root = Path(sys.argv[1]).resolve()
probe = root / "build/p1304_cli_oom"
compiler = root / "build/newlangc"
logs = root / "final/named-oom"
logs.mkdir()
sentinel = b"Prior complete named output\n"


def run(command, name, expected=0):
    result = subprocess.run(command, capture_output=True, timeout=45)
    (logs / f"{name}.stdout").write_bytes(result.stdout)
    (logs / f"{name}.stderr").write_bytes(result.stderr)
    (logs / f"{name}.status").write_text(f"{result.returncode}\n")
    assert result.returncode == expected, (name, result)
    return result


report = {}
for case in ("a-direct-bound-0", "c-exact-aliased-formals", "d-u16-writer", "e-return-operand", "f-mixed-1-0"):
    source = root / "first" / f"{case}.nl"
    output = logs / f"{case}.c"
    baseline = run([compiler, source], f"{case}-healthy").stdout
    census = run([probe, source, output, "0"], f"{case}-census")
    counts = re.search(rb"allocations=(\d+) fired=0 cli-status=0", census.stdout)
    assert counts and output.read_bytes() == baseline
    total = int(counts[1])
    assert total >= 17
    positions = sorted(set(range(1, 9)) | {total // 2} | set(range(total - 7, total + 1)))
    for mode in ("existing", "absent"):
        for position in positions:
            output.unlink(missing_ok=True)
            if mode == "existing":
                output.write_bytes(sentinel)
                before = output.stat()
            result = run([probe, source, output, str(position)], f"{case}-{mode}-{position}")
            status = re.search(rb"allocations=(\d+) fired=1 cli-status=(1|3)$", result.stdout, re.M)
            assert status and not re.search(rb"error\(internal\)", result.stderr), result
            assert not any(".tmp" in p.name for p in logs.iterdir())
            if mode == "existing":
                after = output.stat()
                assert output.read_bytes() == sentinel
                assert (before.st_ino, before.st_mtime_ns, before.st_ctime_ns) == (
                    after.st_ino, after.st_mtime_ns, after.st_ctime_ns,
                )
            else:
                assert not output.exists()
    run([compiler, "--emit-c17-to", output, source], f"{case}-retry")
    assert output.read_bytes() == baseline
    report[case] = {
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "census": total, "positions": positions, "destinations": ["existing", "absent"],
        "success": "named byte/inode/time preservation; absent not created; exact healthy retry",
    }
    print(case, len(positions), "of", total, "for each destination; named OOM recovery PASS")

report["probe_sha256"] = hashlib.sha256(probe.read_bytes()).hexdigest()
(logs / "report.json").write_text(json.dumps(report, indent=2) + "\n")

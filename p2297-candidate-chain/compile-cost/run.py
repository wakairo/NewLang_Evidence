from pathlib import Path
import subprocess
import sys
from time import perf_counter

home = Path(__file__).resolve().parent
compiler = Path(sys.argv[1]).resolve()
for case, expected in (
    ("finite-decrement-to-floor", 0),
    ("decrement-to-independent-floor", 0),
    ("decrement-required-floor-broken", 3),
):
    source = home.parent / "cases" / f"{case}.pank"
    for stage, options in (("check", ("--check",)), ("c17", ())):
        arguments = [str(compiler), *options, str(source)]
        start = perf_counter()
        result = subprocess.run(arguments, capture_output=True, timeout=15)
        elapsed = perf_counter() - start
        base = home / f"{case}-{stage}"
        for suffix, payload in {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "command": ("\n".join(arguments) + "\n").encode(),
            "status": f"{result.returncode}\n".encode(),
        }.items():
            Path(f"{base}.{suffix}").write_bytes(payload)
        assert result.returncode == expected and (stage != "check" or not result.stdout), result
        if expected:
            assert b"[P14-CONTINUE-RANGE]" in result.stderr and not result.stdout
        print(f"{case}\t{stage}\t{result.returncode}\t{elapsed:.4f}", flush=True)

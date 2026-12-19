from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
compiler = Path(sys.argv[1]).resolve()
label = sys.argv[2]
inputs = [Path(name).resolve() for name in sys.argv[3:]]
raw = ROOT / "raw" / label
raw.mkdir(parents=True, exist_ok=False)
for source in inputs:
    case = raw / source.stem
    case.mkdir()
    checks = []
    for phase, flags in (("check", ("--check",)), ("c17", ())):
        result = subprocess.run([compiler, *flags, source], capture_output=True, timeout=45)
        (case / f"{phase}.stdout").write_bytes(result.stdout)
        (case / f"{phase}.stderr").write_bytes(result.stderr)
        (case / f"{phase}.exit").write_text(f"{result.returncode}\n")
        checks.append(f"{phase}={result.returncode}: {result.stderr.decode().splitlines()[:1]}")
    print(source.stem, " ".join(checks), flush=True)

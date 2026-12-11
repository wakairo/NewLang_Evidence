import hashlib
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
corpus = root / "frozen"
manifest = json.loads((corpus / "manifest.json").read_bytes())
for name, expected in manifest["git_blobs"].items():
    data = (corpus / name).read_bytes()
    actual = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    if actual != expected:
        raise ValueError(f"frozen case drift: {name}")
binary = Path(sys.argv[1]).resolve(strict=True)
output = Path(sys.argv[2]).resolve()
output.mkdir(exist_ok=False, parents=True)
report = []
for case in json.loads((corpus / "oracle.json").read_bytes())["cases"]:
    fixture = corpus / case["path"]
    folder = output / case["id"]
    folder.mkdir()
    measurements = []
    for phase, flags in (("check", ["--check"]), ("emit", [])):
        command = [str(binary), *flags, str(fixture)]
        result = subprocess.run(command, capture_output=True, check=False, timeout=60)
        (folder / (phase + ".stdout")).write_bytes(result.stdout)
        (folder / (phase + ".stderr")).write_bytes(result.stderr)
        measurements.append({"phase": phase, "command": command, "status": result.returncode,
                             "diagnostic": result.stderr.decode(errors="replace").splitlines()[:1]})
    report.append({"id": case["id"], "group": case["group"],
                   "source_sha256": hashlib.sha256(fixture.read_bytes()).hexdigest(),
                   "measurements": measurements})
(output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
for case in report:
    print(case["id"], *(m["status"] for m in case["measurements"]),
          " ".join(" ".join(m["diagnostic"]) for m in case["measurements"]).strip())

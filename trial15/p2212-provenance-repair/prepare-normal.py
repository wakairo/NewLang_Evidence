from pathlib import Path
import json
import subprocess

root = Path(__file__).resolve().parent
previous = root.parent / "p2212-repair"
build = root.parent / "p2212-trial15" / "build"
inventory = json.loads(subprocess.check_output([
    "/workspace/newlang-tools/bin/ctest", "--test-dir", build, "--show-only=json-v1"
]))
args = {arg for test in inventory["tests"] for arg in test.get("command", [])}
pending = (previous / "final/pending-retained-output-dirs.tsv").read_text().splitlines()
outputs = {Path(row.split("\t")[1]) for row in pending}
outputs.update(build / name for name in ("p1227-oom", "p1227-c283-alias-oom",
                                         "p1208-combined-source", "p1208-oom", "p1184-native"))
retained = root / "retained-prior-generated-output"
retained.mkdir(exist_ok=True)
for output in sorted(outputs):
    assert output.parent == build and str(output) in args and not output.is_symlink()
    if output.exists():
        assert output.is_dir() and not (retained / output.name).exists()
        output.rename(retained / output.name)
        print(f"Retained generated output: {output.name}")

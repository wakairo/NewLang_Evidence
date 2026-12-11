from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import sys

trial = Path.cwd()
ref = sys.argv[4] if False else "migration-first"
base_inv = {t["name"]: t for t in json.loads(Path("raw/common-recheck/inventory.json").read_text())["tests"]}
inv = {t["name"]: t for t in json.loads(Path("raw", ref, "inventory.json").read_text())["tests"]}
log = Path("raw/common-recheck/ctest.log").read_text()
failed = set(re.findall(r"Test\s+#\d+:\s+(\S+)\s+\.+\*\*\*Failed", log))
out = Path(sys.argv[1]).resolve()
out.mkdir()
source = trial / "source"
focus = Path(sys.argv[2]).resolve()
for extra in sys.argv[3:]:
    failed.add(extra)

def run(name):
    test = inv[name]
    props = {p["name"]: p["value"] for p in test["properties"]}
    command = []
    for arg in test["command"]:
        path = Path(arg)
        if path.parent == trial/"focused" and not path.is_file() and (trial/"release"/path.name).is_file():
            arg = str(trial/"release"/path.name)
        if path == trial/"focused"/"newlangc":
            arg = str(focus)
        command.append(arg)
    env = dict(os.environ)
    for item in props.get("ENVIRONMENT", []):
        key,value = item.split("=", 1)
        env[key] = value
    result = subprocess.run(command, env=env, cwd=props.get("WORKING_DIRECTORY", source),
                            capture_output=True, timeout=props.get("TIMEOUT", 180), check=False)
    (out/(name+".stdout")).write_bytes(result.stdout)
    (out/(name+".stderr")).write_bytes(result.stderr)
    (out/(name+".json")).write_text(json.dumps({"command":command,"status":result.returncode})+"\n")
    print("PASS" if result.returncode == 0 else "FAIL", name, flush=True)

with ThreadPoolExecutor(max_workers=4) as tasks:
    list(tasks.map(run, sorted(failed)))

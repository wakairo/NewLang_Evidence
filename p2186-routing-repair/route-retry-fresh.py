"""Repeat registered commands that encountered an old output directory."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

raw = Path("raw/route-61034a5")
inventory = {test["name"]:test
             for test in json.loads((raw / "ctest-inventory.json").read_text())["tests"]}
for name in sys.argv[1:]:
    test = inventory[name]
    settings = {fact["name"]: fact["value"] for fact in test["properties"]}
    assert "FileExistsError" in (raw / "ctest.log").read_text()
    target = Path(test["command"][-1])
    assert not target.exists() and target.parent == Path("release-final").resolve()
    env = {**os.environ, **dict(item.split("=", 1) for item in settings["ENVIRONMENT"])}
    beginning = time.monotonic()
    proc = subprocess.run(test["command"], cwd=settings["WORKING_DIRECTORY"],
                          env=env, timeout=settings["TIMEOUT"], capture_output=True)
    slug = name.removesuffix(".integration").removesuffix(".unit") + "-fresh"
    receipt = {"name":name, "command":test["command"], "status":proc.returncode,
               "seconds":round(time.monotonic() - beginning, 2)}
    (raw / (slug + ".json")).write_text(json.dumps(receipt, indent=2) + "\n")
    (raw / (slug + ".stdout")).write_bytes(proc.stdout)
    (raw / (slug + ".stderr")).write_bytes(proc.stderr)
    print(receipt, flush=True)
    assert proc.returncode == 0, proc.stderr

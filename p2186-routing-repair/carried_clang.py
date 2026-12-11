"""Run the registered carried and new native suites with the pinned Clang."""

import json
import os
from pathlib import Path
import subprocess
import sys
import time


SUITES = (
    "p2175_ordinary_if_edges.integration",
    "p2177_frozen_if_native.integration",
    "p2186_ordinary_control.integration",
)


def main(clang, inventory_file):
    inventory_path = Path(inventory_file).resolve()
    inventory = json.loads(inventory_path.read_bytes())
    registered = {test["name"]: test for test in inventory["tests"]}
    results = []
    for name in SUITES:
        test = registered[name]
        command = test["command"].copy()
        compiler = next(index for index, value in enumerate(command)
                        if value == "/usr/bin/gcc")
        command[compiler] = str(Path(clang).resolve())
        properties = {item["name"]: item["value"] for item in test["properties"]}
        environment = os.environ.copy()
        environment.update(value.split("=", 1)
                           for value in properties.get("ENVIRONMENT", ()))
        started = time.monotonic()
        with inventory_path.with_name(f"{name}.clang.log").open("wb") as log:
            process = subprocess.run(
                command, cwd=properties["WORKING_DIRECTORY"], env=environment,
                stdout=log, stderr=subprocess.STDOUT, check=False,
                timeout=properties["TIMEOUT"],
            )
        row = {
            "name": name, "command": command, "exit": process.returncode,
            "seconds": round(time.monotonic() - started, 2),
        }
        results.append(row)
        print(json.dumps(row), flush=True)
    return int(any(row["exit"] for row in results))


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))

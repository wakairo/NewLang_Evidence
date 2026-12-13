"""Replay resource failures on the same pinned compiler and retain the first results."""
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parent
final = root / "final"
build = root / "build"
previous = root / "candidate/fixed-output-first"
previous.mkdir(exist_ok=True)
head = (final / "normal-head.txt").read_text().strip()
assert subprocess.check_output(["git", "-C", root / "source", "rev-parse", "HEAD"]).decode().strip() == head
suite = ET.parse(final / "normal.xml").getroot()
inventory = json.loads((final / "normal-inventory.json").read_bytes())
assert len(suite.findall("testcase")) == len(inventory["tests"]) == 1504
known = {n["name"]: n["command"] for n in inventory["tests"]}
retry = []
for case in suite.findall("testcase"):
    first = case.find("failure")
    if first is None:
        continue
    name = case.get("name")
    output = case.findtext("system-out", default="")
    match = re.search(r"FileExistsError: \[Errno 17\] File exists: '([^']+)'", output)
    if match:
        folder = Path(match[1])
        assert folder.parent == build and str(folder) in known[name], (name, folder)
        assert folder.name.startswith(name.split("_")[0] + "-")
        if folder.exists():
            assert folder.is_dir() and not folder.is_symlink()
            folder.rename(previous / folder.name)
    else:
        assert first.get("message") == "Timeout", (name, first.attrib, output[-1000:])
    retry.append(name)
    print(name, first.get("message"), match[1] if match else "serial retry", flush=True)
if retry:
    assert len(retry) == int(suite.get("failures"))
    regex = "^(" + "|".join(map(re.escape, retry)) + ")$"
    with (final / "normal-runtime-retry.log").open("x") as log:
        subprocess.run(["ctest", "--test-dir", build, "--parallel", "1", "-R", regex,
                        "--output-on-failure", "--output-junit", final / "normal-runtime-retry.xml"],
                       stdout=log, stderr=subprocess.STDOUT, check=True)

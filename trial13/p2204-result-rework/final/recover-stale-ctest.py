"""Hold only the old outputs which stopped an exact-head test before execution."""
import ast
import json
from pathlib import Path
import re
import shutil
import sys
import xml.etree.ElementTree as ET


build, logs = map(Path, sys.argv[1:])
build = build.resolve(strict=True)
inventory = json.loads((logs / "ctest-inventory.json").read_text())["tests"]
argv = {test["name"]: test["command"] for test in inventory}
cases = ET.parse(logs / "full.xml").getroot().findall("testcase")
failures = [case for case in cases if case.find("failure") is not None]
selected = {}
for case in failures:
    name = case.attrib["name"]
    message = case.findtext("system-out")
    path_match = re.search(r"^FileExistsError: \[Errno 17\] File exists: ('.+')$", message, re.M)
    assert path_match, (name, message)
    path = Path(ast.literal_eval(path_match[1]))
    assert path.parent == build and path.is_dir() and not path.is_symlink(), path
    assert str(path) in argv[name], (name, argv[name])
    assert not (path / ".git").exists(), path
    selected[name] = path

assert set(selected.values()) and len(set(selected.values())) == len(failures)
hold = logs / "prior-ctest-outputs/fresh-retry"
hold.mkdir()
for name, path in sorted(selected.items()):
    shutil.move(path, hold / path.name)
    print(name, path, hold / path.name, sep="\t")
selection = "^(" + "|".join(re.escape(name) for name in selected) + ")$"
(logs / "fresh-selection.txt").write_text(selection + "\n")

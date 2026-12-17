"""Validate the same complete CTest inventory in disk-bounded groups."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

mode, compiler = sys.argv[1:]
assert mode in ("normal", "address", "undefined")
sanitizer = "none" if mode == "normal" else mode
build = Path(mode + "-build")
raw = Path("raw") / (mode + "-qualification")
raw.mkdir()
baseline = Path("baseline-build").resolve()
reference = json.loads(Path("raw/normal-full-inventory.json").read_bytes())["tests"]
names = [test["name"] for test in reference]
assert names and len(set(names)) == len(names)

def command(args, log):
    with (raw / log).open("wb") as stream:
        return subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT).returncode

def checked(args, log):
    status = command(args, log)
    if status:
        raise SystemExit(f"{log} exited {status}")

def git(*args):
    return subprocess.check_output(["git", "-C", "source", *args], text=True).strip()

pin = git("show", "-s", "--format=%H %T %P")
assert not git("status", "--porcelain=v1")
assert pin == Path("raw/final-qualified-pin.txt").read_text().strip()
(raw / "pin.txt").write_text(pin + "\n")
checked([compiler, "--version"], "compiler-version.log")
args = ["cmake", "-S", "source", "-B", str(build), "-G", "Unix Makefiles",
        "-DNEWLANG_FRONTEND_ONLY=ON", "-DBUILD_TESTING=ON",
        "-DCMAKE_BUILD_TYPE=Release", f"-DCMAKE_C_COMPILER={compiler}",
        "-DCMAKE_C_FLAGS_RELEASE=-O2 -DNDEBUG -fno-pie",
        "-DCMAKE_EXE_LINKER_FLAGS=-no-pie", "-DNEWLANG_SANITIZER=" + sanitizer]
(raw / "configuration.json").write_text(json.dumps(args, indent=2) + "\n")
checked(args, "configure.log")
checked(["ctest", "--test-dir", str(build), "--show-only=json-v1"], "inventory.json")
sanitizer_names = [x["name"] for x in json.loads((raw / "inventory.json").read_bytes())["tests"]]
assert sanitizer_names == names, (len(sanitizer_names), len(names))

# Target paths come from the configured normal inventory and Makefile link
# recipes. Only those executable targets are removed between runs.
targets = set()
for recipe in (build / "CMakeFiles").glob("*.dir/link.txt"):
    name = recipe.parent.name.removesuffix(".dir")
    if re.search(r" -o " + re.escape(name) + r"(?:\s|$)", recipe.read_text()):
        targets.add(name)

groups = []
group = []
needed = {"newlangc"}
for test in reference:
    assert test.get("command"), test["name"]
    paths = {Path(arg).name for arg in test["command"]
             if Path(arg).parent == baseline and Path(arg).name in targets}
    if group and (len(needed | paths) > 34 or len(group) == 72):
        groups.append((group, needed))
        group, needed = [], {"newlangc"}
    group.append(test["name"])
    needed |= paths
if group:
    groups.append((group, needed))
assert [name for group, _ in groups for name in group] == names

def capacity():
    v = os.statvfs(".")
    return {"free_bytes": v.f_bavail * v.f_frsize, "free_inodes": v.f_favail}


def run_tests(args, label):
    log = raw / (label + "-ctest.log")
    with log.open("wb") as stream:
        child = subprocess.Popen(args, stdout=stream, stderr=subprocess.STDOUT)
        while True:
            try:
                return child.wait(timeout=15)
            except subprocess.TimeoutExpired:
                if capacity()["free_inodes"] < 6500:
                    with (raw / (label + "-packing-during-ctest.log")).open("ab") as packing:
                        subprocess.run(["python3", "-B", "pack-ctest-outputs.py",
                                        str(build), str(log)], stdout=packing,
                                       stderr=subprocess.STDOUT, check=True)


records = []
for index, (group, needed) in enumerate(groups, 1):
    label = f"group-{index:02}"
    record = {"group": index, "tests": group, "targets": sorted(needed),
              "capacity_before": capacity()}
    records.append(record)
    (raw / "groups.json").write_text(json.dumps(records, indent=2) + "\n")
    if record["capacity_before"]["free_inodes"] < 4000:
        raise SystemExit(f"{label} has insufficient temporary inode headroom")
    print(mode, label, len(group), "tests", len(needed), "targets",
          record["capacity_before"], flush=True)
    config = ["cmake", "--build", str(build), "--parallel", "4", "--target"]
    checked(config + sorted(needed), label + "-build.log")
    case_file = raw / (label + "-tests.txt")
    case_file.write_text("\n".join(group) + "\n")
    cmd = ["ctest", "--test-dir", str(build), "--parallel", "4",
           "--tests-from-file", str(case_file.resolve()), "--no-tests=error",
           "--output-on-failure"]
    status = run_tests(cmd, label)
    shutil.copyfile(build / "Testing/Temporary/LastTest.log",
                    raw / (label + "-ctest-details.log"))
    record["status"] = status
    record["capacity_after"] = capacity()
    (raw / "groups.json").write_text(json.dumps(records, indent=2) + "\n")
    if status:
        raise SystemExit(status)
    log = (raw / (label + "-ctest.log")).read_text(errors="replace")
    assert f"100% tests passed, 0 tests failed out of {len(group)}" in log
    checked(["python3", "-B", "pack-ctest-outputs.py", str(build),
             str(raw / (label + "-ctest.log"))], label + "-pack.log")
    if index < len(groups):
        for target in needed - {"newlangc"} - groups[index][1]:
            binary = build / target
            if binary.is_file() and not binary.is_symlink():
                binary.unlink()

assert pin == git("show", "-s", "--format=%H %T %P")
assert not git("status", "--porcelain=v1")
(raw / "newlangc.sha256").write_text(
    hashlib.sha256((build / "newlangc").read_bytes()).hexdigest() + "\n")
(raw / "status.txt").write_text(f"{len(names)}/{len(names)} pass\n")
print(mode, "full CTest", len(names), "/", len(names), flush=True)

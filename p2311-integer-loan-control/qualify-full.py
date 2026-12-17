"""Run the whole frontend CTest inventory at the pinned final tree."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

mode, compiler = sys.argv[1:]
assert mode in ("normal", "address", "undefined")
workers = os.environ.get("P2311_WORKERS", "4")
assert workers in ("1", "2", "3", "4")
build = Path(f"{mode}-build")
raw = Path("raw") / f"{mode}-qualification"
raw.mkdir()
pin = Path("raw/final-qualified-pin.txt").read_text().strip()
names = [x["name"] for x in json.loads(Path("raw/normal-full-inventory.json").read_bytes())["tests"]]

def head():
    return subprocess.check_output(["git", "-C", "source", "show", "-s",
                                    "--format=%H %T %P"], text=True).strip()

def invoke(args, log):
    with (raw / log).open("wb") as stream:
        status = subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT).returncode
    if status:
        raise SystemExit(f"{log}: exit {status}")

def capacity(label):
    stat = os.statvfs(".")
    with (raw / "capacity.jsonl").open("a") as stream:
        stream.write(json.dumps({"phase": label, "free_inodes": stat.f_favail,
                                 "free_bytes": stat.f_bavail * stat.f_frsize}) + "\n")
    return stat.f_favail

assert head() == pin
assert not subprocess.check_output(["git", "-C", "source", "status", "--porcelain=v1"])
(raw / "pin.txt").write_text(pin + "\n")
invoke([compiler, "--version"], "compiler-version.log")
options = ["cmake", "-S", "source", "-B", str(build), "-G", "Unix Makefiles",
           "-DNEWLANG_FRONTEND_ONLY=ON", "-DBUILD_TESTING=ON",
           "-DCMAKE_BUILD_TYPE=Release", f"-DCMAKE_C_COMPILER={compiler}",
           "-DCMAKE_C_FLAGS_RELEASE=-O2 -DNDEBUG",
           "-DNEWLANG_SANITIZER=" + ("none" if mode == "normal" else mode)]
(raw / "configuration.json").write_text(json.dumps(options, indent=2) + "\n")
capacity("before configuration")
invoke(options, "configure.log")
build_command = ["cmake", "--build", str(build), "--parallel", workers]
test_command = ["ctest", "--test-dir", str(build), "--parallel", workers,
                "--output-on-failure"]
(raw / "commands.json").write_text(json.dumps([options, build_command, test_command],
                                            indent=2) + "\n")
invoke(build_command, "build.log")
invoke(["ctest", "--test-dir", str(build), "--show-only=json-v1"], "inventory.json")
assert [x["name"] for x in json.loads((raw / "inventory.json").read_bytes())["tests"]] == names
digest = hashlib.sha256((build / "newlangc").read_bytes()).hexdigest()
(raw / "newlangc.sha256").write_text(digest + "\n")
print(mode, "running", len(names), "tests", digest, flush=True)
assert capacity("before CTest") > 10000
log = raw / "ctest.log"
with log.open("wb") as stream:
    test = subprocess.Popen(test_command, stdout=stream, stderr=subprocess.STDOUT)
    while True:
        try:
            status = test.wait(timeout=20)
            break
        except subprocess.TimeoutExpired:
            if os.statvfs(".").f_favail < 18000:
                with (raw / "packing.log").open("ab") as out:
                    subprocess.run(["python3", "-B", "pack-ctest-outputs.py", str(build),
                                    str(log)], stdout=out, stderr=subprocess.STDOUT, check=True)
capacity("after CTest")
shutil.copyfile(build / "Testing/Temporary/LastTest.log", raw / "ctest-details.log")
assert head() == pin
assert not subprocess.check_output(["git", "-C", "source", "status", "--porcelain=v1"])
if status:
    raise SystemExit(status)
assert f"100% tests passed, 0 tests failed out of {len(names)}" in log.read_text(errors="replace")
(raw / "status.txt").write_text(f"{len(names)}/{len(names)} pass\n")
print(mode, "full CTest", len(names), "/", len(names), flush=True)

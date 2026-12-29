#!/usr/bin/env python3
"""Run the unmodified ways test and record the status and CPU time."""
from datetime import datetime, timezone
from pathlib import Path
import json
import os
import subprocess
import sys
import time

label, variant = sys.argv[1:]
evidence = Path(__file__).resolve().parent.parent
script = Path("/workspace/scratch/cycle22-p-constant/tests/p2596/ways.py")
python = Path("/workspace/NewLang_Compiler/.venv/bin/python3.12")
sdk = Path("/workspace/scratch/cycle7-p/.deps/toolchains/"
           "debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64")
build = evidence / {"base": "build-ways-baseline-debug",
                    "ae11": "build-singleton-full"}[variant]
logs = evidence / "ways-isolated"
logs.mkdir(exist_ok=True)
env = os.environ | {
    "PATH": f"{python.parent}:{sdk / 'bin'}:{os.environ['PATH']}",
    "PYTHONDONTWRITEBYTECODE": "1",
    "PYTHONHASHSEED": "0",
    "LC_ALL": "C",
    "ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1",
    "UBSAN_OPTIONS": "halt_on_error=1:print_stacktrace=1",
}
command = ["timeout", "--kill-after=5s", "300s", python, "-B", script,
           build / "newlangc", build / "newlangc_first_never",
           build / "newlangc_first_always"]
start = time.monotonic()
started = datetime.now(timezone.utc)
with (logs / f"{label}.stdout").open("xb") as output, (logs / f"{label}.stderr").open("xb") as errors:
    child = subprocess.Popen(command, stdout=output, stderr=errors, cwd=build, env=env)
    _, status, usage = os.wait4(child.pid, 0)
    child.returncode = os.waitstatus_to_exitcode(status)
report = {
    "label": label, "compiler": variant, "exit": child.returncode,
    "wall_seconds": time.monotonic() - start, "user_seconds": usage.ru_utime,
    "system_seconds": usage.ru_stime, "peak_rss_kib": usage.ru_maxrss,
    "started": started.isoformat(), "completed": datetime.now(timezone.utc).isoformat(),
}
with (logs / f"{label}.json").open("x") as sink:
    json.dump(report, sink, indent=2)
    sink.write("\n")
print(report)
for suffix in ("stdout", "stderr"):
    print((logs / f"{label}.{suffix}").read_text(), end="")
sys.exit(child.returncode)

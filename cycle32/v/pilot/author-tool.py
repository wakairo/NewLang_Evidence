"""Collect a command's private stdout, stderr, exit status, wall and child CPU time."""
import json
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import tempfile
import time

MAX_STREAM = 1024 * 1024


def bounded(stream):
    size = stream.tell()
    stream.seek(0)
    if size <= MAX_STREAM:
        return stream.read().decode(errors="replace"), size
    head = stream.read(MAX_STREAM // 2)
    stream.seek(-MAX_STREAM // 2, 2)
    return (head + b"\n[output capped]\n" + stream.read()).decode(errors="replace"), size


def main():
    duration = int(sys.argv[1])
    command = sys.argv[2:]
    shutil.copytree("/candidate", "/tmp/author")
    start = time.monotonic()
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        try:
            status = 0
            if command[0] == "why3" and command[1:2] != ["config"]:
                status = subprocess.run(["why3", "config", "detect"], cwd="/tmp/author",
                                        stdout=out, stderr=err, timeout=duration,
                                        check=False).returncode
            remaining = duration - (time.monotonic() - start)
            if status == 0:
                status = (subprocess.run(command, cwd="/tmp/author", stdout=out, stderr=err,
                                         timeout=remaining, check=False).returncode
                          if remaining > 0 else 124)
        except subprocess.TimeoutExpired:
            status = 124
        except FileNotFoundError:
            status = 127
            err.write(b"Executable not provided in the fixed image.")
        cpu = resource.getrusage(resource.RUSAGE_CHILDREN)
        stdout, out_size = bounded(out)
        stderr, err_size = bounded(err)
    print(json.dumps({"exit": status, "wall_s": time.monotonic() - start,
                      "cpu_s": cpu.ru_utime + cpu.ru_stime, "stdout": stdout,
                      "stderr": stderr, "stdout_bytes": out_size, "stderr_bytes": err_size}))


if __name__ == "__main__":
    main()

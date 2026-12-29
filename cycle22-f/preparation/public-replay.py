"""Compare the same fixed public set at CHECK and ordinary C17 stdout."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
import time

compiler, corpus, output = (Path(arg).resolve() for arg in sys.argv[1:4])
sources = sorted(corpus.glob("*/*.nl"))
assert len(sources) == 20389, len(sources)
diagnostic = re.compile(rb':(\d+):\d+[^\n]*?error[^\[\n]*\[([^\]]+)\]')


def measure(args, emit):
    start = time.monotonic()
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        p = subprocess.Popen(args, stdout=out, stderr=err, start_new_session=True)
        timed_out = False
        while True:
            pid, status, u = os.wait4(p.pid, os.WNOHANG)
            if pid:
                break
            if time.monotonic() - start > 150:
                timed_out = True
                os.killpg(p.pid, signal.SIGKILL)
                _, status, u = os.wait4(p.pid, 0)
                break
            time.sleep(.004)
        p.returncode = os.waitstatus_to_exitcode(status)
        err.seek(0)
        data = err.read()
        mark = diagnostic.search(data)
        line, code = (mark[1].decode(), mark[2].decode()) if mark else ("-", "-")
        digest = "-"
        if emit and p.returncode == 0:
            out.seek(0)
            digest = hashlib.file_digest(out, "sha256").hexdigest()
        return (p.returncode, int(timed_out), code, line, f"{time.monotonic()-start:.4f}",
                f"{u.ru_utime+u.ru_stime:.4f}", u.ru_maxrss, digest)


def examine(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return (path.relative_to(corpus), digest,
            *measure([compiler, "--check", path], False), *measure([compiler, path], True))


with output.open("w") as out, ThreadPoolExecutor(4) as pool:
    columns = ["exit", "timeout", "code", "line", "wall_s", "cpu_s", "max_rss_kib", "c_sha256"]
    out.write("\t".join(["path", "source_sha256", *[f"{mode}_{c}" for mode in
                       ("check", "emit") for c in columns]])+"\n")
    for i,row in enumerate(pool.map(examine,sources),1):
        out.write("\t".join(map(str,row))+"\n")
        if i % 1000 == 0:
            out.flush()
            print(i, flush=True)
print(len(sources))

"""The sources of the repository: does the prototype change what the compiler
answers, and how much of them can it read? (#2704)

    python3 corpus.py OLD_NEWLANGC NEW_NEWLANGC DIRECTORY [same | read | prove]"""
import collections
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

import ir
import prove


def files(where):
    return sorted(os.path.join(d, f) for d, _, fs in os.walk(where)
                  for f in fs if f.endswith(".nl"))


def out(*command):
    try:
        r = subprocess.run(command, capture_output=True, timeout=20)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return "out of time"


def same(job):
    old, new, path = job
    a = [out(c, path) for c in (old, new)]
    b = [out(c, "--check", path) for c in (old, new)]
    if "out of time" in a + b:
        return "out of time", path
    return ("same, accepted" if b[0][0] == 0 else "same, refused") if (
        a[0] == a[1] and b[0] == b[1]) else "DIFFERENT", path


def read(job):
    _, new, path = job
    got = collections.Counter()
    r = out(new, "--verification-ir", path)
    if r == "out of time":
        return {"out of time": 1}
    lines = [json.loads(x) for x in r[1].splitlines()]
    if not lines[0]["accepted"]:
        return {"refused": 1}
    if lines[-1] .get("complete") is not True:
        return {"INCOMPLETE": 1}
    got["accepted"] = 1

    def kinds(ops):
        for o in ops:
            if o["op"] == "unsupported":
                yield o["what"]
            if o["op"] == "if":
                yield from kinds(o["then"])
                yield from kinds(o["else"])
    for f in lines[1:-1]:
        if f["foreign"]:
            got["functions of C"] += 1
            continue
        got["functions"] += 1
        got["whole functions"] += not list(kinds(f["body"]))
    return got


def proved(job):
    _, new, path = job
    got = collections.Counter()
    try:
        r = out(new, "--verification-ir", path)
        if r == "out of time" or not json.loads(r[1].split(b"\n")[0])[
                "accepted"] or os.path.getsize(path) > 20000:
            return got, None
        unit = ir.Unit(new, path)
        whole = prove.Whole_unit(unit, {}, 500)
        for n, f in unit.functions.items():
            if f["foreign"]:
                continue
            for a in whole.decided(n):
                if "through" not in a:
                    got[a["kind"] + " " + a["answer"]] += 1
                if a["kind"] == "operation" and a["answer"] == "refuted":
                    return got, "%s %r" % (path, a)
        return got, None
    except SystemExit as e:
        return got, "%s %s" % (path, e)


def main():
    old, new, where, what = sys.argv[1:5]
    jobs = [(old, new, f) for f in files(where)]
    if len(sys.argv) > 5:
        jobs = jobs[::int(sys.argv[5])]
    total = collections.Counter()
    if what == "same":
        with ThreadPoolExecutor(6) as pool:
            for k, path in pool.map(same, jobs):
                total[k] += 1
                if not k.startswith("same"):
                    print(k, path)
    elif what == "read":
        with ThreadPoolExecutor(6) as pool:
            for got in pool.map(read, jobs):
                total.update(got)
    else:
        with ProcessPoolExecutor(4) as pool:
            for got, bad in pool.map(proved, jobs, chunksize=8):
                total.update(got)
                if bad:
                    print("LOOK", bad[:600])
    for k in sorted(total):
        print("%8d %s" % (total[k], k))


if __name__ == "__main__":
    main()

#!/usr/bin/python3 -I
"""Runs the real tool of the same name, and writes one line about it to /log/tools.jsonl.
Counts are taken from here, not from what the author says. Calls that a tool makes by itself are not counted."""
import fcntl, json, os, re, signal, subprocess, sys, threading, time

name = os.path.basename(sys.argv[0])
path = ":".join(p for p in os.environ["PATH"].split(":") if p != "/opt/logged")
env = os.environ | {"PATH": path}


def said(text):
    """What the tool itself reported, in a few words"""
    found = re.findall(r"Proved goals:\s+\d+ / \d+|\d+ alarms? generated|VERIFICATION \w+|\*\* \d+ of \d+ failed|(?:error|warning)\(\w+\)\[[\w-]+\]|\[-Wanalyzer[\w-]+\]", text)
    for word in ("Valid", "Unknown", "Timeout", "Invalid") if name == "why3" else ("unsat", "sat", "unknown", "timeout") if name == "z3" else ():
        n = len(re.findall(rf"(?m)(?:^|: ){word}\b", text))
        found += [f"{word} {n}"] if n else []
    return "; ".join(dict.fromkeys(found))[:400]


def log(row):
    try:
        with open("/log/tools.jsonl", "a") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.write(json.dumps(row) + "\n")
    except OSError:
        pass


me = f"{os.getpid()}-{time.time_ns()}"
row = {"id": me, "tool": name, "args": sys.argv[1:][:40], "for": os.environ.get("PILOT_FOR", ""), "turn": os.environ.get("PILOT_TURN", "")}
log(row | {"exit": None})
start, kept = time.time(), [b"", b""]
together = os.fstat(1).st_ino == os.fstat(2).st_ino
p = subprocess.Popen([name, *sys.argv[1:]], env=env, executable=next(f"{d}/{name}" for d in path.split(":") if os.access(f"{d}/{name}", os.X_OK)),
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT if together else subprocess.PIPE)
signal.signal(signal.SIGPIPE, signal.SIG_IGN)
signal.signal(signal.SIGTERM, lambda *_: p.terminate())


def pass_on(source, to, n):
    while chunk := source.read1(65536):
        kept[n] = (kept[n] + chunk)[-200000:]
        try:
            os.write(to, chunk)
        except OSError:  # nobody reads it any more, as with `| head`. The record still wants the end
            pass


side = [threading.Thread(target=pass_on, args=(p.stderr, 2, 1))] if p.stderr else []
for t in side:
    t.start()
pass_on(p.stdout, 1, 0)
for t in side:
    t.join()
code = p.wait()
text = b"".join(kept).decode(errors="replace")
log(row | {"exit": code, "seconds": round(time.time() - start, 2), "said": said(text), "tail": text[-1500:]})
sys.exit(code if code >= 0 else 128 - code)

#!/usr/bin/python3 -I
"""Builds one candidate and runs the given cases, inside the box.
  grade.py c|pank CANDIDATE CASES.json REPORT.json [BUILD_DIR]
Prints what an author needs: compiler messages, and for each failed case the first operation that differs."""
import json, os, pathlib, resource, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
LIMIT = 16 << 20
STRICT = ["-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror", *(f"-fno-builtin-{f}" for f in ("malloc", "calloc", "realloc", "free"))]
WRAP = "-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=free"
MODES = {"normal": ["-O2"], "sanitized": ["-O1", "-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-fno-omit-frame-pointer", "-no-pie"]}
OPS = {1: "SNAPSHOT", 2: "QUERY", 3: "STATE", 4: "INTERVAL", 5: "DISPOSE", 6: "BEGIN", 7: "ADD", 8: "COMMIT", 9: "RECEIPT", 10: "RECOVER", 11: "RETIRE", 12: "FAULT", 13: "SIZE", 14: "REOPEN", 16: "SNAPSHOT_BATCH", 17: "SEED_SERIAL"}
KINDS = ["OK", "NO_GENERATION", "ABSENT", "FOUND", "RANGE", "INVALID", "ID_CONFLICT", "OOM", "WRITE_INTERRUPTED", "ACK_LOST", "READ_INTERRUPTED", "REPLAY"]
ENV = {"PATH": "/home/opam/.opam/4.14/bin:/usr/local/bin:/usr/bin:/bin", "LC_ALL": "C", "TZ": "UTC", "HOME": "/tmp",
       "ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1", "UBSAN_OPTIONS": "halt_on_error=1:print_stacktrace=1"}


def tool(command, seconds=180):
    try:
        p = subprocess.run(command, env=ENV, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=seconds)
        return p.returncode, p.stdout.decode(errors="replace")
    except subprocess.TimeoutExpired as e:
        return 124, (e.stdout or b"").decode(errors="replace") + f"\nstopped after {seconds} s"


def build(language, candidate, d):
    """{step: [exit, text]}, in order. Stops at the first refusal."""
    steps, inputs = {}, [str(candidate)]
    if language == "pank":
        steps["newlangc"] = tool(["newlangc", "--contracts=check", "--errors=some", "--emit-c-library", f"{d}/made", str(candidate), "--c-header", str(HERE / "pilot_abi.h")])
        if steps["newlangc"][0]:
            return steps
        inputs = [f"{d}/made.c"] + [f"{d}/made_extern.c"] * ((d / "made_extern.c").exists() and (d / "made_extern.c").stat().st_size > 0)
    for mode, flags in MODES.items():
        steps[mode] = tool(["gcc-14", *STRICT, *flags, "-I", str(HERE), *inputs, str(HERE / "driver.c"), WRAP, "-o", f"{d}/{mode}"])
        if steps[mode][0]:
            return steps
    return steps


def events(text):
    """The driver's own record of allocation and storage, by operation"""
    alloc, storage, bad, born, ended = [], [], [], {}, False
    for line in text.splitlines():
        if not line.startswith("PILOT\t"):
            continue
        _, what, *f = line.split("\t")
        if what == "alloc":
            op, name, role, count, size, replaced, ok, fault = map(int, f[1:])
            alloc.append({"action": "alloc", "op": op, "role": role, "success": bool(ok), "fault": bool(fault)})
            if ok:
                born[name] = (op, role)
                if replaced:
                    old, r = born.pop(replaced)
                    alloc.append({"action": "free", "op": op, "role": r, "new": old == op})
        elif what == "free":
            op, name, role = map(int, f)
            alloc.append({"action": "free", "op": op, "role": role, "new": born.pop(name)[0] == op})
        elif what == "live":
            alloc.append({"action": "live", "role": int(f[1])})
        elif what == "storage":
            op, index, value, result, fault = map(int, f[1:])
            storage.append({"action": f[0], "op": op, "index": index, "value": value, "result": result, "fault": bool(fault)})
        elif what == "violation":
            bad.append(f"the host refused a call: {' at operation count '.join(f)}")
        elif what == "end":
            ended = True
    return {"alloc": alloc, "storage": storage}, bad + ([] if ended else ["pilot_main did not return"])


def watch(case, seen):
    out = []
    for source, rows in seen.items():
        for rule in case.get(source, []):
            low, high, roles = rule.get("min", 1), rule.get("max"), rule.get("roles")
            want = {k: v for k, v in rule.items() if k not in ("min", "max", "roles")}
            n = sum((roles is None or r.get("role") in roles) and all(r.get(k) == v for k, v in want.items()) for r in rows)
            if n < low or high is not None and n > high:
                what = ", ".join(f"{k}={str(v).lower() if isinstance(v, bool) else v}" for k, v in want.items()) + (f", role in {roles}" if roles else "")
                out.append(f"{source} events with {what}: saw {n}, wanted {low if high == low else f'at least {low}' if high is None else f'{low} to {high}'}"
                           + (" (new=false is a resource from an earlier operation)" if "new" in want else ""))
    return out


def name(row):
    return f"{KINDS[row[0]] if row[0] < len(KINDS) else row[0]} {row[1]} {row[2]} {row[3]}"


def run(binary, case, seconds=10):
    """None when it passes, or the reason"""
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        try:
            p = subprocess.run([str(binary)], env=ENV, input=(" ".join(map(str, case["words"])) + "\n").encode(), stdout=out, stderr=err, timeout=seconds,
                               preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (LIMIT, LIMIT)))
            code = p.returncode
        except subprocess.TimeoutExpired:
            return f"did not end within {seconds} s"
        out.seek(0), err.seek(0)
        text, log = out.read(LIMIT).decode(errors="replace"), err.read(LIMIT).decode(errors="replace")
    try:
        rows = [[int(x) for x in l.split(" ")] for l in text.splitlines()]
        seen, bad = events(log)
    except (ValueError, KeyError):
        return "the output could not be read"
    why, want = [], case["expect"]
    n = next((i for i in range(max(len(rows), len(want))) if i >= len(rows) or i >= len(want) or rows[i] != want[i]), None)
    if n is not None:
        o = case["words"][1 + 6 * n:7 + 6 * n]
        why.append(f"operation {n}" + (f" {OPS.get(o[0], o[0])}({', '.join(map(str, o[1:]))})" if o else "") + f": wanted {name(want[n]) if n < len(want) else 'nothing'}, got {name(rows[n]) if n < len(rows) else 'nothing'}")
    other = [l for l in log.splitlines() if not l.startswith("PILOT\t")]
    why += bad[:3] + ([f"exit status {code}"] if code else []) + (watch(case, seen)[:3] if not bad else []) + other[:12]
    return "\n    ".join(why) or None


def main():
    language, candidate, cases, report = sys.argv[1], *map(pathlib.Path, sys.argv[2:5])
    cases = json.loads(cases.read_text())
    with tempfile.TemporaryDirectory() as t:
        d, src = pathlib.Path(t), pathlib.Path(t) / ("candidate.c" if language == "c" else "candidate.nl")
        steps = {"source": (1, "there is no " + candidate.name)}
        if candidate.is_file():
            shutil.copy(candidate, src)
            steps = build(language, src, d)
        built, results = not any(s[0] for s in steps.values()), {}
        for c in cases if built else []:
            results[c["id"]] = {m: run(d / m, c) for m in MODES}
        if built and len(sys.argv) > 5:
            keep = pathlib.Path(sys.argv[5])
            keep.mkdir(exist_ok=True)
            for m in MODES:
                shutil.copy(d / m, keep / m)
    good = [k for k, r in results.items() if not any(r.values())]
    report.write_text(json.dumps({"built": built, "steps": {k: {"exit": e, "text": t[-20000:]} for k, (e, t) in steps.items()}, "passed": good, "total": len(cases), "cases": results}))
    for k, (e, t) in steps.items():
        if e or t.strip():
            print(f"[{k}] {'refused' if e else 'accepted'}\n{t.strip()[:6000]}")
    print(f"BUILD {'ok' if built else 'FAILED'}. EXAMPLES {len(good)} of {len(cases)} pass.")
    for k, r in list((k, r) for k, r in results.items() if any(r.values()))[:6]:
        m = "normal" if r["normal"] else "sanitized"
        print(f"- {k} ({m} build): {r[m]}"[:1500])


main()

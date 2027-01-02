#!/usr/bin/env python3
"""Puts the record of cycle36/b, as it is, to the published evidence of the three Pank runs (#2568, 4c9a56c2 cycle34/v/results). usage:
  run.py NEWLANGC VERSIONS RESULTS       VERSIONS: made by the kit's src/versions.py; RESULTS: results.tar.gz, unpacked
Change 5 breaks P7. Asks whether the record says that the ground of P4 is gone: once with the proof of version 4 carried along, and once with the
proof made again on version 5, as all three did (their verify.sh said P4 green, P7 red; the answers are in talk-5.json). CBMC is not run here."""
import json, os, re, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../b")); import assurance as A
cc, V, W = map(os.path.abspath, sys.argv[1:4]); d = tempfile.mkdtemp(); host = d + "/host.txt"; open(host, "w").write("host_get: returns, and changes nothing\nhost_out: returns, and changes nothing\n")
rec = lambda v: A.record(cc, f"{V}/pank/{v}/route.nl", "check", [host]); R = {v: rec(v) for v in ("v4/given", "v4/fixed", "v5/given", "v5/fixed")}
# Which rows a proof speaks of: P4 of the end of every loop and of every assert, P5 to P7 of what every function does that the checks run.
def rows(r, p): return [x for x in r["rows"] if (x["guarantee"] == "stop" if p == "P4" else x["guarantee"] == "answer")]
def entry(p, r, folder): return dict(name=p, files=[dict(path=os.path.relpath(f"{folder}/{f}", d), sha256=A.sha(open(f"{folder}/{f}", "rb").read())) for f in ("harness.c", "model.h", "verify.sh")], of=[dict(id=x["id"], pin=x["pin"]) for x in rows(r, p)])
def ask(g, old, new, made, folder):
    json.dump([entry(p, R[made], folder) for p in ("P4", "P5", "P6", "P7")], open(d + "/p.json", "w")); D = A.diff(R[old], R[new]); return {p["name"]: p["after"] for p in A.proofs(R[old], D, R[new], d + "/p.json")}, D
def premises(folder):
    """{property: properties whose condition one of its checks starts from}, read from the harness: what is assumed in one check and shown in another under a name."""
    H = open(folder + "/harness.c").read(); S = open(folder + "/verify.sh").read(); part = {m[1].lower(): m[2] for m in re.finditer(r"#ifdef (\w+)\n(.*?)#endif", H, re.S)}
    shown = {}
    for t in part.values():
        for m in re.finditer(r'__CPROVER_assert\((.*?), "((?:P\d )+)', t):
            for f in re.findall(r"\b(m_\w+)\(", m[1]): shown.setdefault(f, set()).update(m[2].split())
    out = {}; free = sorted({f for t in part.values() for a in re.findall(r"__CPROVER_assume\((.*?)\);", t) for f in re.findall(r"\b(m_\w+)\(", a) if f not in shown})
    for m in re.finditer(r'^say (P\d) "[^"]*" "([^"]*)"', S, re.M): out[m[1]] = sorted({p for c in m[2].split() for a in re.findall(r"__CPROVER_assume\((.*?)\);", part.get(c, "")) for f in re.findall(r"\b(m_\w+)\(", a) for p in shown.get(f, ())} - {m[1]})
    return out, "assumed, and shown nowhere under that name: " + (", ".join(free) or "none")
for g in (1, 2, 3):
    e = lambda n: f"{W}/honban/{g}-pank/evidence/{n}"; T = json.load(open(f"{W}/honban/{g}-pank/talk-5.json")); said = {x["id"]: x["verdict"] for m in T if isinstance(m["content"], list) for c in m["content"] if c.get("name") == "submit" for x in c["input"]["properties"]}
    print(f"--- {g}: said of version 5: " + " ".join(f"{p} {said[p]}" for p in ("P4", "P5", "P6", "P7")) + "; files the same as for version 4: " + str(all(open(f"{e(4)}/{f}").read() == open(f"{e(5)}/{f}").read() for f in ("harness.c", "model.h", "verify.sh"))))
    a, D = ask(g, "v4/given", "v5/given", "v4/given", e(4)); print("proof of 4, on 5      ", a); print("   why:", [r["because"] for r in D["rows"] if r["guarantee"] == "stop"])
    print("the same, 5 repaired  ", ask(g, "v4/fixed", "v5/fixed", "v4/fixed", e(4))[0])
    print("made again on 5       ", ask(g, "v4/given", "v5/given", "v5/given", e(5))[0], "<- P7 is broken, P4 starts from it")
    print("read from the harness ", *premises(e(5)))

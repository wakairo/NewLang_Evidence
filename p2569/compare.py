"""Do two compilers give the same verdict and diagnostics, and how long do they take? (#2545)
usage: same.py OLD NEW OUT.jsonl SET.jsonl...   each line of a set has "source", and maybe "id"
Compares the exit code, stdout and stderr of --check. The order of the two runs alternates."""
import json, os, resource, subprocess, sys
from multiprocessing import Pool
OLD, NEW, OUT, *SETS = sys.argv[1:]
def run(nl, text):
    a = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    q = subprocess.run([nl, "--check", "/dev/stdin"], input=text, capture_output=True, text=True)
    return (q.returncode, q.stdout, q.stderr), resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime - a
def one(z):
    name, i, text = z
    r = {}
    for nl in ((OLD, NEW) if i % 2 else (NEW, OLD)):
        r[nl] = run(nl, text)
    (a, s), (b, t) = r[OLD], r[NEW]
    return dict(set=name, n=i, exit=a[0], new_exit=b[0], same=a == b, old=round(s, 4), new=round(t, 4))
def table(R):
    q = lambda v, p: sorted(v)[min(len(v) - 1, int(p * len(v)))]
    print(len(R), "programs,", sum(not r["same"] for r in R), "with another answer")
    for name in ["all", *sorted({r["set"] for r in R})]:
        for what, ok in (("accepted", True), ("refused", False)):
            z = [r for r in R if name in ("all", r["set"]) and (r["exit"] == 0) == ok]
            if z:
                print(f"{name} {what} {len(z)}:", " -> ".join("sum %.1f med %.3f p95 %.3f p99 %.3f max %.2f" % (
                    sum(v), q(v, .5), q(v, .95), q(v, .99), max(v)) for v in ([r[k] for r in z] for k in ("old", "new"))))
if __name__ == "__main__":
    Z = []
    for f in SETS:
        for i, line in enumerate(open(f)):
            d = json.loads(line)
            if "source" in d:
                Z.append((os.path.basename(f).removesuffix(".jsonl"), i, d["source"]))
    with Pool(4) as p, open(OUT, "w") as o:
        R = []
        for r in p.imap_unordered(one, Z, 4):
            o.write(json.dumps(r) + "\n"); R.append(r)
    table(R)

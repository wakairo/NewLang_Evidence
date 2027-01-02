"""asserts.py NEWLANGC DIR...: how many asserts there are, and how many sources are refused for what stands in the condition of one."""
import collections, glob, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
cc = sys.argv[1]; n = collections.Counter(); where = collections.Counter(); kinds = collections.Counter()
def one(f): return f, open(f, errors="replace").read(), subprocess.run([cc, "--check", f], capture_output=True, text=True, errors="replace")
def conditions(t):
    t = re.sub(r"//[^\n]*", "", t)
    for m in re.finditer(r"\bassert\s*\(", t):
        k, i = 1, m.end()
        while k and i < len(t): k += (t[i] in "({") - (t[i] in ")}"); i += 1
        yield t[m.end():i - 1]
files = sorted(f for d in sys.argv[2:] for f in glob.glob(d + "/**/*.nl", recursive=True))
with ThreadPoolExecutor(4) as e:
    for f, t, r in e.map(one, files):
        c = list(conditions(t)); n["sources"] += 1; n["sources with an assert"] += bool(c); n["asserts"] += len(c)
        hit = "ASSERT-CONDITION-PROFILE" in r.stderr; n["sources refused for the condition of an assert"] += hit
        if hit: where["/".join(f.split("/")[-3:-1])] += 1; print(f.split("tests/")[-1], r.stderr.splitlines()[0].split(": ", 1)[0].rsplit("/")[-1])
        for x in c: kinds["computes (+ - * / % << >>)" if re.search(r"[\w)}]\s*(\+|-|\*|/|%|<<|>>)%?\s*[\w({]", x) else "calls or reads" if re.search(r"\b(?!u8|u16|u32|u64|i8|i16|i32|i64|usize|m8|m16|m32|m64)[a-z_]\w*\s*[(<]\w", x) else "names and literals alone"] += 1
print(dict(n)); print("the conditions:", dict(kinds)); print("where:", where.most_common(8))

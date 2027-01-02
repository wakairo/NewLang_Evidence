"""stops.py NEWLANGC DIR [CODE]: for each refused .nl under DIR, how far its duties can be listed, and what stands at the place where the list ends."""
import collections, glob, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
cc, where = sys.argv[1:3]
def one(f):
    r = subprocess.run([cc, "--verification-ir", f], capture_output=True, text=True, errors="replace")
    try: L = [json.loads(x) for x in r.stdout.splitlines()]
    except ValueError: return f, None
    return f, (r.returncode, L, (re.findall(r"error\((\w+)\)\[([A-Z0-9-]+)\]", r.stderr) or [("?", "?")]))
files = sorted(glob.glob(where + "/**/*.nl", recursive=True)); n = collections.Counter(); codes = collections.Counter(); first = collections.Counter()
with ThreadPoolExecutor(4) as e:
    for f, x in e.map(one, files):
        if x is None: n["no answer"] += 1; continue
        k, L, c = x
        if k == 0: continue
        n["refused"] += 1; F = [x for x in L[1:-1] if not x["foreign"]]; skip = [x for x in F if x.get("unread")]; bad = [x for x in F if not x["checked"] and not x.get("unread")]; tail = L[-1]
        if not F: n["a: no definition was read"] += 1; first[c[0][1]] += 1; continue
        n["functions, listed"] += len(F) - len(bad) - len(skip); n["functions, never come to"] += len(skip); n["functions, stopped inside"] += len(bad); n["duties listed"] += tail["needs"]; n["operations finished before the stop"] += sum(x["body"][0]["nodes"] for x in bad)
        if bad or skip: n["b: stops inside a definition"] += 1; codes[c[-1][1]] += 1
        elif tail["gaps"]: n["c: read to the end, with places the list has no form for"] += 1
        else: n["d: listed to the end, numbers are all that is left"] += 1
        if not bad and not L[0]["numbers_open"]: n["(c, d: refused outside of any definition)"] += 1
for k, v in sorted(n.items()): print("%7d %s" % (v, k))
print("before any definition:", first.most_common(6)); print("inside a definition:", codes.most_common(14))

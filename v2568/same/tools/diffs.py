"""版の間で変わった行を、関数ごとに、動く行と約束・注記の行に分けて数える：python3 diffs.py c|pank FILE0 FILE1 …"""
import difflib, re, sys


def split(p, nl):
    fs, cur, pend, ina, inc = {}, "(top)", [], False, False
    get = lambda k: fs.setdefault(k, ([], []))
    for l in open(p).read().splitlines():
        t = l.strip()
        if not t: continue
        if ina or inc:
            if ina: (pend if cur == "(top)" else get(cur)[1]).append(t)
            if "*/" in t:
                if ina and cur == "(top)" and lib: get("(top)")[1].extend(pend); pend = []
                ina = inc = False
            continue
        if t.startswith(("/*@", "//@")):
            lib = t in ("/*@", "/*@ ghost") or t.startswith("//@@")
            (get("(top)")[1] if lib and t.startswith("//@@") else pend if cur == "(top)" else get(cur)[1]).append(t)
            ina = t.startswith("/*@") and "*/" not in t
            continue
        if t.startswith("/*"): inc = "*/" not in t; continue
        if t.startswith("//"): continue
        m = re.match(r"(?:export\(c\) )?fn (\w+)" if nl else r"(?:static |const |struct |int |size_t |bool )+[\w ]*?\*?(\w+)\(", l)
        if m and cur == "(top)": cur = m[1]; get(cur)[1].extend(pend); pend = []
        t = re.sub(r"/\*.*?\*/", "", t); t = re.sub(r"\s*(//|/\*).*", "", t).strip()
        if t: get(cur)[0].append(t)
        if l.startswith("}"): cur = "(top)"
    get("(top)")[1].extend(pend)
    return fs


def d(a, b):
    m = [l for l in list(difflib.unified_diff(a, b, lineterm="", n=0))[2:] if l[:2] != "@@"]
    return sum(l[0] == "+" for l in m), sum(l[0] == "-" for l in m)


if __name__ == "__main__":
    F = [split(p, sys.argv[1] == "pank") for p in sys.argv[2:]]
    print("動く行/約束と注記の行", [tuple(sum(len(v[i]) for v in f.values()) for i in (0, 1)) for f in F])
    T = [[0] * 4 for _ in F[1:]]
    for k in dict.fromkeys(k for f in F for k in f):
        g = [f.get(k, ([], [])) for f in F]; r = []
        for i in range(len(F) - 1):
            x = d(g[i][0], g[i + 1][0]) + d(g[i][1], g[i + 1][1]); T[i] = [a + b for a, b in zip(T[i], x)]
            r.append("動く行 +%d-%d 約束 +%d-%d" % x if any(x) else "同じ")
        print(f"{k:10}", " | ".join(r))
    print("合計      ", " | ".join("動く行 +%d-%d 約束 +%d-%d" % tuple(t) for t in T))

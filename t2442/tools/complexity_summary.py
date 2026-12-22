#!/usr/bin/env python3
"""measure.py のTSVから、中央値・最小-最大・段数2倍ごとの指数を出す。"""
import csv, math, statistics as st, sys
from collections import defaultdict
d = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1]), delimiter="\t"):
    if r["run"] != "0": d[r["build"], r["shape"], r["rev"], int(r["n"])].append((float(r["cpu_s"]), int(r["maxrss_kib"]), r["exit"], float(r["wall_s"])))
print("build shape rev n | runs exit | cpu_ms median [min-max] cv% | wall_ms | rss_KiB median | exponent(vs n/2), exponent excl. n=1 base")
for (b, k, v, n), x in sorted(d.items()):
    c = [i[0] * 1e3 for i in x]; m = st.median(c); base = st.median(i[0] * 1e3 for i in d[b, k, v, 1])
    e = f"{math.log2(m / st.median(i[0]*1e3 for i in d[b,k,v,n//2])):.2f}" if (b, k, v, n // 2) in d and n > 100 else "-"
    if e != "-":
        lo = st.median(i[0]*1e3 for i in d[b,k,v,n//2]) - base
        e += f" {math.log2((m - base) / lo):.2f}"
    print(b, k, v, n, "|", len(x), "/".join(sorted({i[2] for i in x})), "|", f"{m:.1f} [{min(c):.1f}-{max(c):.1f}] {100*st.stdev(c)/st.mean(c):.0f}", "|", f"{st.median(i[3]*1e3 for i in x):.1f}", "|", round(st.median(i[1] for i in x)), "|", e)

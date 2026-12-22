#!/usr/bin/env python3
"""tests.tsv.gz（1行=1試験1job）と、保存用の表（行=試験、列=job）を相互に変換する。
  matrix.py pack   data/tests.tsv.gz data/tests_matrix.tsv.xz
  matrix.py unpack data/tests_matrix.tsv.xz data/tests.tsv.gz
値は百分の1秒。合格以外は「値:状態」。空欄はそのjobに無い試験。"""
import gzip, lzma, sys
from collections import defaultdict
if sys.argv[1] == "pack":
    jobs, d = {}, defaultdict(dict)
    with gzip.open(sys.argv[2], "rt") as f:
        next(f)
        for l in f:
            j, t, s, x = l.rstrip("\n").split("\t"); jobs[j] = 1
            d[t][j] = f"{round(float(x) * 100)}" + ("" if s == "Passed" else ":" + s)
    js = sorted(jobs, key=int)
    with lzma.open(sys.argv[3], "wt", preset=6) as o:
        o.write("test\t" + "\t".join(js) + "\n")
        for t in sorted(d): o.write(t + "\t" + "\t".join(d[t].get(j, "") for j in js) + "\n")
else:
    with lzma.open(sys.argv[2], "rt") as f, gzip.open(sys.argv[3], "wt", 1) as o:
        js = next(f).rstrip("\n").split("\t")[1:]; o.write("job\ttest\tstatus\tsec\n")
        for l in f:
            t, *v = l.rstrip("\n").split("\t")
            for j, x in zip(js, v):
                if x: a, _, s = x.partition(":"); o.write(f"{j}\t{t}\t{s or 'Passed'}\t{int(a) / 100}\n")

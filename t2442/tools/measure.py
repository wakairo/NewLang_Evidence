#!/usr/bin/env python3
"""版×build×形×段数を、回ごとに順番を混ぜて測る。出力はTSV（1行1実行）。
使い方: measure.py RUNS OUT.tsv  （runone, in/, b-<版>-<build>/newlangc が要る）"""
import itertools, random, subprocess, sys
runs, out = int(sys.argv[1]), sys.argv[2]
REV, BUILD = ("e39871c6", "151ddf83"), ("Release", "Debug")
SHAPE, N = ("copy", "copyplain", "ari"), (1, 100, 200, 400, 800)
rng = random.Random(2442)
cells = list(itertools.product(REV, BUILD, SHAPE, N))
with open(out, "w") as o:
    o.write("run\trev\tbuild\tshape\tn\twall_s\tcpu_s\tmaxrss_kib\texit\n")
    for r in range(runs + 1):               # 0回目は慣らしで、集計に入れない
        rng.shuffle(cells)
        for rev, b, k, n in cells:
            t = subprocess.run(["./runone", f"b-{rev}-{b}/newlangc", "--check", f"in/{k}{n}.nl"],
                               capture_output=True, text=True, check=True).stdout.strip()
            o.write(f"{r}\t{rev}\t{b}\t{k}\t{n}\t{t}\n")

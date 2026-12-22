#!/usr/bin/env python3
"""Actionsのjobログ(gz)から、試験ごとの所要時間とjobの内訳を取り出す。
使い方: parse_logs.py LOGDIR OUT_TESTS.tsv.gz OUT_JOBLOG.json"""
import glob, gzip, json, os, re, sys
from multiprocessing import Pool
TEST = re.compile(r"\s(\d+)/(\d+) Test\s+#\d+: (\S+) \.*\s*(Passed|\*\*\*\S+(?: \S+)*?|\S.*?)\s+([\d.]+) sec")
def one(p):
    jid = int(os.path.basename(p).split(".")[0])
    d = {"id": jid, "total": None, "ntests": 0}; rows = []
    with gzip.open(p, "rt", errors="replace") as f:
        for l in f:
            if " Test " in l:
                m = TEST.search(l)
                if m:
                    rows.append((jid, m[3], m[4].strip("*").strip(), float(m[5]))); d["total"] = int(m[2]); continue
            m = re.search(r"Z T7(?:53|62) (build|ctest)_wall_seconds=(\d+)", l)
            if m: d[m[1]] = int(m[2])
            m = re.search(r"Z T753 memory_peak_bytes=(\d+)", l)
            if m: d["mem_peak"] = int(m[1])
            m = re.search(r"Z T753 chosen CTest workers=(\d+)", l)
            if m: d["workers"] = int(m[1])
            m = re.search(r"Total Test time \(real\) =\s*([\d.]+)", l)
            if m: d["ctest_real"] = float(m[1])
            if "##[error]" in l: d.setdefault("errors", []).append(l.split("##[error]", 1)[1].strip()[:300])
    d["ntests"] = len(rows); d["test_sum"] = round(sum(r[3] for r in rows), 2)
    return d, rows
if __name__ == "__main__":
    logs = sorted(glob.glob(sys.argv[1] + "/*.log.gz")); js = []
    with Pool() as pool, gzip.open(sys.argv[2], "wt") as o:
        o.write("job\ttest\tstatus\tsec\n")
        for d, rows in pool.imap(one, logs, 16):
            js.append(d)
            for r in rows: o.write("%d\t%s\t%s\t%s\n" % r)
    json.dump(js, open(sys.argv[3], "w"), indent=0)

"""断られた回を、固定したコンパイラに流し直して、診断ごとに数える（外へは何も送らない）：python3 stuck.py 結果の場所 NEWLANGC 出力.json"""
import collections, concurrent.futures, json, pathlib, re, subprocess, sys, tempfile
DIAG = re.compile(r"^\S+?:(\d+):(\d+)-[\d:]+: error\((\w+)\)\[([\w-]+)\]: (.*)$", re.M)


def one(a):
    f, n, c = a
    with tempfile.TemporaryDirectory() as x:
        p = pathlib.Path(x) / "port.nl"
        p.write_text(c["code"])
        try:
            r = subprocess.run(["prlimit", "--as=4000000000", sys.argv[2], "--errors=some", "--emit-c-library", x + "/o", str(p)], capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired:
            return dict(run=f, n=n, rc="time", codes=c["codes"], diags=[], text="")
    src = c["code"].splitlines()
    return dict(run=f, n=n, rc=r.returncode, codes=c["codes"], refused=c["refused"], text=r.stderr, diags=[dict(line=int(l), col=int(k), kind=t, code=g, msg=m, src=src[int(l) - 1].strip() if int(l) <= len(src) else "") for l, k, t, g, m in DIAG.findall(r.stderr)])


if __name__ == "__main__":
    # 番号の無い回は、時間かメモリを使い切った回。ここでは60秒、4GBで切る
    jobs = [(p.stem, n, c) for p in sorted(pathlib.Path(sys.argv[1]).glob("q*.json")) for n, c in enumerate(json.loads(p.read_text())["compiles"], 1) if c["refused"]]
    with concurrent.futures.ThreadPoolExecutor(2) as e:
        rs = list(e.map(one, jobs))
    pathlib.Path(sys.argv[3]).write_text(json.dumps(rs, ensure_ascii=False, indent=1))
    print("断られた回", len(rs), " 今も断る", sum(r["rc"] != 0 for r in rs), " 診断", sum(len(r["diags"]) for r in rs))
    for k, v in collections.Counter(d["code"] for r in rs for d in r["diags"]).most_common():
        print(v, len({r["run"] for r in rs for d in r["diags"] if d["code"] == k}), k)

#!/usr/bin/env python3
"""断られたコードの記録を、候補のコンパイラに流し、「後の回に出た診断が、前の回でもう出ていたか」を数える。
  python3 replay.py COMPILER CORPUS.json [--base COMPILER] [--flag=--errors=all] [--only A] [--runs]
外へは何も送らない。出すのは数だけで、コードも名前も出さない。--base を付けると、受理と拒否が変わった回も数える。

言葉
  後の診断   1本の記録で、2回目より後に断られた時の、元の診断（1回に1つ）
  元からの行  その診断が指す行が、前の回のコードにもう有った物。無かった物は、後から書いた行なので、前もって知らせようが無い
  知らせた   候補が、その行を、診断が実際に出た回より前の検査で指した（行が同じなら種類は問わない。種類まで同じ数も出す）
  今は断らない 候補が、元の診断の行を、その回でもう断らない物（言語が広がった時に出る）。前もって知らせる必要が無いので、
             断られた回、後の診断、往復、底のどれからも外し、別に書く。同じ関数のほかの診断に隠れただけの物も混じりうる
  往復      元の記録で断られた回のうち、もう知らせてあった回を除いた数。作者が、知らせた所を全部1度で直した時の下限
  底        元からの行を、全部前もって知らせた時の往復。これより下は、診断のまとめ方では減らない
  空振り     最後に通った版まで、1文字も変わらずに残った行を指した診断。よそを直せば消えた物も入るので、
             今のmainの数との差で読む。通って終わった本だけで数える"""
import argparse, collections, difflib, json, pathlib, re, subprocess, sys, tempfile, time
DIAG = re.compile(r"(?m)^[^\s:]+:(\d+):\d+-[\d:]+: error\(\w+\)\[([\w-]+)\]")
TOOL = "EXTERN-HEADER"  # 試験の道具がヘッダを渡していなかった分。数えない


def diags(text):
    return list(dict.fromkeys((int(l), c) for l, c in DIAG.findall(text)))


def run(compiler, src, *flags, text=False):
    with tempfile.TemporaryDirectory() as x:
        f = pathlib.Path(x) / "port.nl"
        f.write_text(src)
        t = time.monotonic()
        try:
            p = subprocess.run([str(compiler), *flags, "--emit-c-library", "port", "port.nl"], cwd=x, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
            rc, out = p.returncode, p.stdout.decode(errors="replace")
        except subprocess.TimeoutExpired:
            rc, out = 124, ""
        return {"ok": rc == 0, "bad": rc < 0 or rc >= 124, "diags": diags(out), **({"text": out} if text else {}), "bytes": len(out.encode()), "seconds": time.monotonic() - t}


def steps(srcs):
    """隣り合う版の、変わらなかった行の対応。back[j][行] = j-1 での行"""
    lines, back = [[l.strip() for l in s.splitlines()] for s in srcs], [{}]
    for a, b in zip(lines, lines[1:]):
        m = {}
        for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
            m |= {j + k + 1: i + k + 1 for k in range(n)}
        back.append(m)
    return back


def study(r, said):
    snaps, n = r["snaps"], len(r["snaps"])
    back = steps([s["src"] for s in snaps])
    c = collections.Counter()
    trips = 0
    for j, s in enumerate(snaps):
        if s["ok"]:
            continue
        if TOOL in s["was"]:
            c["道具のせい"] += 1
            continue
        old = diags(s["was"])
        if said[j]["ok"] or old and old[0][0] not in {d[0] for d in said[j]["diags"]}:
            c["今は断らない（丸ごと通る）" if said[j]["ok"] else "今は断らない（その行だけ）"] += 1
            continue
        c["断られた"] += 1
        if not old:  # 行の無い診断（入口が無い、など）
            c["行の無い診断"] += 1
            trips += 1
            c["往復の底"] += 1
            continue
        line, code = old[0]
        where, l, i = [], line, j
        while i and l in back[i]:
            l, i = back[i][l], i - 1
            where.append((i, l))
        told = [(i, l) for i, l in where if l in {d[0] for d in said[i]["diags"]}]
        if any(not x["ok"] and TOOL not in x["was"] for x in snaps[:j]):
            c["後の診断"] += 1
            if where:
                c["元からの行"] += 1
                c["知らせた"] += bool(told)
                c["種類も同じ"] += any((l, code) in said[i]["diags"] for i, l in told)
                first, fl = where[-1]
                c["行が出た最初の回で知らせた"] += fl in {d[0] for d in said[first]["diags"]}
        trips += not told
        c["往復の底"] += not where
    c["往復"] = trips
    if snaps[-1]["ok"]:
        alive = {l: l for l in range(1, len(snaps[-1]["src"].splitlines()) + 1)}
        for j in range(n - 1, -1, -1):
            if not snaps[j]["ok"]:
                kept = set(alive.values())
                c["通った本の診断"] += len(said[j]["diags"])
                c["空振り"] += sum(l in kept for l, _ in said[j]["diags"])
            alive = {z: back[j][l] for z, l in alive.items() if l in back[j]}
    return c


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("compiler", type=pathlib.Path)
    a.add_argument("corpus", type=pathlib.Path)
    a.add_argument("--base", type=pathlib.Path)
    a.add_argument("--flag", action="append", default=[], help="候補に足す指定。例：--flag=--errors=all")
    a.add_argument("--only", default="", help="名前がこの文字で始まる本だけ")
    a.add_argument("--runs", action="store_true", help="1本ごとの数も出す")
    a = a.parse_args(argv)
    total, changed, shown = collections.Counter(), collections.Counter(), []
    for r in json.loads(a.corpus.read_text()):
        if not r["name"].startswith(a.only):
            continue
        said = [run(a.compiler.resolve(), s["src"], *a.flag) for s in r["snaps"]]
        c = study(r, said)
        for s, x in zip(r["snaps"], said):
            c["落ちた・時間切れ"] += x["bad"]
            if not s["ok"]:
                c["出た診断"] += len(x["diags"])
                c["出た文のバイト"] += x["bytes"]
                shown.append(len(x["diags"]))
            total["秒"] += x["seconds"]
            if a.base:
                b = run(a.base.resolve(), s["src"])
                changed["断る→通す" if x["ok"] and not b["ok"] else "通す→断る" if b["ok"] and not x["ok"] else "同じ"] += 1
                # 最初の診断は、まとめて返しても変わらないはず
                changed["最初の診断がちがう"] += not x["ok"] and not b["ok"] and x["diags"][:1] != b["diags"][:1]
        if a.runs:
            print(f"{r['name']:12}", {k: v for k, v in c.items() if v})
        total += c
    t = total
    print(f"断られた回（道具のせい {t['道具のせい']}回を除く）　{t['断られた']}")
    gone = t["今は断らない（丸ごと通る）"], t["今は断らない（その行だけ）"]
    if any(gone):
        print(f"今は断らないので外した回　{sum(gone)}（丸ごと通る {gone[0]}、その行だけ {gone[1]}）")
    print(f"後の診断　{t['後の診断']}　うち、元からの行 {t['元からの行']}、後から書いた行など {t['後の診断'] - t['元からの行']}")
    print(f"**前の回でもう知らせていた　{t['知らせた']}／{t['元からの行']}**（種類も同じ {t['種類も同じ']}。その行が出た最初の回で知らせた {t['行が出た最初の回で知らせた']}）")
    print(f"往復　{t['断られた']} → {t['往復']}（知らせた所を、全部1度で直した時の下限。元からの行を全部知らせられたら {t['往復の底']}）")
    print(f"空振り　{t['空振り']}／{t['通った本の診断']}（通って終わった本だけ）")
    print(f"1回に出た診断　合計 {t['出た診断']}、最多 {max(shown, default=0)}　文 {t['出た文のバイト']}バイト　時間 {t['秒']:.1f}秒　落ちた・時間切れ {t['落ちた・時間切れ']}")
    if a.base:
        print("受理と拒否：", dict(changed))
    return t, changed


if __name__ == "__main__":
    main()

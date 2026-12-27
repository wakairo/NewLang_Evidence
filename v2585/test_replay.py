"""replay.py を、作り物の記録と、偽のコンパイラで確かめる。本物のコンパイラも要求も使わない。外へは何も送らない"""
import json, pathlib, sys, tempfile
sys.dont_write_bytecode = True
import replay
ok = True
# 偽の規則：BAD の有る行は誤り。FAR は、まとめて出す版だけが出す空振り
FAKE = """#!/usr/bin/env python3
import sys
mode = %r
ls = open("port.nl").read().splitlines()
bad = [(i, "X-BAD") for i, l in enumerate(ls, 1) if "BAD" in l]
if mode == "one": bad = bad[:1]
if mode == "noisy" and bad: bad += [(i, "X-FAR") for i, l in enumerate(ls, 1) if "FAR" in l]
if mode == "loose": bad = []
if mode == "wider": bad = [b for b in bad if "BAD2" not in ls[b[0] - 1]]
for i, c in sorted(set(bad)): print(f"port.nl:{i}:1-{i}:2: error(precision)[{c}]: text")
sys.exit(3 if bad else 0)
"""


def say(good, text):
    global ok
    ok &= bool(good)
    print("よし" if good else "だめ", text)


def record(*srcs):
    out = []
    for s in srcs:
        bad = [i for i, l in enumerate(s.splitlines(), 1) if "BAD" in l]
        out.append({"src": s, "ok": not bad, "was": f"port.nl:{bad[0]}:1-{bad[0]}:2: error(precision)[X-BAD]: text" if bad else ""})
    return out


with tempfile.TemporaryDirectory() as x:
    x = pathlib.Path(x)
    # 1本目：3か所を1つずつ直す（途中で上に1行足すので、行の番号はずれる）。2本目：後から書いた行の誤り。3本目：道具のせいの回
    runs = [{"name": "one by one", "snaps": record("a\nBAD1\nFAR\nBAD2\nBAD3", "a\nnew\nok1\nFAR\nBAD2\nBAD3", "a\nnew\nok1\nFAR\nok2\nBAD3", "a\nnew\nok1\nFAR\nok2\nok3")},
            {"name": "new line", "snaps": record("a\nBAD1", "a\nok1\nBAD9")},
            {"name": "tool", "snaps": [{"src": "a", "ok": False, "was": "error(cli)[EXTERN-HEADER]: text"}] + record("BAD1")}]
    (x / "c.json").write_text(json.dumps(runs))
    got = {}
    for mode in ("one", "all", "noisy", "loose", "wider"):
        f = x / mode
        f.write_text(FAKE % mode); f.chmod(0o755)
        print("--", mode)
        got[mode] = replay.main([str(f), str(x / "c.json"), "--base", str(x / "one")])
    pick = lambda m, *k: tuple(got[m][0][q] for q in k)
    say(pick("one", "断られた", "後の診断", "元からの行", "知らせた", "往復", "往復の底", "空振り", "道具のせい") == (6, 3, 2, 0, 6, 4, 0, 1), "1つずつの版：前もっては知らせない")
    say(pick("all", "知らせた", "行が出た最初の回で知らせた", "往復", "空振り") == (2, 2, 4, 0), "まとめて出す版：行がずれても、元からの2つを最初の回で知らせる")
    say(pick("noisy", "知らせた", "空振り") == (2, 3), "空振りを混ぜた版：空振りを数える")
    say(got["all"][1]["同じ"] == 8 and not got["all"][1]["最初の診断がちがう"], "受理と拒否、最初の診断は変わらない")
    say(got["loose"][1]["断る→通す"] == 6, "誤りを通す版：受理が変わったと言う")
    say(pick("loose", "断られた", "今は断らない（丸ごと通る）") == (0, 6), "誤りを通す版：全部を、今は断らない回として外す")
    # BAD2 を断らなくなった版：1本目の2回目は、その行だけが外れ、残るBAD3は、前の回で知らせた物として数える
    say(pick("wider", "断られた", "今は断らない（その行だけ）", "今は断らない（丸ごと通る）", "元からの行", "知らせた") == (5, 1, 0, 1, 1), "言語が広がった版：断らなくなった行だけを分母から外す")
print("\n全部よし。" if ok else "\nだめな所があります。")
sys.exit(not ok)

#!/usr/bin/env python3
"""受け取った pilot-result.tar.gz を採点する。鍵は要らない。APIへは何も送らない。実行の一部ではない。

  python3 score.py pilot-result.tar.gz [--seed N ...]

各段階の終わりの版を、全部の例（初版85、変更後100）で動かす。種0は見える例と同じ値、ほかの種は値だけが違う。
点は、どの種でも通り、先に通るべき例も通った例の数。保証の採点は人が別にする（REPORT.md の表から始める）。"""
import argparse, collections, json, pathlib, shutil, sys, tarfile, tempfile, threading

sys.dont_write_bytecode = True
import oracle, run


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("result", type=pathlib.Path)
    a.add_argument("--seed", type=int, nargs="+", default=[0, 20270103])
    a = a.parse_args()
    box, rows = run.make_box(), []
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        with tarfile.open(a.result) as f:
            f.extractall(t, filter="data")
        root = t / "pilot-result"
        config = json.loads((root / "about.json").read_text())["config"]
        for arm in run.LANGUAGE:
            state = json.loads((root / arm / "state.json").read_text())
            for k, v in sorted(state["stages"].items()):
                h = v.get("files", {}).get(run.LANGUAGE[arm][1])
                if not h:
                    rows.append((arm, k, None, "候補なし"))
                    continue
                w = run.Author(arm, t / f"score-{k}", config, box, None, threading.Event())
                (w.d / "ref").mkdir()
                shutil.copy(root / arm / "files" / h, w.work / run.LANGUAGE[arm][1])
                good = None
                for seed in a.seed:
                    cases = oracle.suite(int(k), seed)
                    run.put(w.d / "ref/cases.json", json.dumps(cases))
                    code, text = w.run_box(["/opt/grade/grade.py", arm, f"/work/{run.LANGUAGE[arm][1]}", "/ref/cases.json", "/log/score.json"], 900)
                    r = json.loads((w.tools / "score.json").read_text())
                    now = {x for x, y in r["cases"].items() if y["normal"] is None}
                    good = now if good is None else good & now
                    clean = len(r["passed"]) if r["built"] else 0
                full = set()
                for c in cases:  # 先に通るべき例が落ちていれば、数えない
                    if c["id"] in good and set(c["needs"]) <= full:
                        full.add(c["id"])
                group = collections.Counter(x[0] for x in full)
                total = collections.Counter(c["id"][0] for c in cases)
                rows.append((arm, k, full, "組み立てられない" if not r["built"] else " ".join(f"F{g} {group[g]}/{n}" for g, n in sorted(total.items())) + f"　検査つき {clean}/{len(cases)}"))
    print("| 言語 | 段階 | 点 | 内わけ |\n| --- | --- | ---: | --- |")
    for arm, k, full, text in rows:
        print(f"| {arm} | {k} | {len(full or ())}/{85 if k == '1' else 100} | {text} |")


main()

"""(ロ) Cの関数の本体を変えた時に、人が読み直す約束を、13関数のそれぞれで数える。
使い方: python3 body.py table.h load.h mbs.h   （統合した版が作ったヘッダ。一覧はここから読む）"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "promises"))
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    from table import D, E, cell
near, far = {}, {}   # 入口 -> ポインタを受け取る関数、値だけの関数
for h in sys.argv[1:]:
    for l in open(h):
        if m := re.match(r"/\* ([a-z_0-9]+)$", l): e = m[1]
        if m := re.match(r" \*   can call (.*)$", l): near[e] = m[1].split(", ")
        if m := re.match(r" \*   can call, with values only, (.*)$", l): far[e] = m[1].split(", ")
calls = {e: n for _, e, n, _, _ in E}; assert set(near) == set(calls)
print("関数\t受け取る物\tその関数の約束\t入口の約束（今の一覧）\t入口の約束（分ける前の一覧）\t初めの条件\t改めた条件")
ok = [0, 0, 0]
for t, f, k, a in D:
    own = sum(cell(p, k, a) in ("文書", "本体") for p in range(1, 7))
    now = sum(n for e, n in calls.items() if f in near[e]); old = now + sum(n for e, n in calls.items() if f in far.get(e, ()))
    first, new = now == 0, now == 0 or "w" in a
    ok[0] += old == 0; ok[1] += first; ok[2] += new
    print(t, f, "", "write" if "w" in a else "read" if "r" in a else "値だけ", own, now, old, "満たす" if first else "満たさない", "満たす" if new else "満たさない", sep="\t")
print(f"13のうち満たす数: 初めの条件 分ける前 {ok[0]}、今 {ok[1]}。改めた条件 {ok[2]}")

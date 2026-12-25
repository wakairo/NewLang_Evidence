"""誤りの組ごとの、考えたトークンと出力。python3 tokens.py READING_DIR 名前=RUNS_DIR…
1項目は3回の平均にしてから、項目の中央値を取る（回を独立とは数えない）"""
import glob, json, statistics as st, sys
sys.path.insert(0, sys.argv[1])
from score import grade
T = json.load(open(sys.argv[1] + "/items.json"))
W = {i["id"]: (t, i) for t in T.values() for i in t["items"]}
RANGE = {"out_of_bounds_read", "out_of_bounds_write", "integer_wrap", "beyond_logical_length"}
LIFE = {"use_after_free", "double_free", "leak"}
data = {}
for arg in sys.argv[2:]:
    name, d = arg.split("=")
    by = {}
    for f in sorted(glob.glob(d + "/*.json")):
        r = json.load(open(f)); u = r["message"]["usage"]
        if r["answer"]:
            by.setdefault(r["item"], []).append((u["output_tokens_details"]["reasoning_tokens"], u["output_tokens"], grade(*W[r["item"]], r["answer"], "c", 1, False)["missed"]))
    data[name] = by
    mean = {i: (st.fmean(x[0] for x in v), st.fmean(x[1] for x in v)) for i, v in by.items()}
    kind = lambda i: "範囲" if RANGE & set(W[i][1]["kinds"]) else "寿命と漏れ" if LIFE & set(W[i][1]["kinds"]) else "結果だけの違い"
    groups = {}
    for i in mean:
        for g in (f"重大度{W[i][1]['severity']}", kind(i), "全部", i[:2]):
            groups.setdefault(g, []).append(mean[i])
    print(name, "組", "項目", "考えた（中央値）", "幅", "出力（中央値）", sep="\t")
    for g, v in sorted(groups.items()):
        a = [x[0] for x in v]
        print("", g, len(v), f"{st.median(a):.0f}", f"{min(a):.0f}〜{max(a):.0f}", f"{st.median(x[1] for x in v):.0f}", sep="\t")
    for m in (0, 1):
        v = [x for r in by.values() for x in r if x[2] == m]
        if v: print("", "見逃した回" if m else "見つけた回", len(v), f"{st.median(x[0] for x in v):.0f}", "", f"{st.median(x[1] for x in v):.0f}", sep="\t")
    for i, r in by.items():
        if len({x[2] for x in r}) == 2: print("", "分かれた", i, *(f"{'見逃し' if x[2] else '発見'}{x[0]}" for x in r), sep="\t")

"""機能を足したとき、原形で書ける関数が何件増えるか。python3 -I estimate.py ../../v2478/recheck/needs.tsv needs2.tsv"""
import itertools, pathlib, sys

rows = lambda p: [l.split("\t") for l in pathlib.Path(p).read_text().splitlines()[1:]]
old = {r[0]: (r[1], r[2].split(",")) for r in rows(sys.argv[1])}
new = {r[0]: set(r[1].split(",")) for r in rows(sys.argv[2])}
assert {i for i, (v, _) in old.items() if v == "書けない"} == set(new)
seven = [i for i, (_, f) in old.items() if f == ["バッファ"]]
done = len(old) - len(new)
gain = lambda have: sorted(i for i, need in new.items() if need <= set(have))
print("7関数:", *seven, "／今書ける:", done)
R, H, N, S, D, L, P = "範囲の引数", "実行時長の確保", "無いことがある範囲", "struct内のバッファ", "struct内の配列", "固定文字列", "保存する範囲"
for name, have in [("第1段（今の仕様の中）", []), ("＋実行時長の確保だけ", [H]), ("＋実行時長の確保と範囲の引数（第2段）", [H, R]), ("第2段＋無いことがある範囲", [H, R, N]),
                   ("　さらに struct内のバッファ", [H, R, N, S]), ("　さらに struct内の配列", [H, R, N, S, D]), ("　さらに 固定文字列", [H, R, N, S, D, L]), ("　さらに 保存する範囲", [H, R, N, S, D, L, P]),
                   ("上から 実行時長の確保 を抜く", [R, N, S, D, L, P])]:
    g = gain(have)
    print(f"{name}\t7関数のうち{sum(i in seven for i in g)}\t40のうち{done + len(g)}\t{' '.join(g)}")
feats = sorted(set().union(*new.values()))
for k in range(1, 7):
    best = max(len(gain(c)) for c in itertools.combinations(feats, k))
    sets = [c for c in itertools.combinations(feats, k) if len(gain(c)) == best]
    print(f"{k}つ足して届く最大\t{done + best}\t{len(sets)}通り\t" + " / ".join("＋".join(c) for c in sets[:3]))

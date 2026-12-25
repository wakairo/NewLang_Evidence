"""needs.tsv から表を作る。python3 -I table.py > table.txt"""
import itertools, pathlib
from collections import Counter
rows = [l.split("\t") for l in (pathlib.Path(__file__).resolve().parent / "needs.tsv").read_text().splitlines()[1:]]
assert len(rows) == 24 and sum(r[2] == "メモリ" for r in rows) == 8
need = {r[0]: frozenset(r[3].split(",")) for r in rows}
mem = {r[0] for r in rows if r[2] == "メモリ"}
feats = sorted(set().union(*need.values()), key=lambda f: -sum(f in n for n in need.values()))
def ok(have): return [k for k, n in need.items() if n <= have]
def show(ks): return f"{len(ks)}（メモリ{len(set(ks) & mem)}）"
print("今、書ける数:", show(ok(frozenset())))
print("\n機能 | 関わる題材 | うちメモリ | それだけ足すと書ける")
for f in feats:
    print(f"{f} | {sum(f in n for n in need.values())} | {sum(f in need[k] for k in mem)} | {len(ok({f}))} {' '.join(ok({f}))}")
print("\n機能の数 | 一番多く書ける組 | 書ける題材")
for n in range(1, len(feats) + 1):
    best = max(map(frozenset, itertools.combinations(feats, n)), key=lambda c: (len(ok(c)), len(set(ok(c)) & mem)))
    print(n, "|", "、".join(f for f in feats if f in best), "|", show(ok(best)))
goal = lambda c: len(ok(c)) >= 12 and len(set(ok(c)) & mem) >= 5
for n in range(1, len(feats) + 1):
    hit = [c for c in map(frozenset, itertools.combinations(feats, n)) if goal(c)]
    if hit:
        print(f"\n線（12件以上、メモリ5件以上）に届く最小の数: {n}（{len(hit)}通り）")
        for c in hit[:6]: print("  欠けてよいもの:", "、".join(f for f in feats if f not in c), "->", show(ok(c)))
        break
bufs = frozenset(["バッファ"])
steps = [("バッファ", bufs), ("＋文字列、固定文字列", {"文字列", "固定文字列"}), ("＋static", {"static"}), ("＋外の関数、可変長引数、errno", {"外の関数", "可変長引数", "errno"}),
         ("＋返す・しまう範囲", {"返す・しまう範囲"}), ("＋フィールドを貸す", {"フィールドを貸す"}), ("＋リスト", {"リスト"}), ("＋持ち主を置くフィールド、失敗しうる確保を返す", {"持ち主を置くフィールド", "失敗しうる確保を返す"}),
         ("＋void*、関数ポインタ", {"void*", "関数ポインタ"}), ("＋浮動小数点、定数の表", {"浮動小数点", "定数の表"})]
have = frozenset(); print("\n順に足す")
for name, s in steps:
    have |= s; print(name, "|", show(ok(have)), "|", " ".join(ok(have)))
print("\n止まるか")
for g in ("メモリ", "結果"): print(g, dict(Counter(r[4] for r in rows if r[2] == g)))

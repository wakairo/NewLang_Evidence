"""40関数の表と、機能を足した時の数え直し。python3 -I table.py > TABLE.md（このフォルダで実行）"""
import itertools, pathlib

rows = lambda p: [l.split("\t") for l in pathlib.Path(p).read_text().splitlines()]
old = {r[0]: r for r in rows("../../../v2478/recheck/needs.tsv")[1:]}
need = {r[0]: r[1].split(",") for r in rows("../../estimate/needs2.tsv")[1:]}
why = {r[0]: r[2] for r in rows("../../estimate/needs2.tsv")[1:] if len(r) > 2 and r[2]}
base = {k: set(v) for k, v in need.items()}
for i, extra, note in rows("needs3.tsv")[1:]:
    need[i] = need[i] + [extra]
    why[i] = note
names = {r[0]: (r[3], r[2]) for r in rows("../../../v2478/weights/functions.tsv") if len(r) > 3}
caps = {r[0]: r[1] for r in rows("caps.txt")}
fns = {r[0]: r[1] for r in rows("fns.txt")}
probe = {  # 不足 → その不足だけを見る最小の例（v2478/recheck/caps）
    "外": "extern_call", "void*": "type_erase", "範囲の引数": "span_param", "文字列": "string_literal", "固定文字列": "string_literal", "関数ポインタ": "fn_pointer",
    "定数の表": "table_struct_const", "浮動小数点": "float", "書き換わるstatic": "global_mut", "struct内の配列": "array_field", "struct内のバッファ": "mutable_owner_field",
    "持ち主を置き換えるフィールド": "mutable_owner_field", "失敗しうる確保を返す": "alloc_struct_owner", "実行時長の確保": "raw_runtime_alloc"}
stop = lambda f: caps[probe[f]].split("[")[1].split("]")[0] if f in probe else "（例は無い）"


def count(have, table):
    return sorted(i for i, n in table.items() if set(n) <= set(have))


R, N, H, S = "範囲の引数", "無いことがある範囲", "実行時長の確保", "struct内のバッファ"
plan = [R, N, H, S]
print("# 40関数の表（第10回、測る前。コンパイラ main `5c5ecc33`）\n")
print("「最初の停止」は、並べた不足の1つ目だけを含む最小の例（`v2478/recheck/caps`）を今のmainへ通した時の診断。**関数の全体を書いて止まった所ではない。** 書ける7つは全体を通した。\n")
print("| 関数 | 最初の停止 | ほかに要るもの | 今回（範囲の引数）だけで届くか | 実測 |\n| --- | --- | --- | --- | --- |")
for i in sorted(old):
    name = f"{i} `{names[i][0]}`"
    if i not in need:
        ok = next(k for k in fns if k.split(".")[0] == i and fns[k] == "native")
        print(f"| {name} | — | — | すでに書ける | native（`fns/{ok}.nl`） |")
        continue
    n = need[i]
    note = f"。{why[i]}" if i in why else ""
    if i == "z01":
        reach = "**届く見込み。** `adler32_z` も含めて、試作で定義が通った。短い範囲での呼出しと `None` が残る（`../adler32/CONTRACT.md`）"
    else:
        rest = [f for f in n if f not in (R, N)]
        reach = f"届かない。{'、'.join(rest)}が残る" if R in n else "関係しない"
    print(f"| {name} | {n[0]}：`{stop(n[0])}` | {'、'.join(n[1:]) or 'なし'}{note} | {reach} | まだ書けない |")
done = len(old) - len(need)
print("\n## 数え直し\n\n| 足すもの | 提言の再集計 | 照合後 | 増える関数 |\n| --- | --- | --- | --- |")
E_, L, V, G = "外", "固定文字列", "可変長引数", "errno"
for label, have in [
    ("今回：範囲の引数（`Option` つき）", [R, N]), ("＋実行時長の確保と、`struct` 内のバッファ（第11回の案）", [R, N, H, S]),
    ("　＋伸び縮みするリスト（採用決定、未実装）", plan + ["リスト"]), ("　＋外部関数の呼出し", plan + [E_]), ("　　＋可変長引数と `errno`（短いCの包みで代用できる）", plan + [E_, V, G]),
    ("　＋外部関数＋固定文字列", plan + [E_, L]), ("　　＋可変長引数と `errno`", plan + [E_, L, V, G]), ("　（外部関数なしで）＋固定文字列", plan + [L]),
    ("　（外部関数なしで）＋`struct` 内の配列", plan + ["struct内の配列"])]:
    before, after = count(have, base), count(have, need)
    print(f"| {label} | {done + len(before)} | **{done + len(after)}** | {' '.join(after) or '—'} |")
print("\n「提言の再集計」は `../../estimate/needs2.tsv` のまま数えた値で、提言の10、12、15と一致する。「照合後」は `needs3.tsv` の5件を足した値。関数の分類は1人の読み。")
print("\n## 不足ごとの数\n\n| 不足 | 関わる関数 | それだけで止まる関数 |\n| --- | --- | --- |")
allf = sorted(set(itertools.chain(*need.values())), key=lambda f: -sum(f in n for n in need.values()))
for f in allf:
    print(f"| {f} | {sum(f in n for n in need.values())} | {' '.join(i for i, n in need.items() if n == [f]) or '—'} |")
feats = [f for f in allf if f not in plan]
print("\n## 第11回の案の後に、何を足すと一番増えるか\n")
for k in (1, 2, 3):
    best = max(len(count(plan + list(c), need)) for c in itertools.combinations(feats, k))
    sets = [c for c in itertools.combinations(feats, k) if len(count(plan + list(c), need)) == best]
    print(f"- {k}つ：{done + best}/40。{len(sets)}通り：" + " ／ ".join("＋".join(c) for c in sets[:4]))

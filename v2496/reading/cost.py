"""費用の見積もり。python3 -I cost.py  単価は Claude Opus 5.6（入力4ドル、出力20ドル／100万トークン、2026-12-10時点の一覧）。
トークン数は仮定。実行の前に count_tokens で数え直す。キャッシュと一括処理の割引は入れない（多めに出る）。"""
IN, OUT, ITEMS = 4 / 1e6, 20 / 1e6, 30
RUN = {  # (入力, 出力)。段階2は、道具を約6回使い、そのたびに前の分を読み直す合計
    ("段階1", "c"): (3_500, 4_000), ("段階1", "pank"): (7_000, 4_000), ("段階2", "c"): (40_000, 6_000), ("段階2", "pank"): (60_000, 6_000)}
one = {k: i * IN + o * OUT for k, (i, o) in RUN.items()}
print("1回：", {"".join(k): f"${v:.3f}" for k, v in one.items()})
print(f"予備（C、段階1、18項目×3回＝54回）：${54 * one['段階1', 'c']:.0f}")
for n in (1, 3, 5):
    print(f"本番 {n}回ずつ＝{ITEMS * 4 * n}回：${ITEMS * n * sum(one.values()):.0f}（仮定が2倍外れると ${2 * ITEMS * n * sum(one.values()):.0f}）")

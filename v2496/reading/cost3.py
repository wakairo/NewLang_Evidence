"""費用の見積もり直し（2026-12-25）。python3 -I cost3.py
単価は Claude Opus 5.6：入力4ドル、出力20ドル、キャッシュ書込み5ドル、読出し0.2ドル（100万トークン）。Batches は半額。
入力は、予備で実際に送る文（1回の平均5,379文字＋共通の指示）を、1文字1トークンとみなす。出力4,000は仮定。上限16,000は固定。"""
IN, OUT, WRITE, READ = 4e-6, 20e-6, 5e-6, 0.2e-6
C, P, O1, O2, CAP = 5_500, 11_000, 4_000, 6_000, 16_000  # Pankは説明文の分、2倍と仮定。段階2は道具を約6回
s2 = {"c": (62_000, 14_000), "pank": (92_000, 21_000)}   # (読み直しも含む入力の合計, そのうち新しい分)
pilot = lambda o: 54 * (C * IN + o * OUT) / 2
print(f"予備 1回分（54回、Batches）：${pilot(O1):.1f}。全部が出力の上限まで行っても ${pilot(CAP):.1f}")
print(f"予備を最大の3回分：${3 * pilot(O1):.1f}（上限 ${3 * pilot(CAP):.0f}。周りのコードを増やす分は入れていない）")
one1 = sum(i * IN + O1 * OUT for i in (C, P)) / 2
batch2 = sum(i * IN + O2 * OUT for i, _ in s2.values()) / 2
cache2 = sum(n * WRITE + (i - n) * READ + O2 * OUT for i, n in s2.values())
plain = one1 * 2 + batch2 * 2
for themes in (6, 12):
    n = themes * 5 * 3
    print(f"本番 {themes}題材（{n * 4}回）：割引なし ${n * plain:.0f}、段階2もBatches ${n * (one1 + batch2):.0f}、段階2は普通のAPIとキャッシュ ${n * (one1 + cache2):.0f}（仮定が2倍外れると ${2 * n * (one1 + cache2):.0f}）")

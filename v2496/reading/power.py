"""検出力の目安。python3 -I power.py  項目ごとの見逃し率は平均のまわりに散らばる（ベータ分布、k=2）と仮定。
「差が20ポイント以上で、項目を単位にした95%の幅が0を超える」が成り立つ割合（各400回）。"""
import random, statistics as st

random.seed(2496)
rate = lambda m: random.betavariate(m * 2, (1 - m) * 2)


def won(items, repeats, c, pank):
    d = []
    for _ in range(items):
        a, b = rate(c), rate(pank)
        d.append((sum(random.random() < a for _ in range(repeats)) - sum(random.random() < b for _ in range(repeats))) / repeats)
    draws = sorted(st.fmean(random.choices(d, k=items)) for _ in range(400))
    return st.fmean(d) >= .2 and draws[10] > 0


print("重大度1の項目\t回数\tC50%→Pank5%\t40%→5%\t30%→5%\t差なし(30%)")
for n, r in ((10, 1), (10, 3), (10, 5)):
    print(n, r, *(f"{sum(won(n, r, c, p) for _ in range(400)) / 400:.2f}" for c, p in ((.5, .05), (.4, .05), (.3, .05), (.3, .3))), sep="\t")

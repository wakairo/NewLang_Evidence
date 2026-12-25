"""検出力の目安（題材を単位にした場合）。python3 -I power_theme.py > power_theme.txt
重大度1の10項目は、6題材に 1,2,2,2,1,2 と分かれる。同じ題材の項目は似るので、題材ごとの見逃し率をばらつかせ、項目のばらつきを足す。各3回。
「差が20ポイント以上」に加えて、(a) 題材を引き直した95%の幅が0を超える、(b) 題材ごとの差の符号を入れ替える検定（64通り全部）の両側pが0.05以下、が成り立つ割合（各400回、12題材は100回）。"""
import itertools, random, statistics as st

random.seed(2510)
SIX = (1, 2, 2, 2, 1, 2)
beta = lambda m, k: random.betavariate(max(m, .01) * k, max(1 - m, .01) * k)


def won(c, pank, sizes=SIX, repeats=3):
    themes = []
    for n in sizes:
        tc, tp = beta(c, 4), beta(pank, 4)
        themes.append([(sum(random.random() < a for _ in range(repeats)) - sum(random.random() < b for _ in range(repeats))) / repeats
                       for a, b in ((beta(tc, 4), beta(tp, 4)) for _ in range(n))])
    mean = lambda ts: st.fmean(x for t in ts for x in t)
    draws = sorted(mean(random.choices(themes, k=len(sizes))) for _ in range(400))
    d = [sum(t) for t in themes]
    p = sum(abs(sum(s * x for s, x in zip(signs, d))) >= abs(sum(d)) - 1e-9 for signs in itertools.product((1, -1), repeat=len(sizes))) / 2 ** len(sizes)
    big = mean(themes) >= .2
    return big and draws[10] > 0, big and p <= .05


print("C→Pankの見逃し\t(a) 幅\t(b) 検定\t12題材にした場合の (b)")
for c, p in ((.6, .05), (.5, .05), (.4, .05), (.3, .05), (.3, .3)):
    got, twice = [won(c, p) for _ in range(400)], [won(c, p, SIX * 2) for _ in range(100)]
    print(f"{c:.0%}→{p:.0%}\t{sum(a for a, _ in got) / 400:.2f}\t{sum(b for _, b in got) / 400:.2f}\t{sum(b for _, b in twice) / 100:.2f}")

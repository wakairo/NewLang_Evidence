"""実例をもとにした本番の、検出力の目安。python3 -I power_real.py > power_real.txt
1題材に実際の誤りは1つ。題材ごとの見逃し率を大きくばらつかせ（ベータ分布、強さ1.5）、Pankでも止まらない題材を混ぜる（止まらない題材では、見逃し率はCと同じ）。
「差が20ポイント以上」かつ「符号を入れ替える検定（2,000回の無作為）の両側pが0.05以下」の割合。各400回。"""
import random, statistics as st

random.seed(2511)


def won(n, c, stop, repeats):
    d = []
    for _ in range(n):
        a = random.betavariate(c * 1.5, (1 - c) * 1.5)
        b = .05 if random.random() < stop else a
        d.append((sum(random.random() < a for _ in range(repeats)) - sum(random.random() < b for _ in range(repeats))) / repeats)
    s = abs(sum(d))
    if st.fmean(d) < .2:
        return False
    return sum(abs(sum(random.choice((1, -1)) * x for x in d)) >= s - 1e-9 for _ in range(2000)) / 2000 <= .05


print("Cの見逃し\tPankが止める割合\t題材\t3回\t10回")
for c, stop in ((.5, .8), (.4, .8), (.3, .8), (.4, .5)):
    for n in (8, 12, 16, 24):
        print(f"{c:.0%}\t{stop:.0%}\t{n}", *(f"{sum(won(n, c, stop, r) for _ in range(400)) / 400:.2f}" for r in (3, 10)), sep="\t", flush=True)

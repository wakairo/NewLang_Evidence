# 規模の測定器（#2494、Track T、2026-12-24）

基点 main `32df9c81b323d0d2a0f8bf5494e5387496ebe9df`、規範 Pank Minus 0.7。

```
python3 scale.py NEWLANGC OUT.tsv --native gcc-14      # 全部。4コアの作業環境で約1分
python3 scale.py NEWLANGC OUT.tsv --only call          # 呼出しの軸だけ
python3 scale.py NEWLANGC OUT.tsv --only call/closed --cap 64 --slow 10000
python3 scale.py --write DIR 1,2,4,8                   # 入力だけを書き出す
```

- 軸は1つずつ振る。`if`（1関数内の数）、`call`（1関数内の数）、`element`（配列の要素数）、`held`（同時に残る選択の数）。
- 規模は 1、2、4… と倍にし、拒否されたら、最後に受理した所から1つずつ増やす。倍にした間の規模で一度拒否されて戻る場合は見つけられない。
- CHECKの時間は3回の最小（1秒を超えるものは1回）。機械で変わるので、同じ機械の2つの版を比べる。`--slow`（既定3秒）を超えたら、そこで止める。
- `twin`：1か所だけ誤らせた入力。試した規模の全部で拒否されるかを見る。`ACCEPTED` は誤受理。
- 保持した経路の数は、コンパイラの外から見えないので `unknown`。
- **組で読むもの：** `call/closed`（作った物を全部片付けて戻る）と `call/left`（リンクが呼出しの外に残り、呼び出した側が無条件に外す。枝の違いを覚える必要がある）。前者だけが伸び、後者の `twin` が拒否のままなら、よい直し方。

入力は、小さい規模（1〜3）で、#2481 の判定器（`../cycle8-next-set/judge.py`）でも確かめた。正しい入力は全部安全、`bad` は全部危険。配列の軸は判定器が扱えないので、nativeの値だけで確かめた。

`baseline-32df9c81.*` はmainの結果。`worlds-1024.tsv` は、経路の上限を16から1,024に変えた、使い捨ての版の結果。

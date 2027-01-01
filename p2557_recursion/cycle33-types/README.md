# 型と診断（#2663、#2662、第33回、P）

直したPRは 2667（#2663）と 2671（#2662）。試験はコンパイラの `tests/p2663/` と `tests/p2662/` にある。ここは、その外の乱数だけ。gcc-14 をPATHに置く。どちらも `/tmp/sp` に作り、問題の出たプログラムだけを残す。

| ファイル | 中身 |
| --- | --- |
| `sumptr.py NEWLANGC SEED N [JOBS]` | `ptr` を直和、`Option`、`Result` で運ぶ。正解は中の解釈器が計算する。根が終わった後、別のDomainで読む物も出る |
| `sumown.py NEWLANGC SEED N [JOBS] [KINDS]` | 持ち主を直和で運ぶ。一部に、漏れ、二重の使用、取り違え、早いDomainの終わりを1つ入れる |


`chain62.py NEWLANGC` は、くり返しを1〜8周した後に初めて届く誤った `ptr` （#2670 の形）。3秒。 `check-passes-c-stops.nl` は下の種 5001080。

- 最後の行の `problems` が空か0なら、誤受理、組めないC、動かした時の誤りは無い。正しいのに断った物は、番号ごとに種を3つ出す。
- 型の表との比べは Track M の `cycle33_m/types.py`。`types.py` の名前のまま実行する場所に置くと、Pythonの標準の部品を隠して動かない。別の名前で写す。
- 残る断り：片方の道だけが持ち主を残す合流（#2657）、`match` の腕での詰め直し、`OneBacking` をそのまま入れる形。
- `sumptr.py` の種 5001080：`--check` は通り、Cの生成は `V1-BACKEND-UNSUPPORTED`。前からある。来ない腕で、行き先が2つある `ptr` を読む時だけ。

`nested-match.patch` は PR 2671（ `e78c14cb` ）の上に当てる次の直し（確保の腕の中の `match` ）。PRになったら消す。

# f2508：第11回の審査（Track F）

- `heap.py`：HeapArray の文案（`replace` を除く）への反例24組（`ok`／`bad`）。実装を見る前に固定した。`python3 heap.py newlangc` で判定、引数なしで全文を表示。
- `temps.py`：評価の途中の持ち主と、合流する腕の持ち主。`!!!` が誤受理。PR 2511 の `65ac4ce0` は、後ろの引数や初期化子で `return`・`break` する形で漏れを受理する（8件）。
- `heaprand.py`：HeapArray の乱数。答えはPythonで全入力・全部の確保失敗の位置を実行して決める。`leak-mid` は、式の途中で抜けて評価済みの持ち主が漏れる形（#2508 issuecomment-8060229563）。使った種 0〜約1364、10000〜約12104、20000〜約20685。

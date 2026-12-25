# f2508：第11回の審査（Track F）

- `heap.py`：HeapArray の文案（`replace` を除く）への反例24組（`ok`／`bad`）。実装を見る前に固定した。`python3 heap.py newlangc` で判定、引数なしで全文を表示。
- `temps.py`：評価の途中の持ち主と、合流する腕の持ち主。`!!!` が誤受理。PR 2511 の `65ac4ce0` は、後ろの引数や初期化子で `return`・`break` する形で漏れを受理する（9件）。

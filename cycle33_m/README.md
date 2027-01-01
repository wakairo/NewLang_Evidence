# 第33回、Track M

- `combos.py NEWLANGC [出力先]`: 型の組合せ（中身の型 × 包み方 × 運び方、190組）。表は仕様から先に決め、プログラムを作って `--check` とCの生成に通す。数秒。答えの値は動かして見ていない。裁定の文は #2662。
- `types-a674fc06.md`: main `a674fc06` の答え。

## 要約で済むかの三分類（#2596）

- `why.patch`：main `a674fc06` の `--trace-definition-proofs` に、断った理由の列を足す。測るためだけの物で、mainには入れない。
- `why.py NEWLANGC 木の根 一覧`：定義ごとに、要約で決まったか、本体を開いたか、その理由（`why.patch` が要る）。一覧は `git ls-files 'tests/*.nl' 'examples/*.nl' 'benchmarks/*.nl'`（3,037本）。
- `audit_kinds.py`：`--audit-summaries` の呼出しを、理由の種類で数える。
- `facts.py`、`choose_heap.py`：要約に無い事実ごとの最小の例。`nested.py`：errata E9 の例（普通の版でよい）。
- 結果は全部 `summary-kinds-a674fc06.txt`。

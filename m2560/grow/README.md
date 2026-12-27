# 伸びる配列を書けるようにする2案（#2560、未採用）

- `a_loop.patch`：(ア) くり返しの変数で `HeapArray` と、それを持つ積を回す。
- `b_replace.patch`：(イ) `HeapArray` の置き場所を `ref` 越しの `replace` で入れ替える。

どちらも main `56c8f060` に単独で当たる。両方を採る時は、§3.2c の同じ節に触るので、合わせ直す。

`probes/`：`ka_*` は (ア)、`ki_*` は (イ) の実用例。`B_*` と `a_loopok` は、(イ) の検査に当たる物を、今ある直和の payload と親で試した代わりの例。`results.tsv` は main の `newlangc --check` の終了コードと診断の1行目。

## 第17回

オーナーが (イ) を採用した（#2136 issuecomment-8110029281）。`b_replace.patch` は古く、今の文は Compiler の branch `claude/project-thread-az55og` の PR が正本。将来の伸長の仮の文は `RESIZE_DRAFT.md`、確かめは `resize_try.c` と `../../m2491_heap_array_model.py --resize`。
`probes/spec_real.nl` は §3.2c の例そのもの（main a5341244 では `replace` の行が `HEAP-ARRAY-EXCHANGE`）、`spec_rest.nl` は `replace(…)` を `big` に替えた物（CHECKとGCC 14の実行が通る）。

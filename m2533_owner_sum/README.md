# 失敗した後の持ち主を直和で運ぶ文（Compiler #2533、第14回）

- `spec.patch`：main `926f45df` に当てる仕様書と台帳（DI-058）。`with_31_2.patch` は、§31.2 の確定文（`../m2531_final/spec.patch`）も入れた版で、これも main に当たる。
- `probes/`：main `926f45df` の `newlangc --check` の今の判定（`result.txt`）。`Option<HeapArray<u8>>` で書ける形はもう通り、`HeapArray` を持つ積の `Option` と、利用者の直和は断られる。

# #2491 第11回：最小の `HeapArray`（`replace` なし）

- `spec.patch`：main `077e340f36412663fc3f73638d0a68ff152636be` に当たる仕様と台帳（DI-050）のpatch。
- `standin/`：`HeapArray` の代わりに `LifetimeDomain` を持つ積で、今のコンパイラを `--check` した入力（frontendだけのbuild、gcc-14）。`cp_` は中身を `u8` に替えた対照。
  - 受理：ok、rename、`cp_` の4つ
  - 正しい理由で拒否：leak、forget（P5-SCOPE-OBLIGATION）、twice（P3-USE-AFTER-CONSUME）
  - 未対応で拒否：reffn、reffn_w（P8-SIGNATURE-PRECISION）、lent（LOCAL-LOAN-PROFILE。直っても正しい理由で拒否されるべき例）、local_read（FIELD-PROFILE）
- `HeapArray` 自体は未実装なので、`spec.patch` の中の例は動かしていない。

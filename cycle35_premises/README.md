# 関数の前提の記録（#2596、第35回）

- `readonly-owner.patch`: main `f0115b33` にそのまま当たる。くり返しが持ち主を入れ替える時、`ptr` の「読むだけ」の権利を忘れて書けるようになる誤受理（#2657 の `f31cdd06` から）の直しと試験 `tests/p2657/rights.py`。
- `stage0.mbox`: 段0のPRに入れる2つのcommit（上の直し、番号と長さと `byte`）。main `f0115b33` に `git am` で当たる。

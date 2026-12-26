# 知られた20件の数え直し（#2526 の3）

コンパイラは main `fb4fdf46` の木。元の判定は `core-swap/RESULTS.md`（NewLang_Evidence、branch `claude/project-thread-oti3a0`）。

- `n35.nl` `n69.nl` `n195.nl` `n245.nl`：NULLの4件を、`nonnull` の入口で受ける形。
- `run.sh <newlangc>`：4件を、正しい引数とNULLで呼ぶ。出力は `run.txt`。
- 静的に断られる方（`Option` で受ける形と、163、307、75、87、139、55、269）は、`core-swap/cases/*/<番号>.bad.nl` を `--check` した。

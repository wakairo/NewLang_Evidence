# 第22回、Luna／Terraの比較前の診断対照

実 main `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` を使った C の小さい対照。`newlangc --check`。

- 固定 Array と実フィールド `len` を持つ struct は、`x.len` に対し同一の `SOURCE-DOT-RESERVED` と `local@field` の案内を出す。Array では `loan_read` で借りた `array_span` の `len` を呼ぶ対照が合法。struct の実フィールドなら `x@len` が合法。文脈が無い `x.len` の自動置換には、一意な修正文がない。
- `x = ...` は `==` を期待する診断、`&x` は式を期待する診断、`const` はセミコロンを期待する診断。いずれもその例の意図を保つ修正文を出していない。
- 合法な2対照を CHECK で確認。言い換えの候補の採否と auto fix の導入は、候補の再検査と診断・編集意図の照合後に裁定する。

[第22回 RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171065580)

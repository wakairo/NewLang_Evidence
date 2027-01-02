## ⚠️ 安全に関わる既知の不具合（2027-01-03 追記）

**この版のコンパイラは、メモリの範囲外を読む誤ったプログラムを、正しいとして受理することがあります。** 仕様の変更ではなく、コンパイラの実装の不具合です。直した版は準備中です。 [#2713](https://github.com/wakairo/NewLang_Compiler/issues/2713)

- **起きること**：`bool` の値で分かれた中（`if (b) { loop … }` など）で数えるくり返しを使う関数について、その関数が返す値や書く値の一部を、呼ぶ側が「起きない」と見落とすことがあります。関数の結果、structの欄、`Option` の中身、`ref<write>` の先に書いた数のどれでも起きます。見落とした値を配列の番号などに使うと、範囲外を読むプログラムが通ります（AddressSanitizerで確認）。
- **影響する版**：公開した版では `compiler-minus-0.7` と `compiler-minus-0.7.1` です。原因は、くり返しの証明が `bool` の引数をいつも0と読む誤りで、コミット `fa342706`（2026年12月28日）で入りました。
- **今できること**：`bool` とくり返しを使う関数から受け取った数は、番号や長さに使う前に、呼ぶ側の `if` で範囲を確かめてください。直した版が出たら、全部のソースを検査し直してください。

## Pank Minus 0.7.1（修正版）

`compiler-minus-0.7` が、メモリの範囲外を読むプログラムを受理することがある不具合を直した版です。**0.7 を使っている方は更新し、受理した結果を検査し直してください。** 言語の版は Minus 0.7 のままです。

- コミット：`5b1a13b0d576dbe0fb5e7d7ac7816371c889e1e4`。[仕様](https://github.com/wakairo/NewLang_Compiler/blob/5b1a13b0d576dbe0fb5e7d7ac7816371c889e1e4/docs/reference/NewLang_v0_spec.md) · [errata](https://github.com/wakairo/NewLang_Compiler/blob/5b1a13b0d576dbe0fb5e7d7ac7816371c889e1e4/docs/reference/NewLang_Minus_0_7_Errata.md)

## 安全の修正

くり返しと合流の後に、もう成り立たない事実（`HeapArray` の長さ、変数どうしの大小）を残していた2種類の誤受理を直しました。 [#2670](https://github.com/wakairo/NewLang_Compiler/issues/2670) · [PR #2673](https://github.com/wakairo/NewLang_Compiler/pull/2673)

## 検証

- mainの全件CIは16件全部成功。遅れて届く変化の表（誤り448本）の誤受理は、0.7の112本から0本になりました。
- 独立の検証（正例36本、負例12本）は全部合格です。 [#2664](https://github.com/wakairo/NewLang_Compiler/issues/2664)

## 0.7 から変わること

- 実行時に選んだ `ptr` の持ち主を、合流の後も使える形が増えました。 [#2657](https://github.com/wakairo/NewLang_Compiler/issues/2657)
- **断られるようになる正しい形があります**：片方の腕で持ち主を閉じて新しく開き、合流のすぐ後に解放する形（条件が実行時でも `OWNER-SELECT-DEFERRED`。次の版で戻す予定）、条件が定数で2人以上の持ち主から選ぶ形（`OWNER-SELECT-DEFERRED`）、条件が定数の `if` の来ない腕で中身を書き換える形、くり返しの中で変数を一度変えて戻す形の一部（`assert` を足すと通ることがあります）。

## 既知の不具合

- 実行時に選んだ `ptr` の持ち主を、`match` で選ぶ形などで、まだ断ることがあります。 [#2657](https://github.com/wakairo/NewLang_Compiler/issues/2657)
- `--audit-summaries` は調査用の出力です。`ptr` の持ち主を運ぶ直和を素通しする関数で、結果の札を1つに決めた誤った行が出ます。この行は受理の判定には使っていませんが、保証の根拠として読まないでください。
- 到達しない `Vacant` の腕で確保すると、内部エラーで断ることがあります。

## ⚠️ 安全に関わる既知の不具合（2027-01-01 追記）

**この版のコンパイラは、メモリの範囲外を読む誤ったプログラムを、正しいとして受理することがあります。新しい版 [compiler-minus-0.7.2](https://github.com/wakairo/NewLang_Compiler/releases/tag/compiler-minus-0.7.2) へ更新し（0.7.1 にも別の不具合が見つかりました）、この版で受理した結果は検査し直してください。** 仕様の変更ではなく、コンパイラの実装の不具合です。 [#2670](https://github.com/wakairo/NewLang_Compiler/issues/2670)

| | 起きること | 例 |
| --- | --- | --- |
| 1 | `if`、`match`、くり返しの中で `HeapArray` を別の長さの物に入れ替えると、合流の後やくり返しの次の周でも、前の長さを信じます。生成したCは範囲外を読みます（この版でAddressSanitizerの `heap-buffer-overflow` を確認） | `replace` で長さ8の配列を長さ1に替えた後、3番目の要素を読む |
| 2 | くり返しの外の変数どうしの関係（`lo <= hi` など）が、何周か後に崩れても、成り立つとして扱います。引き算が負になるのを見逃します | くり返しの中で、複数の変数の中身を順にずらす |

- **影響する版**：`compiler-minus-0.7`（`e3295614`）と、修正の前のmain。修正は、コミット `62e6b4e3f47030543e25364a5a7c460e163ead72`（[PR #2673](https://github.com/wakairo/NewLang_Compiler/pull/2673)）から入っています。いつ入った不具合かは調査中です。分かるまでは、これより前の全部の版を対象と考えてください。
- **保証できない範囲**：上の2つの形を含むプログラムでは、この版の受理は、メモリと算術の安全の根拠になりません。自分のプログラムに形があるかを目で探すより、新しい版で検査し直す方が確実です。
- **検査し直す手順**：新しい版を組み立て、全部のソースに `newlangc --check` を流し、Cも作り直します。断られた時は、誤りが見つかったか、前の版がたまたま通していた正しい形かのどちらかです。後者では、くり返しの中に `assert(x0 <= q);` のような確かめを1つ足すと通ることがあります。

## 完了宣言

Pank Minus 0.7のコンパイラ実装は、事前に固定した仕様本文・errataの範囲で完了しました。完了判定日は2026年12月31日（JST）です。 [完了判定と対象範囲](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8244880418)

実装の注釈付きタグは `compiler-minus-0.7` です。判定対象のコミットは `e32956140c001e4dcfa0234479d8ddaab4a70ba9`、treeは `1eddf197ccd5606e2e5b7d301abcba629b2b5a85` です。既存の `spec-minus-0.7` は言語仕様の採用時点を指します。 [採用コミット](https://github.com/wakairo/NewLang_Compiler/commit/e32956140c001e4dcfa0234479d8ddaab4a70ba9) · [仕様本文](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_v0_spec.md) · [errata](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_Minus_0_7_Errata.md)

## 主な変更

- 条件分岐で選んだ所有者を、その後の参照や関数からの返却に引き継げるようにしました。選ばれなかった側の解放と、短絡評価で生じた一時領域の解放も検証しました。 [#2652](https://github.com/wakairo/NewLang_Compiler/pull/2652) · [#2656](https://github.com/wakairo/NewLang_Compiler/pull/2656)
- 呼び出しから返る所有値について、直接フィールドの長さとタグを由来する所有者に結び付けます。複数のペイロードなしタグも区別します。 [確保成否8通りのC17・native検証](https://github.com/wakairo/NewLang_Evidence/tree/de740a4a47d22ef57cad38bc2d24aad020d4dada/cycle31/c/ledger/candidate-9bc408e)

## 既知の不具合

このリリースのコンパイラには、実行時に決まる条件で選んだ `ptr` 所有者の由来を合流後まで保持できず、仕様上の対象となる形を拒否する場合があります。条件式での補助関数呼出しの位置によって結果が変わる例と、ループから所有者選択の関数を呼ぶ際に `--check` は通ってC17生成だけが拒否する例も確認されています。固定版の完了判定後に見つかった既知事項です。 [不具合と影響範囲](https://github.com/wakairo/NewLang_Compiler/issues/2657)

## 検証

- 公開の版内正例74/74・負例17/17を照合しました。独立Track Rは事前固定24/24（native 45/45）で、独立Track Fは同じ採用候補を承認しました。 [公開回帰](https://github.com/wakairo/NewLang_Evidence/tree/1f74f0a689d0a3cf5450954c0fd781f0870b8908/cycle31/c/ledger/candidate-70a2ebe) · [独立R](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243697222) · [独立F](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243809599)
- 採用後のmain Full CIは必須8/8・全16ジョブ成功。元ログで11実行枠のcheckoutとFull設定を確認しました。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52901543420) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/52901543373) · [検証記録](https://github.com/wakairo/NewLang_Evidence/tree/f01c5e04f43a382ad962ef2b181d4885ac6e9546/archive/cycle31-t/main-2656-e3295614)

明文でDeferredとした構文・機能と、過去の未実行項目は、完了判定の記録に記載しています。 [第31回の締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8245055418)



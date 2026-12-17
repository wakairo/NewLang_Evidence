## R FINAL — #2305 修復 HEAD `9d48de4`

元の FIRST の著者と今回の実行者は同じ独立 Track R。固定 HEAD `9d48de463a7220e63347696bc581576e067d7063`、tree `b284c574de1bd59f342551b5867f8b91126eb3ac`、単一親 `ab1a1879068a69101a65a72af6caa0da5ab58c59` を照合し、元の4入力・oracle・予測は元の bytes のまま使用しました。新しい隔離 Cloud で LLVM 無効 Release 1構成をビルドし、45分枠内に 27 コマンドを各1回測定しました。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797304498) · [固定 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7796279472) · [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797408023)

**FIRST の正例予測には未達です。** 既定 check・明示 check・明示 assume で 01・02・03 の静的判定と発行結果はそれぞれ同じでした。

- **01 除算**。CHECK と stdout 発行が全モードで終了値3。最初の予測差は `loan_write(cell)` の `LOCAL-LOAN-PROFILE` です。除算の前提、置換順、商7・最終値0、契約モードの生成 C／native の差は未観測です。 [最初の意味ある結果](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797431113)
- **02 加減算**。全モードで CHECK は終了値0、stdout 発行は `V1-BACKEND-UNSUPPORTED` で終了値4。C17 成果物が0 bytes のため、値 `0,236`、assertion の生成・省略、strict C17／native は未到達です。
- **03 別値の負例**。全モードで CHECK・stdout 発行・名前付き発行が終了値3、発行 stdout 0 bytes、既存出力12 bytes を保全しました。01 と同じ字句貸出での拒否なので、別値への fact の伝播や除数0の判定は未確認です。
- **04 偽の契約**。既定 check の CHECK、C17 発行、strict C17 O0・O2 ビルドは終了値0。生成 C で比較、診断、`abort()` を確認しました。O0・O2 の両 native は `NewLang: assertion failed` を stderr に出し、SIGABRT で終了しました。04 の測定は既定 check のみです。

元の準備 ACTUAL・FIRST と6点の原本を保全し、今回の原ファイル168点を隔離領域に保存しました。raw 投稿を個別 GET し、公開証拠13点を本文から復元して bytes・SHA-256 を再照合しました。 [raw・未実行範囲](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797486003) · [準備 ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7796271879)

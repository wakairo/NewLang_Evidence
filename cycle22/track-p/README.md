# 第22回 Track P の測定

基点 `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` の tree は `f8bd437951551cc14740572808b235bf7a529897`。G07、V07、B19、S30 は `original-sources.tsv` の固定 Git blob と `originals.sha256` で照合した。[#2596 RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171064695) [#2557 RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171065580)

| 原本 | 基線 CHECK | 基線の本体展開 | 基線の保持値ピーク |
| --- | --- | ---: | ---: |
| G07 | 受理、通常 C17 と strict GCC native 成功 | 1,116 | 3,790 |
| V07 | `P3-RESOURCE-LIMIT` | 1,338 | 4,096 |
| B19 | `FIELD-STALE-BASE` | 1,562 | 2,353 |
| S30 | `USIZE-ADDITION-PRECISION` | 未計測 | 未計測 |

無計装の基線は GCC 14.2 Release frontend。時刻と最大 RSS は `baseline.tsv`。計装の回数・理由・保持値は `baseline-trace/`。G07 の `history_limit` の本文だけを `usize(16)` から `usize(64)` に変える診断用対照は CHECK で受理。合否の条件は V07 原本のままの CHECK、通常 C17、native の値と解放。[オーナーの訂正と合格条件](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8170914440)

`guard-right-call.nl` の `top` は、基線で通常・広い要約検査がともに `USIZE-ADDITION-PRECISION` となり、実本体を開く。`guard-local-bound.nl` は普通の `let` に先に受けることで要約だけで通る。局所候補は全ての正常出口で一つの値に定まる整数の要約から、順序表現を実値のビットに戻して渡す。局所候補上で前者も本体展開なし。G07 原本は本体 525、保持値 3,597。V07 原本は要約段階の加算で先に止まる事象が消え、`main` の 327 本体＋753 要約の試行が値4,096個で停止。B19 原本は同じ `FIELD-STALE-BASE`。同一要約の既存応答の再利用を試すとG07の値は3,481まで減ったが、V07は4,096で停止。[前回との対照](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8168661429)

符号付きの最小値と負の値、符号なしの最大値、bool、Copyの積型、右腕で値を同値返却する呼出しを実行した。実行されない腕から値を引き出す加算と、戻り値が一つに定まらない上限の加算は基線と局所候補の両方で `USIZE-ADDITION-PRECISION`。局所単位 `ae11dbd8bae921520636bba8f2c1050179b24b38` の回帰登録は、基線のライブラリで要約を続けられず失敗することを確認済み。

成長する配列のループ対照は両版で CHECK、C17、native に到達。GCC14とClang23の O0/O2、通常とASan/UBSanで48観測。正常時は初回1バイト・伸長2バイトそれぞれ解放。初回失敗時は解放なし、伸長失敗時は前の要素が残り元の配列のみ解放する。Cの独自対照は別記録。

計装版は通常のリリースビルドから分離する。`tool/baseline-trace.patch.gz` を展開して基点の別作業ツリーに適用し、GCC 14.2 `Release`、`NEWLANG_FRONTEND_ONLY=ON` で `newlangc` を組み、`tool/measure.py` にバイナリ、出力先、固定入力を渡す。局所候補の全件は GCC14.2 Debug、LLVM23.1.3、通常の値上限の別走行で保存する。

## 保持値上限の追加測定

固定 `fd94401f3feed042685b9ecf39f78e328545baa8` は、評価済みの整数比較だけで既存の一点区間を使う。元の要約結果に実値を一律に書き込む `ae11dbd8bae921520636bba8f2c1050179b24b38` より変更範囲を絞った。短絡、符号境界、別枝への漏れの対照とプログラム・C ライブラリの通常実行は成功した。

無計装の同構成で V07 原本を基線と `fd94401` に交互に3回ずつ渡した。すべて CHECK exit 3 `P3-RESOURCE-LIMIT`。基線から狭い版へ、中央値の user CPU は 10.833112 秒から 17.261883 秒（+59.3%）、system は 1.793830 秒から 2.668832 秒、wall は 15.580854 秒から 24.777799 秒、最大 RSS は 1,443,320 KiB から 1,515,848 KiB。全対で user CPU が増えた。広い版でも C の別測定で増えており、両方の採用は保留。 [C の交互測定](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171846729)

| V07 の試行 | 実本体展開 | 要約で検査 | 既存応答の再利用 | 証明作業量 | ピーク保持値 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 数値を保つ要約 | 155 | 357 | 0 | 106,148 | 4,096 |
| 数値を落とす要約 | 172 | 396 | 0 | 121,520 | 4,096 |
| 数値を保つ本体 | 331 | 0 | 376 | 234,893 | 4,096 |
| 数値を落とす本体 | 246 | 0 | 387 | 165,363 | 4,096 |

原本の `main` を計装した各試行の値は `diagnostic/round-work.stderr`。最初の試行で応答が見付からないことだけでは、数値を落とした経路に同じ結論を適用できない。要約の明示的な `SUMMARY-PREMISE` は実引数を評価した後に出る。実際に失敗した呼び出し位置を選んで定義試行全体を巻き戻す試作では、他の呼び出しに要約を使う余地がある。V07 の保持値上限への到達は残った。後続の数値境界の失敗をこの再検査の条件にはしていない。

`controls/selective-call-site.nl` は同じ保存場所を二つの実引数にする `exchange` と、別の場所に書く `write_at` を含む。要約の監査は2引数が同じ場所を指せることを確認した。計装により `observed` の再検査で `exchange` だけ実体を開き、先行の `write_at` を要約で処理すると示した。基線、試作のいずれも CHECK、C17、strict GCC native が成功した。

過去の分離案を調整して標準上限で測り、実本体を251回分離し211回は既存応答で結果を渡せた。数値あり・なしの分離試行はどちらも `P3-RESOURCE-LIMIT`、通常の最終 CHECK も同じ。既存の応答は Domain と region の数が変わらず、実際の保存場所の変更を説明できるときに限る。所有配列の交換には既存の `EFFECT_CHANGE` を適用できない。 [分離案 #2595](https://github.com/wakairo/NewLang_Compiler/pull/2595)

別の原因測定では、一時的に値の上限を 8,192 にした計装版で V07 原本の CHECK、C17、strict GCC native が成功した。数値を保つ `main` の完了に 5,142 の保持値と 195 実本体、445 要約が必要だった。この走行は上限の因果切り分け用であり、合格条件は標準上限のままの原本。履歴の大きさだけを変えた G07 の対照や V07 の部分実行も同じ条件の確認に数えていない。

## #2557 の .len 診断

私有候補 `d704153c30b86a4a88cff1ead24ac710b224a484`、tree `b5c0db4cae71407b0c6782472b6953b89ac8b356`。基点の直接の子。配列と実フィールド `len` の `.len` を元と同じ点の `SOURCE-DOT-RESERVED` で拒否し、`value@len` が実フィールド、`len(span)` が借りた span の長さと説明する。後続診断はどちらの意味かを選んで修正を出さない。

GCC14.2 Release で基線は新回帰の8箇所が失敗し、固定候補の `p2584` は2/2成功。追加76観測で通常 CHECK、`--errors=some`、C17、C ライブラリの入口を照合し、拒否で記名済み出力を保持。 `.length`、代入、`&`、`const` は診断がバイト一致。正しい配列の貸出しとフィールドの `@len` は前後の生成 C がバイト一致。GCC14.2 と Clang23.1.3 の O0/O2 の native が16/16成功した。 [自動修正の独立試作](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171845639)

隣接する既存テストも合わせて5/5。通常の配列長と実フィールドを C に export する別対照は、両コンパイラ版とも strict GCC14.2 と Clang23.1.3 の O0/O2 の8 native が成功した。生成ライブラリの C とヘッダの差はコンパイラのソース識別コメント1行ずつ。C が #2626 を main `7fcdefc393f3ddc76bc125aaade49e68fec38e52` に採用した。 [#2626](https://github.com/wakairo/NewLang_Compiler/pull/2626)

## 採用保留の関数要約版の全件試験

`ae11dbd8bae921520636bba8f2c1050179b24b38` の GCC14.2 Debug＋LLVM23.1.3 は 02:24:34 UTC に起動し、03:26:07 UTC に同じ走行を完了した。通常1,473登録の全件に結果があり、1,472件成功、`p2596_ways.integration` #1175 の90.12秒 Timeout が1件。全体は3,692.81秒で CTest exit 8。元の CTest 生ログ、失敗記録、実行一覧と構成時一覧を `full/` に保存した。2件の T991 合成登録は別構成で同じ `newlangc` を参照し、2/2成功。

`p2596_ways.integration` の TIMEOUT は90秒。元の試験は3種類の入口の小例と追跡済み入力の各入口を比べる。基線と `ae11dbd8` では試験スクリプトと追跡済み入力の内容が一致する。同じ構成で組んだ各バイナリの識別値、試験登録、対象の入力の一覧を `full/` に収録した。C は #2626 が入った main の CI を別に追っている。

全件完了後、無改変の試験を GCC14.2 Debug＋LLVM23.1.3 の基点と候補で順に直接実行した。両方とも終了コード0、標準エラー出力は空。標準出力はバイト一致し、96件の小例のチェック（72受理）と追跡2,926件について各版内の入口一致を確認した。追跡済み入力の版間の受理個票はこの試験の比較対象外。

| 同じ試験を個別実行 | wall 秒 | user CPU 秒 | system CPU 秒 | peak RSS KiB |
| --- | ---: | ---: | ---: | ---: |
| 基点 `fb131b48` | 105.201 | 72.133 | 22.178 | 120,996 |
| 候補 `ae11dbd8` | 114.797 | 70.642 | 21.744 | 121,072 |

両方とも登録時の90秒を越え、候補固有のCPU時間増はこの比較では観測されなかった。元の全件には1件の Timeout が残る。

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

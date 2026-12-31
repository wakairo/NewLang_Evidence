# 第31回 #2652 修正版の独立Track F

**指定F範囲で採用可。** 固定HEAD `79541b5cbd96fc00486ea168d9438142c9bd06c9`／tree `f2c2673a3668f1a3439213428634b4323179c8fb`。自然PR仮合成 `5423ab0e51cc399dcfa726f8e82c604b9d3fcf37` も同tree。旧HEAD `9406b6d07eab8873f231646c1707148bc6c278eb`／tree `a45188cd374591c1715a809cbcefd188af9dd550` は直親。実main `677dd17f97d34cbd6e2dc51e4d7571594906e103` の参照仕様と候補の正本・errataは一致した。実装担当と別のF Cloudで両HEADを独立取得し、GCC 14.2・CMake 3.31.10 Release frontend-onlyでビルドした。 [修正版RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8242218602) · [前回F判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8242219493) · [固定版](results/identity)

## 追加差分と回帰の解消

差分は `src/c17_copy_call_internal.h` のみ。ファイルスコープの `nl_release_one` 定義を削除し、実際に出力する `NL_CHECKED_DEALLOCATE` の各ブロックにvolatile関数ポインタとその呼出しを置く。確保側は従来どおり。既存 `taken-conditional-trial` のCHECK・名前付きC17は両HEAD 0。旧版は呼出しが0件でも宣言が1件残り、厳格Clangで `-Wunused-variable`。修正版は宣言・呼出しとも0件で、Clang 19.1.7の厳格C17 O2はASanあり・なしで通過し、通常と初回確保失敗指定で確保0回を確認した。解放のある既存trial、2つの所有元の選択、e01のloopでは、生成C中の解放宣言と呼出しがそれぞれ1/1、4/4、1/1。実行は通常と確保失敗の順序・解放回数がClangとClang ASanそれぞれ12/12で一致した。完全な厳格Clang holdingもASanあり・なしで成功。自然PRのASan a1はClang 23.1.3で同じholdingを含め93/93成功。 [生成C比較](results/emit.tsv) · [差分](https://github.com/wakairo/NewLang_Compiler/commit/79541b5cbd96fc00486ea168d9438142c9bd06c9) · [自然PRのASan a1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52888869683/job/163735707007)

## 公開範囲の再照合

- 前回固定の公開104本はCHECK・名前付きC17、先頭診断、退避した出力、通常nativeの記録が旧HEADと全一致。版内正例74/74（ptr 29・HeapArray 45）は両入口と厳格GCC nativeを通過し、規範負例17/17で目的拒否と出力保全を確認した。Deferred・重複分類とE2の観測も同じ。既存下限は3054/3054、関連GCC CTestは4/4。 [公開表](results/public.tsv) · [下限](results/lower.tsv)
- 35の固定F対照も旧HEADと全一致。実行可能な31正例はGCC、Clang、GCC ASan＋UBSan各100/100。短絡の到達辺、MATCHの保持と終端、e01の成功時に選んだ周回の元のReturnと全確保失敗時の非所有Break、e03の同一ptr ownerの運搬を再確認した。対応する負例3本は目的拒否と既存・未作成先の保全。効果を持つ右項の結果からptr ownerを選ぶ派生1本は両入口の `P13-JOIN-PRECISION` を維持。 [F対照](results/controls.tsv) · [原ログ](results/raw-logs.tar.gz)

全CTest・LLVMはFのローカル実測範囲外。自然PRの必須FullはCの採用手順に従う。 [復元手順](REPLAY.md)

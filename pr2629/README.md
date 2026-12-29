# 第23回 Track F #2629 の独立審査

基線 `ec0fd296e54facaf55a935917cab30123d6b3306`、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`。候補 `56bbd418724dc7d40636aac87a86bb4fe2e93918`、tree `f717033ed1e2bf746b0bc2a06ac400ab76ff886f`。Linux x86-64、GCC 14.2.0、CMake 3.31.10 Release frontend-only。 [RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8176374194)

- 独立固定20本は両入口とも正例11受理、負例9拒否で、合否・診断コードに差は無い。正例40回の厳格C17実行はO0/O2で値・確保失敗時の列に一致し、拒否は既存ファイルと不在の出力先を保全。 [入力と期待](https://github.com/wakairo/NewLang_Evidence/tree/3973fef0d8d95a5e259cd9a2f4b83037f10d9237/cycle23-f)
- 公開R40は入力40本のSHA-256を前回の固定台帳と照合し、通常CHECK/C17を全件再適用。V07の資源拒否が受理に変わり、残る39本は合否と先頭エラーのコード・行に差がない。正常原本・変更後の20本はすべて実行が成功。G07は14/14、V07は標準4,096のまま18/18、B19は行496 `FIELD-STALE-BASE` と既存・未作成の出力先を保全。S30原本も自己検査と3/3が一致。G07/V07/S30は各GCC O0/O2と同ASan/UBSanで実行。 [R40](https://github.com/wakairo/NewLang_Evidence/tree/8d3cd31cfe51a0fb1077cfa61ec255b54d70461d) · [S30](https://github.com/wakairo/NewLang_Evidence/blob/8465a196cd44264298e57418f4b9f7125ac7482b/good/S30.pank) · [基線R40の不変台帳](https://github.com/wakairo/NewLang_Evidence/blob/17345bdd603eec3f89b8992d38972f4efb91ac77/cycle22-review/originals/r40-candidate.jsonl)
- 要約入口 `always`／`never` の再リンクでもG07/V07/S30の両入口が成功し、B19は目的拒否。S30の監査入口は exit 3、先頭 `USIZE-ADDITION-PRECISION`、監査241比較中のopenに精度2と探索上限3。通常入口の改善と監査の未達を区別する。規範例の `counter`、`text`、`grow`、`take_down` は公開本文から取得する候補の試験をGCC O0/O2で補助実行。
- `exchange_place` は実write refの固定field列を解決する。通常入口2中継の正例で `apply_summary_effect` が実際に `Exchange` を適用する位置はCHECK・C17とも3回。別field、旧長、live span・要素refとOOMの独立対照を確認。 `heap_array_idle` 照合後、旧印と要素事実を除き、再び実所へ `Exchange` を記録する。配列ownerを直和経由で交換する独立対照と外部ABIを跨ぐ交換要約は今回未確認。Clang、全CTest、公開の大規模集合全件は再測定していない。
- `src/semantic_check.c` は基線から差分0。基線と同様、通常loopは要約保存、stutterは実体へ進む。 `may_specialize` と `all->specialized` の取消し条件を維持した。Aで当初問われた真の取消し辺の到達可能性は未確認。

## 再現

基線と候補を個別に同じGCCでビルドする。公開原本は上記固定SHAのcheckoutから取得する。 `public-run.py COMPILER R40_ROOT S30_SOURCE OUTDIR` は行別に両入口、先頭診断、時間、最大RSSと公開assertを記録する。固定20本の実行器は固定資料の `observations/run-controls.py COMPILER CASES OUTDIR TRACE_C`。 `build-variant.py BUILD SOURCE always|never OUTDIR` は同じReleaseライブラリで `main.c` の入口マクロだけを変える。経路は未編集の `semantic_check.c` を別物のGCC coverageオブジェクトへコンパイルし、`instrument.py` と `probe-covered.py` で観測。生出力は `raw.tar.gz`。

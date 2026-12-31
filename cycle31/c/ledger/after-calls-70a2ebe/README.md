# swap後の到達条件を分けた #2656 の回帰

第31回候補 `70a2ebe68041662039d129723578845e6eb7a626`、tree `1eddf197ccd5606e2e5b7d301abcba629b2b5a85`。先行 `5526400` とコンパイラのソースは同一で、変更は `tests/p2557/after_calls.py` のみ。更新版の試験はGCC14 DebugとClang23 ASanのコンパイラで79/79成功した。 [先行Production f2の失敗](https://github.com/wakairo/NewLang_Compiler/actions/runs/52893847572/job/163752149020) · [テスト変更](https://github.com/wakairo/NewLang_Compiler/commit/70a2ebe68041662039d129723578845e6eb7a626)

`z=false` を `a` と交換すると、§17.4の実状態で `a=false`。§27.4の未到達腕にある添字アクセスは行われない。候補の通常CHECKと名前付きC17は受理し、span長1に対して添字0と99を実際に渡して、どちらも戻り値0。GCC14 strict C17とClang23 ASan＋UBSanで確認した。 `z=c` または `z=true` の場合は交換後の値が真になり得るので、添字を制限する証明なしには通常CHECKも名前付きC17も `SPAN-ELEMENT-BOUNDS` で拒否し、既存出力を保全する。基線 `9f28497` は3形すべてを同じ診断で拒否。古い負例を候補で成立した仕様内の正例として残し、到達可能な `z=c` を目的負例にした。 [3形・両入口の観測](observations.tsv) · [実行した生成C](fixed-false-actual.c)

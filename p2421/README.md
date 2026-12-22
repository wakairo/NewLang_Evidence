# #2421: borrowed MATCHの腕で確保が二重に数えられる不具合

- base: NewLang_Compiler `7cc4d3f2156668a320f11f762e6dfc30f62ef6c6`
- HEAD: `b51a71e32a63556ae2d13268e717970cbd81cdd3`
- `probes/`: 値MATCH（val）、借用MATCH（ref）、書込み借用MATCH（wref）、IF（if）の同じ腕を並べた例と、生成・実行スクリプト。
  スクリプト内のpathは作業環境のもの。
- `r-2421-old.txt` / `r-2421-new.txt`: 基準mainと修正後の結果。末尾の `b*`、`v*` は Evidence `45e92db` の
  `borrowed-match-allocation` にあるCの再現例。
- `ctest-summary.txt`: 全試験。失敗2件は作業環境が原因（root実行の p694、Clang UBSan runtimeが無い p1544）。
- `asan-summary.txt`: compiler自身をASanで作り、関連試験を流した結果。

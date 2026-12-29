# 第22回 統合9ffe GCC 14.2 Debug＋LLVM 23.1.3 全件成績

統合コンパイラ `9ffe9e0f87f94a2bcde508070204bd481ef2001e`、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`、親main `7fcdefc393f3ddc76bc125aaade49e68fec38e52`。標準1,472件が初回で全件PASS。登録の試験名集合と個票の全件を照合した。`p2596_ways.integration` は通常の90秒上限のまま45.92秒で成功した。先行固定c222の同試験は46.05秒、標準1,472件も全件PASS。

2026-12-29 04:08:13から04:35:56 UTCまで、4 workersで実行した。CTestの実時間は1,662.62秒、CTest終了値は0。外側の実行ツールには終了値1が表示されたため、`timing.txt` に記録した実CTestの値と全個票を照合した。`ctest.log.gz` と `last-test.log.gz` は初回のコンソールとCTest詳細の原本をgzip化したもの。T991の承認済みopt-in 2件とReleaseの固定17形・ネイティブ54件・焦点CTest 4件は先行する資料に保全した。

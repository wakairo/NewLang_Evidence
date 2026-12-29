# 第22回 c222 GCC 14.2 Debug＋LLVM 23.1.3 全件成績

固定コンパイラ `c222b1a9a62d7f00013fcd9ea4a7540673b68c24`、tree `9ca675006effd5f9bd80b769fea5a3efcd9b8632`。標準登録1,472件が全件PASS。`p2596_ways.integration` は通常の90秒上限のまま初回46.05秒で成功した。登録全件と `tests.tsv` の試験名集合が一致することを確認した。T991の承認済みopt-in 2件は上位の開始資料に保全済み。

2026-12-29 03:05:49から04:06:00 UTCまで、2 workersで実行しCTest終了値は0。外側の統合シェルの終了値は1で、`timing.txt` に記録したCTestの値と全個票を照合した。`ctest.log.gz` と `last-test.log.gz` は初回のコンソールとCTest詳細の原本をgzip化したもの。

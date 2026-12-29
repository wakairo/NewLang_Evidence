# 型付き HeapArray<byte> とW06の対照

公開W06は Git blob `94605771d0b309a6c4d3d7822565457a7d5e0a12`。compiler `d4fb2c8471d22db997bcbc6b764a8bfbccc22242` を通常の値引数要約の基線とした。W06の `Record` は `HeapArray<byte>` と `u8` を持つ。残っていた型の壁は、配列の要素に使う判定が数学的な整数型を数える一方、表現を表す型付き `byte` を数えないことだった。

`heap-byte-only.patch` は `HeapArray` の要素の判定だけを広げる。一般の値とraw backingの権限には手を加えない。要約監査で `load` の `returns a heap array`、`weigh` の `takes a heap array` が消え、比較は1→5、確認は1→7、拒否・停止・誤差0。通常CHECKとCライブラリ出力は両版で成功した。 [仕様 §5.1a・§25.14](https://github.com/wakairo/NewLang_Compiler/blob/50d290adcf5f10e3f7ff2edcc987322e85f63063/docs/reference/NewLang_v0_spec.md#51a-バイト表現を表す-byte)

`native.c` と `stub.h` は同じC境界の対照。正常、入力終端、短いヘッダー、長さ制限、短い本体、確保失敗を、両版の生成CでGCC 14とClang 23 ASan＋UBSanの O0/O2で計48回実行した。戻り値・出力先の値と、確保／解放列が全て一致した。列はcompiler、host C、最適化、シナリオ、確保と解放の出力。再現時は `newlangc-owner-input-production` と `newlangc` をbasenameとしてそれぞれ `--emit-c-library BASENAME SOURCE --c-header record.h` を出力し、このディレクトリで `bash run-native.sh /path/to/Compiler/tests/p2507/trace.c` を実行する。型付きbyteの採用判断は全件確認する統合版で行う。

同じ550本の観測器の再実行では、通常判定421受理・129拒否、本体非参照は411本。本体を要したのは30観測行・24実定義。直和の引数だけを足した試作との差はW06の `read_record` 1定義で、観測器は `told` と記録した。通常と観測の終了値と先頭診断は550本で一致した。古い本体非参照398本からの内訳は、直和の値引数で12本、型付き `byte` で1本。

採用候補の固定統合 `742668898a69d4c5585dc1b0699d39205e58dd68` でも同じ監査とCライブラリを独立に再生成し、基線と候補の48回を再実行した。監査の集計は同じで、戻り値・出力先・確保と解放の列も一致した。

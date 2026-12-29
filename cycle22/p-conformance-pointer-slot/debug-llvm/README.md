# GCC 14.2 Debug＋curated LLVM 23.1.3 の開始記録

固定候補 Compiler `c222b1a9a62d7f00013fcd9ea4a7540673b68c24`、tree `9ca675006effd5f9bd80b769fea5a3efcd9b8632`。標準登録は1,472件。2026-12-29 03:05:27 UTCに全target完了、03:05:49 UTCに2 workersで全CTest開始。開始時はcgroup CPU相当4、P/Tの測定も並行。これは開始を固定した資料で、全CTestの成績は未収録。

最初のconfigureにはSDK prefixが欠けていたため、`NEWLANG_SDK_ROOT` をcurated SDKへ指定。最初の全targetはLLVMのC API smokeのリンクで `-lxml2` の開発用リンク名が欠けて停止。Pの共有 `/workspace/scratch/cycle7-p-evidence/link` の `libxml2.so` がホストの `libxml2.so.2.9.14` を指すことを確認し、`LIBRARY_PATH` から同じbuildを再開した。LLVM C API smoke 1件、Debugの局所貸出し8 unit、T991のopt-in承認済み合成2登録は別途すべて成功。

# 第25回 統合ビルド整理前の復元記録

Track Pの作業元は `b9575be3a15a33a664e8d3190246cafc4bed8dac`、tree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e`。追跡済みソースの変更なし。2026-12-29 23:59:53 UTC、Evidenceの保存ref `cycle25/p-owner-loops-evidence` を別の空の領域へHTTPSから新規取得。コミット `7513e66a58bee0ced157c175776226e2956d17cb` とtree `0efef06dedde42941d621473d978a4c81bdb656d` を照合した。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/7513e66a58bee0ced157c175776226e2956d17cb/cycle25/p-owner-loops/integration-build-cleanup)

新規保存15ファイル・1,898,484 bytes、先行の5b3／5bca保存35ファイル・1,700,330 bytes、b957保存57ファイル・4,123,648 bytesの全path・size・SHA-256が一致。新規manifestのSHA-256は `2d3681a7bc25fb2034d4a6e9dfc61df2938828f4300abd79be97d0b98465f393`。両世代の固定CLIは展開後に元SHA-256と一致し、`--version` が成功した。b957の旧出力10ディレクトリの1,221ファイルも展開・照合した。別の新規取得でCompiler各3版の実treeと `git archive` 全bytesも比較した。 [入力の復元結果](https://github.com/wakairo/NewLang_Evidence/blob/7513e66a58bee0ced157c175776226e2956d17cb/cycle25/p-owner-loops/integration-build-cleanup/compiler-source-restore.tsv)

整理予定は `cycle25-p2-integration-full-build` 内でCMakeレシピと実file typeが一致した623ファイル。論理1,236,607,838 bytes、対象の割当1,238,208,512 bytes。作業tree、SDK、生成C、入力、原本ログ、stdout／stderr、構成は保持する。 [対象台帳](https://github.com/wakairo/NewLang_Evidence/blob/7513e66a58bee0ced157c175776226e2956d17cb/cycle25/p-owner-loops/integration-build-cleanup/eligible-generated.tsv)

上記復元記録をpushし、remote HEAD `27121fd1695fd5cb846a2ca94969b19406143133` の一致を確認してから、2026-12-30 00:00:51〜00:00:55 UTCに対象623ファイルを削除した。buildの割当は1,350,406,144 bytesから112,197,632 bytes。実際の空きは1,238,208,512 bytesと623 inodes増え、他の25,770ファイルのメタデータは前後で一致した。生の `df`・`du` は同じ `receipts/` 内の `integration-build-cleanup-disk.log` にある。

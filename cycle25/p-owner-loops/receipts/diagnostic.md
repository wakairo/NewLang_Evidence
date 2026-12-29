# 第25回 所有者直和ループ診断の復元照合

担当 Track P。Compiler PR [#2637](https://github.com/wakairo/NewLang_Compiler/pull/2637) の候補は `4dac60902390753b7f849ae7de9b5469df0d7411`、採用時 main は `34a0c9efbb37f42fcb3c612f00dcac343d179876`。双方のtreeは `7d7e0994218edb8cb1ee31578cef103c4e50c35b`。元sourceおよび比較の観測内容は [診断保存コホート](https://github.com/wakairo/NewLang_Evidence/tree/85d2ab918f4f93eabc41d53d5026bf62143d2f4c/cycle25/p-owner-loops/diagnostic) に記録した。

2026-12-29 13:37 UTC、`NewLang_Evidence` の HTTPS remote の `cycle25/p-owner-loops-evidence` を独立した空ディレクトリに通常shallow cloneした。archive HEAD `85d2ab918f4f93eabc41d53d5026bf62143d2f4c`、tree `ae7f7e55a7da5bfdc1b8fb6beedd8eb1e6a20f35` を照合した。対象369ファイル、261,334 bytesの相対path・実サイズ・SHA-256およびmanifest自体を照合した。manifest SHA-256 `6936477454206e7d5346299b7f926de1b0502fec87586924c10fb46950bfe62a`。作業中のCompiler、固定CLI、初回診断ログを含む実測元は保持する。

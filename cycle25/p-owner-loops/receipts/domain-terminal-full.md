# 第25回 Domain終端候補の全登録と旧出力の復元照合

Track Pは2026-12-29 17:20:46 UTCに `NewLang_Evidence` の `cycle25/p-owner-loops-evidence` をHTTPSから別のディレクトリへ新規取得した。固定コミット `1cb72b66d233082b979235f40338f768f4442156`、tree `614f20a651d0405e39e47514e2e5961810512830` を確認した。manifest対象57ファイル・4,123,648 bytesの相対パス、サイズ、SHA-256が一致。manifest自身のSHA-256は `94ba5946fc795c347119a3328c672f8f588a0b326368072b531fe6713e57e26d`。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/1cb72b66d233082b979235f40338f768f4442156/cycle25/p-owner-loops/domain-terminal-full)

旧出力の10ディレクトリを展開し、1,221ファイル・2,378,204 bytesの全path、サイズ、SHA-256を確認した。旧出力manifestのSHA-256は `a091d27e452018255b0ec5a84f22a20da4a2d66b3a98705a8129729ff3d9e0fa`。固定 `newlangc` を展開し、同じSHA-256 `41f2d1f48ec64047eed3e55a0419fd87e01322e739289ba4bcae9ed3fc71572e` と `--version` の正常終了を確認した。

復元した登録とconsoleから全登録1,478件、初回成功1,467件、既存出力の再試験10/10、時間切れの再試験1/1を再集計した。元の時間切れと出力衝突の個票、後続の成功、台帳3,041/3,041は固定アーカイブで確認できる。

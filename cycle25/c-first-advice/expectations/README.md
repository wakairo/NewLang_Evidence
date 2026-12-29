# 追加助言を含む診断回帰

初回の通常PRと再開後のProduction Fullで見つかった2件の出力期待を修正した。 `p1968` は先頭の診断・spanと、縮小変換の条件または宣言を示す助言を全て照合する。 `p2524` は関数の命名順と先頭の拒否を引き続き照合し、必要な境界とassertの案内の2行も確認する。 `--fix` の編集候補にassertは加えない。 [初回のvalidation RED](https://github.com/wakairo/NewLang_Compiler/actions/runs/52541629973) · [Production FullのRED](https://github.com/wakairo/NewLang_Compiler/actions/runs/52541718761)

修正は開発方針とテスト2ファイル。元の固定 `f315261a` のLLVM付きGCC Release CLIと所有権統合のLLVM付きGCC Debug CLI（`5b3cf743`）で修正2件を実行し、双方とも成功した。出力の扱いを検索して選んだp671・p679・p1975・p1983・p2003も前者で成功。標準エラー出力の全体や行数に依存する期待の検索を、診断コード検索に加える。

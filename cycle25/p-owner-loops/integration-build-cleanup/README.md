# 第25回 統合ビルド整理前の証拠

Track Pが所有する `/workspace/scratch/cycle25-p2-integration-full-build` を対象とした。CompilerのGitHub HTTPS remoteから別の空の領域へ `5b3cf743`、`5bca166c`、`b9575be3` の完全SHAを新規取得し、各treeと `git archive` の全bytesを元の作業域と照合した。結果は `compiler-source-restore.tsv` にある。 [PR #2639](https://github.com/wakairo/NewLang_Compiler/pull/2639) [PR #2640](https://github.com/wakairo/NewLang_Compiler/pull/2640)

初回の失敗と全登録、診断期待の再試験、Domain終端候補の初回と再試験、旧出力、固定 `b957` CLIは先行記録に保存済み。`newlangc-5b3cf743-and-5bca166c.gz` は5b3と5bcaで同一だった実行ファイルの実物で、展開後SHA-256は `5a6526516c4bdab285b9271de0ab265b623394dac81584685d1362c295492cab`。当時のbuildと空き容量の生ログも補った。 [5b3／5bcaの証拠](https://github.com/wakairo/NewLang_Evidence/tree/86020479b4e4d5010d3ec5e043a8c7c6f68411d5/cycle25/p-owner-loops/integrated-diagnostic-transition) [b957の証拠](https://github.com/wakairo/NewLang_Evidence/tree/1cb72b66d233082b979235f40338f768f4442156/cycle25/p-owner-loops/domain-terminal-full)

`eligible-generated.tsv` はCMakeのリンクレシピに記録され、実物の種類を確認した326 object、287実行ファイル、10静的ライブラリを列挙する。論理1,236,607,838 bytes。試験の生成C、入力、ログ・stdout・stderr、CMake構成、作業tree、各ローカル原本と共有SDKは整理範囲外。

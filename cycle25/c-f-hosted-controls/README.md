# 第25回のF対照を実行したGitHub Actions記録

独立Track Fが対象の固定版を静的に審査し、実測前に作った対照をTrack Cが試験専用branchへ写しました。GitHubホストのUbuntu 24.04上で、審査版と同じコンパイラ入力からビルドしました。審査可否と、この実行経路の独立性についてはFが判断します。 [審査Issue](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8190222205) [固定規範](https://github.com/wakairo/NewLang_Compiler/blob/34a0c9efbb37f42fcb3c612f00dcac343d179876/docs/reference/NewLang_v0_spec.md)

| 対象 | 審査版 | 試験専用コミット | 結果 |
| --- | --- | --- | --- |
| 所有権統合 | `5bca166c4cddc64d53c780bc1cdaad7722109ae0` | `a0c28e1bd7adaf71c1eedcdecd4f7090eda23aa8` | GCC14のstrict C17 `-O0`／`-O2` で12実行成功。対応する4拒否で `P5-SCOPE-OBLIGATION` を返し、指定出力を保全。 |
| Domain終端 | `b9575be3a15a33a664e8d3190246cafc4bed8dac` | `7eaf970e7469063446e8adf71c19570fc9577713` | GCC14とClangで10実行成功。別Domainの終了、各腕からのReturn、確保失敗を確認。24拒否は旧版比較8件を含む。 |

所有権統合は2個の保管先の終了順を逆にする対照と、所有者入り結果を二段中継する対照です。責務の終了を1箇所除いた各入力は、CHECKと名前付きC17の両方で拒否されました。 [Fの事前固定](https://github.com/wakairo/NewLang_Evidence/blob/2878a97fe2e507484bf1ef1b9a596a86215117a3/cycle25/f-ownership/static.md) [実行と元ログ](https://github.com/wakairo/NewLang_Compiler/actions/runs/52550252480/job/162590424991#step:9:1)

Domain終端は、生きたrootのない別Domainだけを先に終了できます。終了するDomainを入れ替えた入力は、生きたrootの終了拒否に到達しました。生きたloan、未選択の腕の終了漏れも拒否され、旧Holdingの元Domain・元Allocationの不一致、複数引数・非unitの署名は比較元と同じ先頭の診断を保持しました。 [Fの事前固定](https://github.com/wakairo/NewLang_Evidence/blob/16e95731627633a4400767c246d67d65f2e76403/cycle25/f-domain-terminal/static.md) [実行と元ログ](https://github.com/wakairo/NewLang_Compiler/actions/runs/52550750507/job/162592140528#step:9:1)

`github-job.log.gz` は完了したジョブのGitHub API出力、`github-step.raw.log` は日時付きの `F_` 行をそのまま抜き出したものです。`github-job.json` は同じジョブのメタデータで、`receipt.json` はファイルの来歴と件数を記録します。名前付き `.c` はログの `F_C17_GZIP` を展開してSHA-256を照合しました。 `inputs/` は固定ドライバーの置換から再現し、正例はGitHubランナーの入力ハッシュとも照合しました。

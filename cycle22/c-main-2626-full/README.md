# PR #2626 マージ後の main Full

対象 commit は `7fcdefc393f3ddc76bc125aaade49e68fec38e52`、tree は `b5c0db4cae71407b0c6782472b6953b89ac8b356`。PR先頭との比較ではファイル差分なし。pull_request で動いたPR検査とは別に、main push の二つの自然runを取得した。

- [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52440636699/attempts/1)
- [Production CHECK + C17/native](https://github.com/wakairo/NewLang_Compiler/actions/runs/52440636689/attempts/1)
- 必須8を含む全16ジョブが成功。実行11ジョブの生ログで checkout、`CI-EVIDENCE-ENVIRONMENT` の commit・tree、`Required CTest scope = Full` とテスト件数を個別に照合。
- GCC、GCC Release、Clangは並行構成ごとに1,474件、UBSanは2分割で1,468件、ASanは4分割で1,471件、Productionのfrontend/C17構成は2分割で1,473件。実行構成ごとの数であり、構成をまたいだ固有登録数ではない。

[jobs.json](jobs.json) は上記runと個別ログから確認した照合結果。元ログの正本はGitHub Actions。

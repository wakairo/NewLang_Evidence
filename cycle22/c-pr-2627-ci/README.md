# PR #2627の固定CI

PR HEAD `9ffe9e0f87f94a2bcde508070204bd481ef2001e`、base `7fcdefc393f3ddc76bc125aaade49e68fec38e52`。自然PRの合成commit `f8d0bb6749ee42eda5e21001b6c2e072c518c11b` とHEADはGitHub比較でファイル差分0、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf` は同一。

- 通常検証の必須8枠を含む16枠と、早期の非必須ASan/UBSanの2枠が成功。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52450023134/attempts/1) · [Production CHECK + C17/native](https://github.com/wakairo/NewLang_Compiler/actions/runs/52450023035/attempts/1) · [早期非必須](https://github.com/wakairo/NewLang_Compiler/actions/runs/52450023021/attempts/1)
- 通常の実行11枠のログについて、checkout、合成commit・tree、`Required CTest scope = PR`、テスト集計を確認した。[jobs.json](jobs.json)
- この記録はPRのCI。独立Fの判定と、採用後の実main Fullは別の証拠になる。 [F RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8174408628)

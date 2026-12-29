# 第22回 · #2627 採用後の main Full

- 実 `main` の採用commit `ec0fd296e54facaf55a935917cab30123d6b3306`、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`。審査対象のPR HEAD `9ffe9e0f87f94a2bcde508070204bd481ef2001e` とのGitHub比較はファイル差分0。 [採用commit](https://github.com/wakairo/NewLang_Compiler/commit/ec0fd296e54facaf55a935917cab30123d6b3306) · [Fの固定版審査](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8175012933)
- mergeで起動した二つのpush workflowは必須8枠を含む全16枠が成功。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406546/attempts/1) · [Production CHECK + C17/native](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406543/attempts/1)
- 実行11枠のログで、実checkoutのSHA、`CI-EVIDENCE-ENVIRONMENT` のcommitとtree、`Required CTest scope = Full` をそれぞれ確認。表の件数は各実行枠の最終CTest集計で、構成をまたいだ固有試験数ではない。

| 実行枠 | 件数 | 結果 | 元ログ |
| --- | ---: | --- | --- |
| GCC | 1474 | 成功 | [162267982824](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406546/job/162267982824) |
| GCC Release | 1474 | 成功 | [162267982866](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406546/job/162267982866) |
| Clang | 1474 | 成功 | [162267982850](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406546/job/162267982850) |
| UBSan u1 | 734 | 成功 | [162267982925](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406546/job/162267982925) |
| UBSan u2 | 734 | 成功 | [162267982802](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406546/job/162267982802) |
| ASan a1 | 368 | 成功 | [162267982997](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406546/job/162267982997) |
| ASan a2 | 368 | 成功 | [162267982873](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406546/job/162267982873) |
| ASan a3 | 368 | 成功 | [162267982868](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406546/job/162267982868) |
| ASan a4 | 367 | 成功 | [162267982535](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406546/job/162267982535) |
| Production f1 | 736 | 成功 | [162267982656](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406543/job/162267982656) |
| Production f2 | 737 | 成功 | [162267982369](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406543/job/162267982369) |

# #2629 のTrack T試行完了

非必須run `52462222847`、attempt 1、`pull_request`。公開PR HEAD `56bbd418724dc7d40636aac87a86bb4fe2e93918` の6構成はすべて成功した。6ジョブの実ログでcheckout `5f9c51c39b4c82754295e01b1806bae889d45102`、CTest範囲 `PR`、prefix `p2557`・`p2584`・`p2596` を確認した。試行では分割なしのPR選択を使った。 [公開Actions](https://github.com/wakairo/NewLang_Compiler/actions/runs/52462222847) · [固定HEADと必須CI](https://github.com/wakairo/NewLang_Evidence/tree/8fadd5a3293751293b25eb753046bcda8427d6f7/archive/cycle23-t/pr-2629)

作成06:10:55 UTC、最終job完了06:32:09 UTCで **21分14秒**。runner秒の和は **3,371秒**。作成から最終jobまでの15分条件に対し374秒超過した。 [計測条件](https://github.com/wakairo/NewLang_Compiler/blob/56bbd418724dc7d40636aac87a86bb4fe2e93918/docs/Compiler_CI_2453.md#計測)

| 構成 | CTest成功数 | runner秒 |
| --- | ---: | ---: |
| GCC | 939 | 619 |
| GCC Release | 2 | 544 |
| Production | 2 | 143 |
| ASan | 746 | 1,126 |
| Clang | 2 | 78 |
| UBSan | 891 | 861 |

最終のTrial ASanは06:13:23–06:32:09 UTC、選択CTestの実行時間は1,016.47秒だった。6構成の時刻やステップは [個票](trial-final.json)、checkout・範囲と選択実行の行は [実ログ抜粋](job-log-excerpts.json) に保存した。

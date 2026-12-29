# 第24回 #2636 採用後のmain Full

診断の期待値を修正したPR #2636は2026-12-29 12:06:23 UTCに実main `50d290adcf5f10e3f7ff2edcc987322e85f63063` に採用された。第一親は `27111f448b86ae82852fa2e31ecaaccdcde38d2b`、第二親は修正PRのHEAD `99342e65b241b1c3fcce623108d32b525da5f7b4`。tree `32223d1aab4bf528fd7b4082a17ee4413bfdee5e` は候補と一致し、GitHubのファイル比較は差分0件、Git transportの `refs/heads/main` も同じSHAを返した。 [PR #2636](https://github.com/wakairo/NewLang_Compiler/pull/2636) · [Gitオブジェクトの照合](provenance.json)

Fullの起動は12:06:26 UTCの実mainへのpush。修正前のFullの失敗と、修正PRの通常PR範囲での成功は、先に保存・復元した資料に記録した。 [修正前のFull](https://github.com/wakairo/NewLang_Evidence/tree/4134611ed0f52d955f0363ebbc0e02dd3335d215/archive/cycle24-t/post-2635-main) · [修正PRの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/4134611ed0f52d955f0363ebbc0e02dd3335d215/archive/cycle24-t/pr-2636)

| 自然push run（初回） | job成功 | UTC完了 | 経過秒 | runner秒 |
| --- | ---: | --- | ---: | ---: |
| [Compiler validation 52516972911](https://github.com/wakairo/NewLang_Compiler/actions/runs/52516972911) | 13/13 | 12:41:59 | 2,133 | 13,720 |
| [Production 52516973001](https://github.com/wakairo/NewLang_Compiler/actions/runs/52516973001) | 3/3 | 12:18:52 | 746 | 1,396 |
| 必須2本 | 16/16 | 12:41:59 | 2,133 | 15,116 |

経過はrun作成から最後に終わったjobまで、runner秒は各jobの開始から終了までの和。必須8件はすべて成功で、app ID 15368と各runの実job IDを照合した。範囲を決めた11 workerの原ログはすべて実mainのcheckout、Full、prefix `[]`。両run完了後もGit transportのmainは同じSHAを返した。 [jobとcheckの個票](ci-observation.json)

前回失敗した `p2362_arithmetic_call_diagnostic.integration` は、同じ6構成で実行成功した。 [原ログの抜粋](job-log-excerpts.json)

| 実行構成 | 全CTest成功 | `p2362` の実行位置 | `p2362` の秒数 |
| --- | ---: | ---: | ---: |
| Production f2 | 739/739 | 589/739 | 1.24 |
| GCC | 1,479/1,479 | 1,193/1,479 | 1.00 |
| GCC Release | 1,479/1,479 | 1,193/1,479 | 1.24 |
| Clang | 1,479/1,479 | 1,192/1,479 | 0.88 |
| UBSan u2 | 737/737 | 595/737 | 3.17 |
| ASan a2 | 369/369 | 301/369 | 3.15 |

Production f1も739/739成功。GCCとASan a1はCLI入力台帳3,027件ずつの終了コードと先頭診断を照合した。

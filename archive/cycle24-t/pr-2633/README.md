# 第24回 #2633 の固定PR CI

Draft #2633の修正版はHEAD `6c840898d59357fe05db00e01d89d4c7e33e0808`、基点は実main `50a98a8584d2387f5ae328a54aac56e911d141cd`。合成checkout `b12acdae350a02ce442af2d5cf92f2c90ccdf663` はこの順に両版を親とし、tree `4c03c9d2a75aab3f4fa61f509edbedd1b2279642` は候補HEADと一致した。以下はこの基点と候補の組を対象とする。 [PR #2633](https://github.com/wakairo/NewLang_Compiler/pull/2633) · [Gitオブジェクトとjob個票](ci-observation.json)

| 自然run（初回） | job成功 | UTC完了 | 経過秒 | runner秒 |
| --- | ---: | --- | ---: | ---: |
| [Compiler validation 52502054056](https://github.com/wakairo/NewLang_Compiler/actions/runs/52502054056) | 13/13 | 10:50:17 | 966 | 3,495 |
| [Production 52502054099](https://github.com/wakairo/NewLang_Compiler/actions/runs/52502054099) | 3/3 | 10:37:05 | 174 | 232 |
| 必須2本 | 16/16 | 10:50:17 | 966 | 3,727 |
| [早期 52502054131](https://github.com/wakairo/NewLang_Compiler/actions/runs/52502054131) | 2/2 | 10:38:41 | 270 | 411 |

4行の起点は2026-12-29 10:34:11 UTC。経過はrun作成から最後に終わったjobまで、runner秒は各jobの開始から終了までの和。早期2構成は必須外で、両方とも同じcheckoutで68件成功した。

規則の必須8件はGCC、GCC Release、Clang、UBSan、ASan Heavy、ASan Light A、ASan Light B、Production CHECK + C17/native reference (NO LLVM; PARTIAL)。すべてapp ID 15368の候補HEAD上のcheckを、上の必須runの実job IDで照合した。範囲を決めた11 workerの原ログが同じcheckout、通常PR範囲、prefix `integration`・`p2584`・`unit` を示した。GCCとASan a1はCLI入力台帳3,017件ずつ成功し、S30と公開規範例の回帰も実行された。 [原ログの抜粋](job-log-excerpts.json)

旧stacked HEAD `5de5bcfd79c26eac82a8db1f163ee2c766b2c785` のvalidationは失敗した。原ログのcheckout `81aaf111f2b9255ff1d26d3351229a29011472d9` は `766d7e1f` と旧HEADを親とする。Clang、ASanの4分割、UBSanの2分割が `src/main.c:6431:68` の `missing field 'arithmetic' initializer`（`-Werror,-Wmissing-field-initializers`）で止まり、最初に確認できたエラーはASan a2の10:26:18.8628990 UTC。現行HEADの変更は `src/main.c` の同じ構造体初期化を指定初期化子へ直した1ファイル（追加3行、削除2行）。修正版の同じ7構成が成功した。旧runに付随するPR APIは観測時の新HEADと新基点を返したため、旧版の親と範囲は原ログとGitオブジェクトで確定した。 [初回validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52500022136) · [初回の失敗と修正](initial-failure.json)

# 第25回 #2637 の採用前CI

所有者を含む直和のループ診断を修正したHEADは `4dac60902390753b7f849ae7de9b5469df0d7411`、基点は実main `50d290adcf5f10e3f7ff2edcc987322e85f63063`。実checkout `7987b16afab62d844a17885b80ec93a52d23a250` はその順に両版を親とし、tree `7d7e0994218edb8cb1ee31578cef103c4e50c35b` が候補HEADと一致した。観測時のrun APIのPR配列は空だった。対応PRと基点はmergeの記録、原ログと合成Gitオブジェクトで照合した。 [PR #2637](https://github.com/wakairo/NewLang_Compiler/pull/2637) · [固定オブジェクトと個票](ci-observation.json)

| 自然run（初回） | job成功 | UTC完了 | 経過秒 | runner秒 |
| --- | ---: | --- | ---: | ---: |
| [Compiler validation 52527867615](https://github.com/wakairo/NewLang_Compiler/actions/runs/52527867615) | 13/13 | 13:26:30 | 899 | 4,052 |
| [Production 52527867695](https://github.com/wakairo/NewLang_Compiler/actions/runs/52527867695) | 3/3 | 13:13:47 | 136 | 201 |
| 必須2本 | 16/16 | 13:26:30 | 899 | 4,253 |
| [早期 52527867557](https://github.com/wakairo/NewLang_Compiler/actions/runs/52527867557) | 2/2 | 13:15:15 | 224 | 379 |
| [Track T候補 52527867551](https://github.com/wakairo/NewLang_Compiler/actions/runs/52527867551) | 6/6 | 13:31:24 | 1,193 | 3,264 |

2026-12-29 13:11:31 UTCに作成。経過は作成から最後に終了したjobまで、runner秒は各jobの開始から終了までの和。必須8件はapp ID 15368のcheckを同一HEADの実job IDで照合した。範囲を決めた11 workerの原ログは同じcheckout、通常PR範囲、prefix `[p2557]`。早期2構成とTrack T候補6構成も同じ合成checkout。Track T候補は15分を293秒超えた。 [原ログの抜粋](job-log-excerpts.json)

`p2557_owner_continue.integration` はGCC、UBSan u2、ASan a4で実行成功。追加の3入力はCHECKと名前付きC17出力で終了3と `P14-LOOP-PRECISION` を要求し、既存出力の保全も検査する。GCCとASan a1のCLI台帳は各3,030件が成功した。 [公開テスト](https://github.com/wakairo/NewLang_Compiler/blob/4dac60902390753b7f849ae7de9b5469df0d7411/tests/p2557/owner_continue.py)

# 第24回 #2635 の統合PR CI

統合候補の固定HEADは `811c653588aafdac55ec95f7a3484b0eac5d5d62`、基点は実main `50a98a8584d2387f5ae328a54aac56e911d141cd`。合成checkout `f39a3083b475e48a2a233ccc71190c2d24120df7` はこの順に両版を親とし、tree `fcfb10e781c0637e0b46165a1b7e89e3ca9a7d31` は候補HEADと一致した。 [PR #2635](https://github.com/wakairo/NewLang_Compiler/pull/2635) · [固定Gitオブジェクトとjob個票](ci-observation.json)

## 固定候補

| 自然run（初回） | job成功 | UTC完了 | 経過秒 | runner秒 |
| --- | ---: | --- | ---: | ---: |
| [Compiler validation 52508785111](https://github.com/wakairo/NewLang_Compiler/actions/runs/52508785111) | 13/13 | 11:31:24 | 957 | 4,068 |
| [Production 52508785112](https://github.com/wakairo/NewLang_Compiler/actions/runs/52508785112) | 3/3 | 11:17:39 | 132 | 205 |
| 必須2本 | 16/16 | 11:31:24 | 957 | 4,273 |
| [早期 52508785123](https://github.com/wakairo/NewLang_Compiler/actions/runs/52508785123) | 2/2 | 11:19:05 | 218 | 367 |

起点は2026-12-29 11:15:27 UTC。経過はrun作成から最後に終わったjobまで、runner秒は各jobの開始から終了までの和。必須チェック8件の成功をapp ID 15368と実job IDで照合した。範囲を決めた11 workerの原ログは同じ合成checkout、通常PR範囲、prefix `integration`・`p2557`・`p2584`・`p2596`・`unit`。GCC、ASan a1、UBSan u1の3構成で `p2557_places.integration` は成功し、GCCとASan a1はCLI入力台帳3,027件ずつ成功した。 [原ログの抜粋](job-log-excerpts.json)

早期2構成は必須外で、同じcheckoutで各68件成功。必須外のTrack T候補runは11:32:14 UTC時点で5件成功・Trial ASan実行中だった。 [Track T候補 52508785116](https://github.com/wakairo/NewLang_Compiler/actions/runs/52508785116)

## 初回と整形修正版

- 初回 `5e6eeef3` の実checkout `4e81200d` は基点 `50a98a85` と初回HEADを親に持つ。Clangは固定clang-format 23.1.3で `src/control.c`、`src/copy_body_internal.h`、`src/semantic_check.c` の整形違反を検出。最初の違反は11:00:48.4377622 UTCの `src/control.c:1100:56`。同じrunのGCC、ASan a1、UBSan u1では下記の旧期待値が原因で各1登録が失敗した。validationの実13ジョブは5成功・8失敗で、うち4件は集約。 [初回validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52506106761)
- 整形修正版 `f2fbf935` の実checkout `a960fd03` でClangの整形チェックとCTestが成功した。GCC、ASan a1、UBSan u1は `p2557_places.integration` のみ失敗。3構成とも原ログは `carry_rebuilt_owner: 0:`、`81 programs run, 49 refused, 1 failures`。validationの実13ジョブは6成功・7失敗で、うち4件は集約。Productionは実3/3成功。 [整形修正版validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52506889077) · [整形修正版Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/52506889276) · [二つの旧HEADの原ログとメタデータ](prior-heads.json)
- 台帳修正で `tests/p2557/places.py` の `carry_rebuilt_owner` を `WRONG` から `RIGHT` へ移した。旧台帳はCHECKの終了3と `P14-LOOP-CARRY` を要求し、修正後はC17生成、`-std=c17 -Wall -Wextra -Werror` でのコンパイル、生成実行ファイルの終了0を確認する。元入力のUTF-8は731 bytesで両版同じSHA-256。該当項目を除いたハーネスのASTも同一だった。 [台帳修正コミット](https://github.com/wakairo/NewLang_Compiler/commit/811c653588aafdac55ec95f7a3484b0eac5d5d62)

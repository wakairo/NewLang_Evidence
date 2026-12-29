# 第25回 #2638 期待値修正後の固定Full

先行候補で見つかった診断期待値を修正したHEADは `ace7637467a38f48fc140425307bb3d35ca711cb`、基点は `34a0c9efbb37f42fcb3c612f00dcac343d179876`。合成checkout `b7df4e60a69214bc97d7030d223d8b864348a604` はこの順に両版を親とし、tree `8021bcf0316e9b8bdb43508a29f555e24e5536a5` は修正版と一致した。`ci-full` ラベルを保持したまま同期し、2026-12-29 14:49:38 UTCに両必須runが作成された。先行版との差は `tests/p1968/run.py`、`tests/p2524/run.py`、開発運用文書の3ファイル。 [PR #2638](https://github.com/wakairo/NewLang_Compiler/pull/2638) · [先行版のFull失敗](https://github.com/wakairo/NewLang_Evidence/tree/2286e962e3bdf37791c50735a5b6dad3051ab89d/archive/cycle25-t/pr-2638)

| 同期後の自然run（初回） | job成功 | UTC完了 | 経過秒 | runner秒 |
| --- | ---: | --- | ---: | ---: |
| [Compiler validation 52545324043](https://github.com/wakairo/NewLang_Compiler/actions/runs/52545324043) | 13/13 | 15:25:11 | 2,133 | 15,376 |
| [Production 52545324042](https://github.com/wakairo/NewLang_Compiler/actions/runs/52545324042) | 3/3 | 15:04:50 | 912 | 1,428 |
| 必須2本 | 16/16 | 15:25:11 | 2,133 | 16,804 |
| [早期 52545324032](https://github.com/wakairo/NewLang_Compiler/actions/runs/52545324032) | 2/2 | 14:57:20 | 462 | 448 |

経過はrun作成から最終jobまで、runner秒は各job開始から終了までの和。必須8件はapp ID 15368と固定runの実job IDで照合し、すべて初回成功。11 workerの原ログの実checkoutはすべて `b7df4e60`、Full、prefix `[]`。必須外の早期2構成も同じcheckoutで各68件成功した。 [jobとcheckの個票](ci-observation.json)

先行版で失敗した `p1968_guarded_narrowing_span.integration` と `p2524_checked_calls.integration` は同じ6構成で実行成功。手元で時間切れだった `p1654_native_scope.unit` と `p1738_guarded_scoped_helper_native.integration`、および `p2362_arithmetic_call_diagnostic.integration` と `p2584` のspelling／more findingsも各6構成で実行成功した。手元で時間切れだった2件の自然Fullでの実行時間は、GCC Releaseが12.62秒と54.16秒、Production f2が12.14秒と52.13秒。GCCとASan a1のCLI台帳は各3,030件成功。 [全構成の原ログ](job-log-excerpts.json)

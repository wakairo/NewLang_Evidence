# 第23回 最終mainのFull

#2630は2026-12-29 07:14:49 UTCに実main `a7d6f11abb83f458a0806242932b3217d4a47478` へ採用された。第一親は `7386181f97cbb252187685ee1fa3cb4c44f7aae8`、第二親は `94e8be91308d6ed5e53081be3d53783b27ec96e5`。mainと候補のtreeは `a8bbd7effde4d5082b8dd3b602319426a3ecf2b0` で一致し、GitHubのファイル比較は差分0件。Git transportの `refs/heads/main` も同じSHAを返した。 [#2630](https://github.com/wakairo/NewLang_Compiler/pull/2630) · [Gitオブジェクトと参照の記録](provenance.json)

起動は07:14:51 UTCの実mainへのpush。先行する7386181fのFull、94e8be91の通常PRと試行、旧再開の履歴は別の固定資料に保存している。 [先行mainとPRの独立証拠](https://github.com/wakairo/NewLang_Evidence/tree/2b3c204961ec0ad8b4b8aad97cad6e4cde5596f2/archive/cycle23-t/post-2629-ci)

## 実行結果

mainのrulesetで確認した必須8名に対し、指定2 runのcheck-runをjob ID・GitHub App ID・HEADで照合した。必須8/8・実ジョブ16/16がattempt 1で成功。範囲を決めた11 workerは、原ログで全て実main `a7d6f11abb83f458a0806242932b3217d4a47478` のcheckout、scope `Full`、prefix空を確認した。 [check-runとjobの個票](ci-observation.json) · [checkout・scope・試験の原ログ](job-log-excerpts.json)

| Workflow | 実ジョブ | 作成から最終job完了 | runner秒の和 |
| --- | ---: | ---: | ---: |
| [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52471095219) | 13/13成功 | 2,119秒 | 14,215 |
| [Compiler frontend/C17 reference](https://github.com/wakairo/NewLang_Compiler/actions/runs/52471095211) | 3/3成功 | 782秒 | 1,306 |

両workflowの作成時刻から最終job完了の07:50:10 UTCまでは **35分19秒**、runner秒の和は **15,521秒**。GCCとASan a1で入力台帳の終了コード・先頭診断を各3,017件照合してすべて成功した。GCC・GCC Release・Clangは各1,477件、Productionの2分割は各738件が成功した。

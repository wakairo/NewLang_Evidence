# 第25回 #2640 Domain終端の初回通常PR

固定HEAD `841b10e5b7584801b1c3a9559f469939a4d1e5c6` は、独立審査版 `b9575be3a15a33a664e8d3190246cafc4bed8dac` と実main `10eea5501a918dfee4b5abd6d59a51be20220d4e` を親に持つ。独立審査版とtree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e` が一致し、ファイル差分は0件。PRの合成ref `d59297393bfeb2299f430db3bc3a8da1531d7323` と、初回11実行枠の実checkout `e053fd0bb6ea4c939f51fbe89f2f19f399a1dd24` の親順とtreeが一致した。 [PR #2640](https://github.com/wakairo/NewLang_Compiler/pull/2640) · [独立審査](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8203863375)

| 初回openedの自然run | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | --- | ---: | ---: |
| [Compiler validation 52640984652](https://github.com/wakairo/NewLang_Compiler/actions/runs/52640984652) | 13/13成功 | 00:10:20 | 907 | 3,734 |
| [Production 52640984630](https://github.com/wakairo/NewLang_Compiler/actions/runs/52640984630) | 3/3成功 | 00:06:55 | 702 | 186 |
| 必須2本 | 16/16成功 | 00:10:20 | 907 | 3,920 |
| [早期 52640984666](https://github.com/wakairo/NewLang_Compiler/actions/runs/52640984666) | 2/2成功 | 23:59:41 | 268 | 400 |

2026-12-29 23:55:13 UTCに作成された。経過は作成から最終job完了まで、runner秒は各job開始から終了までの和。必須8件はapp ID 15368の同HEADのcheckとjob IDで一致した。11実行枠の原ログは通常PR範囲・prefix `[p2557]`。必須外の早期2枠も実checkoutは同じ `e053fd0b`。 [jobとcheckの個票](ci-observation.json)

保持と所有者ループはGCC・UBSan u1・ASan a1、所有者結果はGCC・UBSan u2・ASan a2で実行成功した。GCCとASan a1のCLI台帳は各3,041件成功。 `ci-full` ラベルは23:55:19 UTCに付与し、23:55:38に同HEADで再開した。 [実行行の原ログ](job-log-excerpts.json)

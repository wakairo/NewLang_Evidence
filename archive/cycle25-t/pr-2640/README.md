# 第25回 #2640 Domain終端の再開Full

固定HEAD `841b10e5b7584801b1c3a9559f469939a4d1e5c6` は独立審査版 `b9575be3a15a33a664e8d3190246cafc4bed8dac` と実main基点 `10eea5501a918dfee4b5abd6d59a51be20220d4e` を親に持つ。独立審査版とtree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e` が一致し、ファイル差分は0件。 `ci-full` は2026-12-29 23:55:19 UTCに付与し、23:55:38 UTCに同じHEADで再開した。 [PR #2640](https://github.com/wakairo/NewLang_Compiler/pull/2640) · [独立審査](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8203863375)

| 再開後の自然run（初回） | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | --- | ---: | ---: |
| [Compiler validation 52641053716](https://github.com/wakairo/NewLang_Compiler/actions/runs/52641053716) | 13/13成功 | 00:37:16 | 2,496 | 13,657 |
| [Production 52641053735](https://github.com/wakairo/NewLang_Compiler/actions/runs/52641053735) | 3/3成功 | 00:12:28 | 1,008 | 1,415 |
| 必須2本 | 16/16成功 | 00:37:16 | 2,496 | 15,072 |
| [早期 52641053706](https://github.com/wakairo/NewLang_Compiler/actions/runs/52641053706) | 2/2成功 | 00:06:47 | 667 | 353 |

起点は2026-12-29 23:55:40 UTC。経過はrun作成から最終job完了まで、runner秒は各job開始から完了までの和。00:37:45 UTCに、厳格mainルールの必須8件についてapp ID 15368の最新checkと同HEADの実job IDが一致した。11実行枠の原ログは実checkout `e053fd0bb6ea4c939f51fbe89f2f19f399a1dd24`、Full、prefix `[]`。実checkoutとAPI合成ref `d59297393bfeb2299f430db3bc3a8da1531d7323` は親順 `10eea550`・`841b10e5` とtreeが一致した。必須外の早期2枠も実checkoutは同じ `e053fd0b`。 [jobとcheckの個票](ci-observation.json) · [採用前の最新check](latest-required-gate.json)

保持と所有者ループはGCC・GCC Release・Clang・UBSan u1・ASan a3・Production f1で実行成功。所有者結果はGCC・GCC Release・Clang・UBSan u2・ASan a1・Production f2で実行成功した。診断回帰 `p1968` と `p2524` も各6構成で実行成功。CLI台帳はGCCとASan a1の各3,041件、Productionはf1の739件とf2の740件が成功した。 [実行行の原ログ](job-log-excerpts.json)

初回openedは通常PR範囲・prefix `[p2557]`、必須8/8・実16/16で907秒、3,920 runner秒。独立審査版での先行手動Fullは実16/16で2,222秒、14,965 runner秒。 [初回通常PRの証拠](https://github.com/wakairo/NewLang_Evidence/tree/6c155c53464fb341107c39c2080664b94bedf7a2/archive/cycle25-t/pr-2640-opened) · [先行手動Fullの証拠](https://github.com/wakairo/NewLang_Evidence/tree/e2562e3cc72a09aefaf286425c62d056c93d3db7/archive/cycle25-t/manual-b9575b)

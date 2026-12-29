# 第24回 #2631 採用後のmain Full

#2631は2026-12-29 10:33:32 UTCに実main `50a98a8584d2387f5ae328a54aac56e911d141cd` に採用された。第一親は `a7d6f11abb83f458a0806242932b3217d4a47478`、第二親は固定PRの `766d7e1fa10af1ad7696799b21e4b7d1eb258518`。tree `033c0c30d60080b50f009dcec0c4e5c2cfafc237` は候補と一致し、GitHubのファイル比較は差分0件。Git transportの `refs/heads/main` も同じSHAを返した。 [#2631](https://github.com/wakairo/NewLang_Compiler/pull/2631) · [Gitオブジェクトと参照の照合](provenance.json)

Fullの起動は10:33:35 UTCの実mainへのpush。固定PRの通常PR範囲、早期検査、初回CLI期待値の履歴は、先に保存・復元照合したPRの資料に記録した。 [固定PRの証拠](https://github.com/wakairo/NewLang_Evidence/tree/3394d917958e2268bbb49958aa98325645cc9050/archive/cycle24-t/pr-2631)

| 自然push run（初回） | job成功 | UTC完了 | 経過秒 | runner秒 |
| --- | ---: | --- | ---: | ---: |
| [Compiler validation 52501953502](https://github.com/wakairo/NewLang_Compiler/actions/runs/52501953502) | 13/13 | 11:07:30 | 2,035 | 13,938 |
| [Production 52501953528](https://github.com/wakairo/NewLang_Compiler/actions/runs/52501953528) | 3/3 | 10:44:34 | 659 | 1,082 |
| 必須2本 | 16/16 | 11:07:30 | 2,035 | 15,020 |

経過はrun作成から最後に終わったjobまで、runner秒は各jobの開始から終了までの和。mainの規則にある必須8件（GCC、GCC Release、Clang、UBSan、ASan Heavy、ASan Light A、ASan Light B、Production CHECK + C17/native reference (NO LLVM; PARTIAL)）はすべて実main上で成功し、app ID 15368と各runの実job IDを照合した。範囲を決めた11 workerの原ログは、すべて実mainのcheckout、Full、prefix `[]`。 [jobとcheckの個票](ci-observation.json) · [原ログの抜粋](job-log-excerpts.json)

GCC、GCC Release、Clangの各1,478件、UBSanの2分割で各736件、ASanの4分割で369・369・369・368件、Productionの2分割で738・739件のCTestが成功した。GCCとASan a1はCLI入力台帳3,017件ずつが成功した。S30回帰と公開規範例回帰はGCC・GCC Release、およびProductionの対応分割の実行行を確認した。

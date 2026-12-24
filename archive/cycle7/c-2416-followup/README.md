# #2416 E1b・E4bの公開対照

[Rの追加調査](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8015496604) に掲載された2ソースと変更指示から7ファイルを復元し、報告のSHA-256と全件一致した。`S1v-same-size-different-type.nl` はCが追加した `u32`／`i32` の2束縛対照。元の独立15件は専用環境のFIRSTを維持する。Rの公開対照は原因の絞り込み後に作られた。 [Cの受領](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8017383276)

| 候補 | E1b の S1x と同サイズ別型補助対照 | E4b の S2x | 実行到達した対照 |
| --- | --- | --- | ---: |
| 実main `8b52bf68` と同treeの `9a483d43` | CHECK 0、C17 exit 4、既存出力保全 | CHECK 3 `SUM-BORROWED-MATCH-PROFILE` | 5形、80実行 |
| E4b の私有候補 `cef6d5b7` | 同じ停止位置 | CHECK 0、C17と実行が成功 | 6形、96実行 |
| 両修復の私有候補 `72a004b4` | CHECK 0、C17と実行が成功 | CHECK 0、C17と実行が成功 | 8形、128実行 |

通常出力と名前付き出力を照合し、strict C17をGCC 14.2とClang 23のO0/O2で実行した。実確保のサイズと実解放の順番を、全成功、各回だけの失敗、全失敗で観測した。`measure.py` と既存 `tests/p2429/trace.c` にサイズ計測を足した `trace-with-sizes.c` が検査器。実行したバイナリのSHA-256と、ソースごとの出力および診断をJSONに保持する。 [残件のP RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2468#issuecomment-8017385431)

修復の固定HEADは `72a004b4eddba18a4d42a38ae726e4489d070d25`、tree `06df061226022df7b36ff8b3bebbe0dc88e089bb`。C実行のバイナリSHA-256は `1aa784c6fb59ebcc9dcddfebb099470814ee0a7177cbf37c10538bf2218bb11d`。共通のcore `Option<OneBacking>` と個々の試行の対象型・layoutをそれぞれ照合する修復と、元のDomainを借用する名前付きpayloadをまとめた。モデル切替え時点では、公開前全件、固定原本15例の独立再測定、独立レビュー・必須CI・採用が残っていた。

## 通常モデルでの再開と公開

2026-12-24 02:38:22–03:07:37 UTCに同じ固定バイナリの全1,710登録が成功（1,754.41秒）。前の中断生ログを別に保全した。GCC/Clangのnative328観測、Clang計装frontend、追跡2,401、整形も照合した。CはGitHubから取得した完走生ログのSHA-256 `ad73befe85aaf19158aadf924b0ae7e8d5e2871827e207ad9bf5423cee82de3d` がPの記録と一致することを確認した。 [Pの完走証拠](https://github.com/wakairo/NewLang_Evidence/tree/30117badfdc6a6a64717d03f2f5bf36ad252eceb/cycle7/track-p/2468-remaining) · [Draft #2472](https://github.com/wakairo/NewLang_Compiler/pull/2472)

同じ固定SHAで原本15例を独立Rに依頼し、対象型と借用payloadの証拠を独立Fに依頼した。 [R RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8018600208) · [F RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018596562)

独立Rの固定15例は、正例10/10、同値対5/5、目的診断5/5、誤受理0/5。E1b/E4bは両方ともnativeに到達し、FIRSTと補足の全8経路で実値と解放順が対の相手に一致した。Rは基線 `8b52bf68` のtree同一性を確認し、前回測定 `9a483d43` の8/10・3/5を引用した。公開縮小対照の補足失敗条件の期待表の訂正は、固定原本15例の測定と区別してR報告に保全された。 [Rの独立結果](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8018669262) · [Cの受領](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8018698963)

独立Fは25入力を確認し、受理14入力をGCC・Clangのstrict C17 O0/O2で184回実行した。確保試行ごとのlayoutと同じ発行元の両腕、名前付き参照のpayload occurrence・親貸出・退出・元のDomainとbackingの対応を確認した。目的診断と出力保全も確認した。別関数への名前付きref移送、未消費の複数確保結果、既知Empty等の停止はFの記録に残した。 [Fの報告](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018977337) · [Fの証拠](https://github.com/wakairo/NewLang_Evidence/tree/2b73927454c022676881e942634cd6922820906f/f2467)

通常PRの必須8件・全16ジョブが成功（511秒、2,061 runner秒）。#2472は2026-12-24 03:26:36 UTCに `main` の `3205cd0e5c180273a7614c861b1bb5b40b6b82e8` に採用された。親は `8b52bf68245183f78925d92160229515ab632514` と `72a004b4eddba18a4d42a38ae726e4489d070d25`。tree `06df061226022df7b36ff8b3bebbe0dc88e089bb` は検証済み候補と一致する。 [Cの採用裁定](https://github.com/wakairo/NewLang_Compiler/pull/2472#issuecomment-8019031506) · [TのPR測定](https://github.com/wakairo/NewLang_Evidence/blob/0293a4c0a784cc1bc161f95fb34cd5c45cfe759b/archive/ci-2453/pr2472-72a004b4-attempt1.json) · [実main Full](https://github.com/wakairo/NewLang_Compiler/actions/runs/51500397361)

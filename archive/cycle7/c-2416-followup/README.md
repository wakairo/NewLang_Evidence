# #2416 E1b・E4bの公開対照

[Rの追加調査](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8015496604) に掲載された2ソースと変更指示から7ファイルを復元し、報告のSHA-256と全件一致した。`S1v-same-size-different-type.nl` はCが追加した `u32`／`i32` の2束縛対照。元の独立15件は専用環境のFIRSTを維持する。Rの公開対照は原因の絞り込み後に作られた。 [Cの受領](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8017383276)

| 候補 | E1b の S1x と同サイズ別型補助対照 | E4b の S2x | 実行到達した対照 |
| --- | --- | --- | ---: |
| 実main `8b52bf68` と同treeの `9a483d43` | CHECK 0、C17 exit 4、既存出力保全 | CHECK 3 `SUM-BORROWED-MATCH-PROFILE` | 5形、80実行 |
| E4b の私有候補 `cef6d5b7` | 同じ停止位置 | CHECK 0、C17と実行が成功 | 6形、96実行 |
| 両修復の私有候補 `72a004b4` | CHECK 0、C17と実行が成功 | CHECK 0、C17と実行が成功 | 8形、128実行 |

通常出力と名前付き出力を照合し、strict C17をGCC 14.2とClang 23のO0/O2で実行した。実確保のサイズと実解放の順番を、全成功、各回だけの失敗、全失敗で観測した。`measure.py` と既存 `tests/p2429/trace.c` にサイズ計測を足した `trace-with-sizes.c` が検査器。実行したバイナリのSHA-256と、ソースごとの出力および診断をJSONに保持する。 [残件のP RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2468#issuecomment-8017385431)

修復の固定HEADは `72a004b4eddba18a4d42a38ae726e4489d070d25`、tree `06df061226022df7b36ff8b3bebbe0dc88e089bb`。C実行のバイナリSHA-256は `1aa784c6fb59ebcc9dcddfebb099470814ee0a7177cbf37c10538bf2218bb11d`。共通のcore `Option<OneBacking>` と個々の試行の対象型・layoutをそれぞれ照合する修復と、元のDomainを借用する名前付きpayloadをまとめた。公開前全件、固定原本15例の独立再測定、必要な独立レビュー・必須CI・採用は続きの作業。

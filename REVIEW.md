# 第29回 Track F #2270 最終HEADでの追試

**合流後の許可根拠は固定対照で再確認。公開前認証は固定4行のうち3行で省略を検出し、合流後の結果だけ保留。** 今回の実測は #2650 固定最終HEAD `17039ebb6c7d59b8919886713a9f2e3962786353`（tree `4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c`）。判定の比較元と既報は固定実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb`（tree `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2`）。 [固定判定条件](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8215837303) · [前回F報告](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8216185969) · [#2650採否](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8216460301)

## 合流後の実許可

左右とも実package 3/backing 1の対照で、両worldの `owner_choice_frame` と、選択・再実行から `binding_use` までを再観測。混在Returnの早期側は正常側の代表7/2を保持したまま、元3/1を `binding_use` で許可し、 `owner_entry` ではroot 12/incarnation 15/backing 1を照合。通常側は実7/2からroot 14/incarnation 17/backing 2。真正別腕と独立履歴への持込みの拒否も再現した。旧実mainの観測40行・省略48行・許可対応表と一致。 [許可表](results/authorization.tsv) · [先行比較](results/previous-comparison.txt)

## 公開前認証

| 固定行 | 最終HEADの試験専用対照 |
| --- | --- |
| 通常の結果 | `relay` のBODY commitなしで、CHECKとC17が3/`P3-INTERNAL`。 |
| 実world付き結果 | `grant_result` のentry sealなしで、通常CHECK 7/7は0、C17 7/7は1/`V0-C-EVIDENCE`。 |
| 早期退出 | `h06`／`h17`、所有腕からの早期退出対照2本で、unionを維持して射影記録だけを欠くと通常CHECKは4/4で0、C17は4/4で4/`V1-BACKEND-UNSUPPORTED`。通常版ではC17が認証済み所有MATCHからループに戻る経路を観測。退出投影で消えたplaceの証拠を無効にする別対照では、4本とも両入口3/`CUSTODY-MATCH-CONTINUATION`。 |
| 合流後の結果 | 選択記録の省略8例・反対腕番号を渡す4例は両入口0、生成Cも同一。公開前検出は保留。 |

`closed_dropped` はh06系でContinue、h17系でContinueとBreakを観測。h06のVacant Returnは新しい元ownerを持たない。早期Returnの射影は生成側で同じ記録を必要とすることを確認した。試験専用変種と通常ビルドを分離し、拒否時の名前付き出力の保全を確認した。 [到達表](results/observations.tsv) · [省略表](results/omissions.tsv)

F専用CloudでGCC 14.2、CMake 3.31.10、Release frontend-only。通常版と読取り版の診断・生成Cは一致。#2270先行18本・追加6本の旧対照を再実行し、厳格C17 O0/O2の通常、ASan＋UBSanはそれぞれ54/54と36/36。競合拒否の既報と旧 #2201 の固定12件 `NOT_RUN` は維持。LLVM、全CTest、指定外の条件は未確認。 [原ログ](results/raw-logs.tar.gz) · [復元手順](REPLAY.md)

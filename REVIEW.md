# 第25回 · Track F の独立Cloud再実行

[再起動条件](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8191198438) · [所有権の審査範囲](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8189419364) · [Domain終端の審査範囲](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8189716566)

| 対象 | 固定head | tree | 判定 |
|---|---|---|---|
| 所有権統合 | `5bca166c4cddc64d53c780bc1cdaad7722109ae0` | `a59fcd11878d13bbe503890a15dd67ce988b3f01` | **採用可** |
| Domain終端 | `b9575be3a15a33a664e8d3190246cafc4bed8dac` | `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e` | **採用可** |

所有権統合の実main基点 `34a0c9efbb37f42fcb3c612f00dcac343d179876`、所有権差分の比較元 `ace7637467a38f48fc140425307bb3d35ca711cb`。Domain終端の比較元は所有権統合の固定head。FのCloudターミナルで実装側と別の作業領域を使い、二つの完全SHAを独立のdetached worktreeへ取得し、ツリーを照合して別々にビルドした。Linux x86-64、GCC 14.2.0、CMake 3.31.10、Release frontend-only。外部ランナーのログは元のオラクルの照合に用い、ここで数えた実行はFがCloud端末で起動したもの。

## 所有権統合

Pank Minus 0.7＋errataの §§13.5c、18.1a–c、26.26a、27.3、27.5–9、28.9。規範の固定ファイルは実main基点と同一。旧置換値を実ownerとともに返し、退出の責務を引き継ぐ方針を維持。

- 恒久例の仕様原本 `letter_case.pank` と具象化した `exact-native.nl`、`corresponding.nl` をCHECK、名前付きC17、実行で照合した。二つの置換、write loan、実旧値と両variantの終了が通った。終了順を逆にした対照の通常列は `A1:40 A2:40 F2 F1`、失敗は `N1:40` と `A1:40 N2:40 F1`。C17は実呼出しごとに関数本体を生成し、保持している旧値の解放省略とRetryの解放省略を `P5-SCOPE-OBLIGATION` で拒否した。監査ではこのHolding終端に `takes another owner or link` が残り、実本体を使った。 [独立定義の置換](https://github.com/wakairo/NewLang_Compiler/blob/5bca166c4cddc64d53c780bc1cdaad7722109ae0/src/semantic_check.c#L22633)
- 二つのrootを、同じ実ptr・Allocation・LifetimeDomainを持つfieldに戻す3周のContinueで運び、BreakとReturnを各々検査した。実値17／23、通常 `A1:1 A2:1 F2 F1`、初回失敗 `N1:1`、第2失敗 `A1:1 N2:1 F1`。元Allocationだけの交換、別Domainによる読取り、貸出しの持出し、第2確保失敗／Return時の解放漏れを各目的診断で拒否した。閉じたwriteは次周のrootから13を読み、旧7があれば安全になる足し算は `INTEGER-ARITHMETIC-PRECISION` で拒否した。凍結時の予想は具体的なoverflow診断だったが、機械が保持した範囲は [7,255] までで、拒否の入力点と安全性は一致した。恒久対照では既知Heldの無変更移転、同じ型の非同一ownerの入替え、Copy積・複数slotも検証した。 [fieldの対応](https://github.com/wakairo/NewLang_Compiler/blob/5bca166c4cddc64d53c780bc1cdaad7722109ae0/src/control.c#L1200)
- 型付き `HeapArray<byte>` は、同じ長さ3と異なる長さ3／5の別領域を同時に確保し、直接と二段中継で同じ確保・解放列を確認した。独自対照では別領域の byte 41／67 を検査し、移転済みの再利用と終了漏れを拒否した。公開observerを別オブジェクトに組み込み、通常CHECKと切り離して定義試行を観測した。二段relayと現在長で守る `check_route` は `told`。長さの実値をassertで追加しない対照では、旧長を使う添字は元の配列を返す場合でも試行が `SPAN-ELEMENT-BOUNDS` で本体を要求し、通常CHECK／C17は元領域の同一性を確認して受理した。長さ1の新領域なら通常も同じ診断で拒否した。試行を通った定義数を実行時の要約使用数とは扱わない。
- 30本で17受理・13拒否。通常GCC厳格C17 O0/O2は108/108、ASan＋UBSanも108/108。13拒否は、既存出力の内容・inode・更新時刻、未作成先の不生成を確認した。

## Domain終端

§§14.5–6、18.1a、26.1・26.11、27.9。既知directのunit終端に渡す単一の具体直和で、EmptyにはDomainを作らず、Readyでは実payloadと実Domainを対応させて本体・各退出を検査する。

- `sealed-carry` の空腕、`permit-returns` のEndRoot後、別Domainを先に閉じるFの再構成をCHECK、名前付きC17、通常／失敗時のnativeで確認した。後二例は `A1:1 F1` と `N1:1`、空腕の独立例は無確保。生成C17には実variantごとの専門化と両腕の `return;` がある。別Domainを閉じても残っているrootは後から元のDomainで破棄・解放した。逆順とlive rootは `P3-GOVERNED-ROOTS-LIVE`、live loanは `P3-REF-CONFLICT`、実呼出しから選ばれない腕の終了漏れは `P5-SCOPE-OBLIGATION`。 [実payloadと退出](https://github.com/wakairo/NewLang_Compiler/blob/b9575be3a15a33a664e8d3190246cafc4bed8dac/src/semantic_check.c#L1645)
- 旧Holdingの元Allocation・元Domainの不一致は `P193-CALL-BACKING`／`P193-CALL-DOMAIN`、複数引数・非unitは `P8-SIGNATURE-PRECISION` のまま。比較元の10拒否を両入口で実測し、選択された新形は旧版が先に署名で止まり、候補が実root・loanの検査まで進むことを区別した。
- 11本で3受理・8拒否。通常GCC厳格C17 O0/O2は10/10、ASan＋UBSanも10/10。候補の8拒否と比較元の10拒否で既存・未作成の出力保全を確認した。

両版で `p2557_holding`、`p2557_owner_continue`、`p2596_owner_result`、`p2596_audit`、`p2596_told` の試験ドライバーが通った。Clang／LLVMバックエンド／全CTest／リモートCIは再実行していない。採用可の対象は各指定の選択範囲とこのbuild構成。一般の別owner循環、公開分割コンパイルの無本体保証、未選択署名の一般化は対象外。定期監視は停止。

最初の入力固定 `e92a8d25605bad0a278841260c98b8f080acba36`。初回runnerは公開 `double-relay` のトレース列の取り込みに失敗し、誤った5要素オラクルで6回を不一致と記録した。実出力と公開原ログはともに3要素だったため、オラクルを直し同一入力を再実行した。初回の結果も保全。後続対照の固定は `c8fa806afb4be29a4394c496aebe3e44ea8e3e66`、`dcc96b9702fa0599fccebd5f5b5fa6996d1a7005`、`0a02aae6caa8265c23d4aaedd03127a16cd7b032`。

# 第27回 Track F #2557の独立審査

独立Cloudで固定SHA・tree・親を照合し、GCC 14.2.0／CMake 3.31.10、Release frontend-onlyで別々にビルドした。対象の4差分で現行規範の本文の変更はない。適用範囲は §§3.2a、13.5c、14.5–6、16.3.7、18.1a・c、26.7、26.12–13、27.9。 [第1のC RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210066891) · [追加C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210310313) · [固定規範](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md)

| 差分 | 親 → 候補のCHECK／名前付きC17受理数 | 候補の厳格C17 O0/O2 | 候補のASan＋UBSan | 判定 |
| --- | --- | --- | --- | --- |
| dfcf765 同時保持と置換 | 1/16 → 9/16 | 98/98 | 98/98 | 採用可 |
| 71cd44c 旧値取出し | 0/7 → 4/7 | 22/22 | 22/22 | 採用可 |
| 814708be 直接MATCH | 1/9 → 6/9 | 28/28 | 28/28 | 通常腕と全腕Returnの範囲で採用可。混在退出は保留 |
| 27ca85af 非実行Held | 0/7 → 3/7 | 12/12 | 12/12 | 採用可 |

- **dfcf765**。原本10、15のptr側、Mの二結果の置換が両入口と実行で通った。独立の1–3個同時保持で各成功・失敗の全組合せを確認した。外側の実typed rootをread loanしたまま三つを保持する対照では値217が前後で一致した。三つのうち二つ目を三つ目で置換すると、成功時に旧2、新3、残る1の順に解放し、各結果の実値67、113、29が一致した。全成功 `A1:2 A2:2 A3:2 F2 F3 F1`。元の違う実Allocation／Domainは `P193-CALL-BACKING`／`P193-CALL-DOMAIN`、別名義型は `P3-TYPE-MISMATCH`、残責務と再使用は `P5-SCOPE-OBLIGATION`／`P3-USE-AFTER-CONSUME`。今回の確保の元だけを比較から投影し、外側のentryと両結果を照合することを固定コードで確認した。 [確保の比較](https://github.com/wakairo/NewLang_Compiler/blob/dfcf765875000346950dad134c30d3ecf0426c5f/src/semantic_check.c#L18726) · [全体置換の入口](https://github.com/wakairo/NewLang_Compiler/blob/dfcf765875000346950dad134c30d3ecf0426c5f/src/semantic_check.c#L3213)
- **71cd44c**。原本06とMの取出しが成功した。独立対照では空の保管先、二つの占有先、末尾と明示Returnを比較した。各取出しの時点で保管先が空になり、実旧値81、29は元の領域のまま逆順に一度ずつ終了した。通常 `A1:2 A2:2 F2 F1`、確保失敗 `N1:2` または `A1:2 N2:2 F1`。置換してから無関係な結果を返す定義と、置換しないで空を返す定義は `CUSTODY-REPLACE-DEFINITION`。旧値の二重使用は `P3-USE-AFTER-CONSUME`。 [単一replaceと結果の定義検査](https://github.com/wakairo/NewLang_Compiler/blob/71cd44c94becae2d8d181b2760cb8d7b6cc636f5/src/semantic_check.c#L22925)
- **814708be**。原本09の直接MATCH派生とM対照が親の `P9-MATCH-PRECISION` から受理になった。元grantを直接分解し、実tagごとに処理する正常腕と全腕Returnの実行を確認した。別に保留した元29と処理対象101、確保成否の全4通りを照合した。owner全体またはbackingを残す腕は `P5-SCOPE-OBLIGATION`。片腕だけReturnする独立対照は、事前の受理予測に反して両入口 `CUSTODY-MATCH-CONTINUATION`。コードにも正常腕が一つの時の明示的な精度拒否がある。 [到達腕と実ownerの照合](https://github.com/wakairo/NewLang_Compiler/blob/814708be91fd515ece890a2a943313bf0f3f2136/src/semantic_check.c#L19766) · [混在退出の制限](https://github.com/wakairo/NewLang_Compiler/blob/814708be91fd515ece890a2a943313bf0f3f2136/src/semantic_check.c#L20130)
- **27ca85af**。旧§18.1cとM対照が、親の `P5-AGGREGATE-VALUE-UNSUPPORTED` から受理になった。独立対照では実空腕を出力したC17にHeldのcaseが現れず、実ownerの値181と元領域の一度の解放を確認した。非実行Heldに置いた反例は、field名を `P5-AGGREGATE-FIELD`、型を `P3-TYPE-MISMATCH`、元backingとDomainの終了漏れを `P5-SCOPE-OBLIGATION` で拒否した。定義用のownerと貸出しは別worldで検査される。 [非実行の所有payloadのモデル](https://github.com/wakairo/NewLang_Compiler/blob/27ca85af6c424888c1c8405e9626b8cd9359be11/src/semantic_check.c#L19709)

全候補の全拒否で、名前付きC17の既存内容・inode・mtimeと未作成先を保全し、標準出力なし。固定5版のHolding恒久試験に成功した。multiの最初のnative用ラッパーの宣言誤りを修正し、原ログを残して同じ候補を再実行した。今回の採用範囲は各固定差分の個別比較。13、CHECK/C17不一致の別修復、統合版、LLVM、全CTest、一般の本体なし要約は未確認。

# 第27回 Track F #2557 追加5差分の独立審査

**指定の5差分は採用可。旧13とCHECK／C17の食い違いは、固定対照の範囲でそれぞれ解消と判定。** 実装と分離したCloudで候補と各直接親のSHA・treeを照合し、GCC 14.2.0／CMake 3.31.10、Release frontend-onlyで個別にビルドした。規範は §§3.2a、13.5c、18.1a、26.12–13、27.5–9、34.2–4。各候補の固定識別子と実測した親treeは identity.tsv。 [失敗番号と所有者返却](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210564611) · [ループ](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210720075) · [Copy引数と早期Return](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210773616)

| 差分 | 固定数 | 親のCHECK/C17受理 | 候補のCHECK/C17受理 | 候補の厳格C17／ASan＋UBSan |
| --- | ---: | ---: | ---: | ---: |
| 2767b18 | 7 | 0/0 | 4/4 | 各52/52 |
| d9f66c4 | 12 | 3/0 | 5/5 | 各46/46 |
| c486ec48 | 6 | 0/0 | 5/5 | 各58/58 |
| 13ccf70b | 8 | 0/0 | 4/4 | 各26/26 |
| 0d847b98 | 5 | 0/0 | 4/4 | 各26/26 |

- **2767b18、失敗番号。** 07と独立の二試行で、通常終端と直接MATCHを確認した。先行一バイト確保の成否で失敗番号217／93を決め、次の別確保を失敗させて番号を実際の失敗tag内で等値検査した。二試行目の失敗番号143、成功値41／61、元grantの解放を照合した。三確保の全8通りを実行した。誤った失敗payload型／owner tagに数値を入れる形は `P6-PAYLOAD-TYPE`、ownerを残す形は `P5-SCOPE-OBLIGATION`。 [固定実装の結果tagとCopy値の保持](https://github.com/wakairo/NewLang_Compiler/blob/2767b18b28394af534178c35de4a002e5af456a2/src/semantic_check.c#L18739)
- **d9f66c4、旧13。** 親で `P13-JOIN-PRECISION` の旧13とMの実条件対照が、候補では両入口受理。実true側は同じownerを返し、false側は元を終端。別の実ownerを同時に保持した対照で、返却側の197と受取側の9、通常時と確保失敗の解放列を照合した。実Allocation／Domainだけの交換を `P193-CALL-BACKING`／`P193-CALL-DOMAIN` で拒否。消費後の再使用は `P3-USE-AFTER-CONSUME`、残責務は `P5-SCOPE-OBLIGATION`／`P6-AVAILABILITY-JOIN`。 [C17 セレクタの実結果照合](https://github.com/wakairo/NewLang_Compiler/blob/d9f66c465cbbd05105332e8cfe526136a16fe72e/src/c17_copy_call_internal.h#L2062)
- **d9f66c4、入口差。** 公開原本は親CHECK 0／C17 3 `P13-JOIN-PRECISION`、候補CHECK 0／C17 0。原本の実行は分母外。Mが83／9を修正した対照も親0／3から候補0／0になり、実行時の両値と全8通りの確保成否をO0/O2で再現した。実trueの通常は `A1:1 F1 A2:2 A3:2 F2 F3`、先行確保失敗で実falseになる例は `N1:1 A2:2 A3:2 F3 F2`。親で拒否した名前付きC17の出力は保持した。
- **c486ec48、ループ。** 04と独立の通常Continue、終端後のBreak、終端後のReturnを確認した。通常の3反復は各確保を独立に失敗させた全8通りで、成功した領域だけを各反復内で解放。外側の別rootと開いたread loanを保持する対照では値229を前後で読み、外側を最後に一度だけ解放した。未終了ownerのContinueはブロックの退出で `P5-SCOPE-OBLIGATION`。 [反復内での条件付き確保](https://github.com/wakairo/NewLang_Compiler/blob/c486ec48a4de438811cf6f4a381a9c64aaa3ee65/src/semantic_check.c#L19330)
- **13ccf70b、Copy引数。** 12のowner先頭、独立対照の中間と末尾を実測。成功時の元値33／107とOOM時のCopy値51／201を照合した。Copy引数に挟んだ二つの実typed ownerでも元rootを一度ずつ終端した。rootだけを交差させると `P193-CALL-DOMAIN`、型と引数の順違いは `P3-TYPE-MISMATCH`、終了漏れは `P5-SCOPE-OBLIGATION`。 [独立定義とsole owner formal](https://github.com/wakairo/NewLang_Compiler/blob/13ccf70b38aefa8d48e2fb5c88b947dada68c59e/src/semantic_check.c#L1536)
- **0d847b98、早期Return。** 08と16を受理し、独立対照の確保前の空Return、確保後に元grantを一度終えた空Return、通常tailの新ownerを各OOMとともに再現した。確保前の退出による確保はなく、全成功は早期終了分と通常tail分だけの `A1:1 F1 A2:1 F2`。外側の実loanは値229を保持し、元ownerを最後に終了した。grantを残す早期Returnはブロック退出で `P5-SCOPE-OBLIGATION`。外側loanの初回入力の同名束縛を修正し、両方の原本とログを保全した。 [早期Returnと外側状態の照合](https://github.com/wakairo/NewLang_Compiler/blob/0d847b98756a3ca582d9ce4eede4ea58c8a99d2e/src/semantic_check.c#L14678)

候補で38本の両入口が一致し22本受理。候補の厳格C17とASan＋UBSanは各208/208。拒否時は標準出力なし、既存C17の内容・inode・mtimeを保ち、未作成先への書込みなし。固定8版のHolding恒久試験に成功した。前回保留した直接MATCHの通常腕とReturnの混在、統合版、LLVM、全CTest、本体なしの要約はこの判定に含めていない。

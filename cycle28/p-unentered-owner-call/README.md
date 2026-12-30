# 第28回 §18.1c の非到達腕の関数検査

オーナー公開対照の非到達腕内で、所有者を直接関数に渡す箇所を通常の `CHECK` と指定先 C17 で再現した。公開u1は原文をそのまま保ち、`changed-inputs.txt` のうち普通の拒否から内部エラーに変化した6本を再取得した。一覧には以前から `P3-INTERNAL` の1行もあり、今回の6本には含めていない。固定取得先は `inputs/int-public-refs.tsv` に記録した。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8213466957) [公開対照](https://github.com/wakairo/NewLang_Evidence/tree/75054a6e84854054a91eb7cb97f6f9033a369ffb/advisor-probes/compiler-0a4864c9/unentered-arm/own)

| 版 | Compiler commit | Tree | GCC Release frontend SHA-256 |
| --- | --- | --- | --- |
| 基線 | `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d` | `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4` | `58998578e266eeb4e03b4d4cef586e61623b2dc091eadb64086e142f96d54dce` |
| P固定候補 | `acff12aa765420b011900b53b6de1640e75525fa` | `eaa658821975efa19f43d4e79672cdc06a574d06` | `7dbaee86be93f2cbd02f871bfe18dc3f2ef8b8ea90bca3546fddc9a751f149a6` |

基線の7本は両入口で exit 3 `P3-INTERNAL`、全指定先を保全。u1は `close_letter` 内の所有者分解行9と呼出し行38を診断した。旧コードは実行されない腕を実行側から切り離し、架空の型付き owner を使って本体を検査する。その fragment に所有元が無いため、通常の関数本体を子として登録する時点の `nl_h_custody_attach` が内部エラーを返していた。

候補は破棄する腕の内側に限り、既存の checked-fragment 所有木を開始する。実行側の match/実 origin/出口との接続を切ったまま、同じ子呼出しと型・責務の検査を通す。腕を終えたら子も含めて破棄する。原本u1の生成Cに確保／解放呼出しは無く、実際に確保した外側ownerの保持、両実tag、確保失敗、解放順を対照で確認した。実装変更は `src/semantic_check.c` 1箇所。恒久試験には公開u1全体と腕内の誤型対照を、既存 `p2557_holding.integration` に追加した。追跡台帳はu1の1行追加で、既存3,042行の観測値・期待値に変更は無い。

| 対照 | 候補の CHECK と指定先 C17 |
| --- | --- |
| u1、交換helper、字句交換、公開11のinline false | すべて exit 0 |
| `holding-borrow-escape.nl` | exit 3 `P8-EXIT-DEPENDENCY` |
| `holding-lose-displaced.nl` | exit 3 `P5-SCOPE-OBLIGATION` |
| `holding-read-cannot-change.nl` | exit 3 `P3-TYPE-MISMATCH` |
| 外側の実owner、実tag、非到達腕の明示Return | すべて exit 0 |
| 非到達腕の誤型、未消費 | exit 3 `P3-TYPE-MISMATCH`、`P5-SCOPE-OBLIGATION` |

拒否は両入口で一致し、指定済みの出力をすべて保全した。GCC 14.2とClang 23.1.3の strict C17、O0/O2、通常とASan+UBSanで計128 native観測。既存holding harnessは両hostの通常・ASan+UBSanで各成功。Clang Debug frontendをASan+UBSanで計装したバイナリ `dd9505a1559b2c6d016d083d7793b64eb75192e27a9ec150e289623905f15dc7` は7受理・5拒否を両入口で照合し、sanitizer診断を出さなかった。既定台帳は3,043/3,043。

GCCバイナリは `-DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF` で `newlangc` をビルドした。計装frontendは `-DCMAKE_BUILD_TYPE=Debug -DCMAKE_C_COMPILER=clang-23 -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DNEWLANG_SANITIZER=address -DCMAKE_C_FLAGS=-fsanitize=undefined`。`verification` に双方のconfigure・build、生のCHECK/C17、native個票、既定台帳と再現スクリプトがある。nativeスクリプトは一時作業フォルダに `public/first-public` と `controls/first-control-normal` をそれぞれ `first-public`、`first-control-normal` としてコピーし、`verification/unentered-old-value.c` を同フォルダに置いて実行する。引数は一時作業フォルダ、Compilerの `tests/p2507/trace.c`、`clang-23` のパスの順。

これは公開対照とTrack Pの追加対照の記録。独立Rと採否はTrack Cの別記録で扱う。

通常の CTest 登録 `p2557_holding.integration` は、GCC Release frontendの同一SHA-256で1/1成功。初回の構成は sparse checkout に設定時スクリプトが無く停止した。必要な既存スクリプトを含めた再構成・成功ログを保存した。LLVM全件はこの局所記録の範囲外。

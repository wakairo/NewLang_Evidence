# 第26回 既知の選択と条件付き owner の呼出し

Compiler `37096d6821f6da7cb59c99427086097473a06133`、tree `b8b89c30bfd227402cf207972662e9dc6ec992fb`、親 `700879a5cc5bc7e29bf934cb0bfacddb21752272`。GCC 14.2 Debug frontend-only、`-O0 -g0`。

- 原本11、既知の true/false を使う terminal 移転、同一 unit の両方、let を経る明示 Return の5形で、GCC 14.2/Clang 23.1.3 の O0/O2、各通常と ASan/UBSan、計88 native 観測。各試行の実値、1バイト確保、各失敗と元領域の一度の解放を照合。通常 CHECK 同意、既存 p2557 のGCCおよび Clang ASan/UBSan harness、追跡台帳3,041件も成功。
- 独立定義では各可能辺を検査する。C17の実呼出しでは、sealed operand の既知 bool、選択した腕の実 tag と元の ptr facts、Allocation と backing、Domain identity を継続と再照合。全体の経路探索で選んだ一世界を実行用の既知条件に使うことは認めない。
- 6拒否対照は両入口の先頭診断一致、指定先出力を保持。返却前に終端した元は `P3-USE-AFTER-CONSUME`、成功側が元を捨てた場合は `P6-AVAILABILITY-JOIN`、C から owner 直和を発行する宣言は `EXTERN-RESULT`。
- 原本13の未確定 bool は `P13-JOIN-PRECISION`。原本11の inline MATCH を実 false にした派生は、非実行の Refused の owner 構造検査で `CUSTODY-TERMINAL-ACTUAL`。どちらも正当な入力の精度境界。実 false の別記 terminal 対照は実行した。
- 受入れの三点。実体ありでは上記の呼出しと実行が可能。`--audit-summaries` の owner call は `answered:false`。本体なしでは、Tagごとの条件、入力のうち移動・終了する resource、戻す実ptr/Allocation/Domain の相対関係と貸出し前提を明示して実 call で検証する仕組みが必要。現行本文なしの署名やCとの境界では扱えない。

## 独立の経路検査試作

`042f5a3795b212c6bc2cebd98c40762ee1295361`、tree `43987b033a0f7e86a77945ccc9d80fbbdf470de5`。既存の全経路再検査で、09の固定原本は CHECK 0。C17は実 allocator の両 outcome に対応する呼出し後の証拠が無い場合に拒否し、exit 4 `V1-BACKEND-UNSUPPORTED`、指定先を保持した。10は２つの未確定 owner が重なる `CONTROL-PATH-LIMIT`、13は `P13-JOIN-PRECISION`。この試作は実行候補370の親ではない。370で09/10は `ALLOCATED-ORIGIN-JOIN-PRECISION` のまま。

次の狭い単位は、成功時だけ一つの実 owner が現れる直和。既存の確保発行、元の結果値と各 tag、呼出し後にその元を一度消費する各世界、外側状態に関連する全効果の関係が揃う場合に限ってC17へ進める。予算と既存の異なる origin の境界は現行どおり。

原本固定は Evidence `670e20b610de4e2890e234fa75a28b5d4037e07c:advisor-probes/compiler-569d7452`。通常の追試は同じ Compiler checkout から `verify-refusal.py <展開先> <newlangc> gcc-14 <clang-23>`。公開前LLVM全件とF裁定はこの資料に含まれない。

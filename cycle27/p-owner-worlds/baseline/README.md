# 第27回 所有者直和の固定基線

Compiler `c7881021ab61c7154c15f9a3f8b850da4ad28a8e` / tree `02e6e31ea512f666b2e17df03bad03e519205e39`。GCC 14.2 Release、frontend-only。助言原本は Evidence `608e9dc2d49c54ebcb0364cfce885d2bd3e151ad:advisor-probes/compiler-c7881021`。

- `10_open_exchange`、09の直接MATCH派生、旧13、旧06、旧 §18.1c の先頭停止を通常 CHECK/C17 で照合した。`check-accepts-c17-refuses.nl` は CHECK 0、指定先 C17 exit 3 `P13-JOIN-PRECISION`、既存出力を保全。
- 同じ18組の生原本で `ptr` 等6/18、HeapArray17/18。Mの照合では組15のHeapArray側のwhole loan/replaceがDeferredで、両側とも選択済みの行は17。比較の分母は17、ptrの実装追跡の全体は18を保つ。負対照各3件は両入口拒否、出力保全。
- 既存の23通過形を厳密GCC O0/O2で各成功と確保失敗指定1/2、計138回。実行値は原本のassert、実確保サイズと解放列はp2507観測器、比較値は固定助言結果。
- 同時と逐次の1〜3個、各7回の同じ順序条件で壁時計、user/system、最大RSSを採取。小さいCラッパーの `wait4` がコンパイラ子プロセスを測る。固定個票から中央値と最大RSSを算出。HeapArrayはすべて成功。ptrは逐次1〜3と同時1が成功、同時2・3は `ALLOCATED-ORIGIN-JOIN-PRECISION`。

原本の最初の結果、指定済みCと拒否stderr、生成したscale入力と直接測定の方法を保全する。C17の成果物を生成したものは通常受理した正例のみ。

# Track F · #2467 E1b と E4b

- [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018596562)
- [固定候補 `72a004b4eddba18a4d42a38ae726e4489d070d25`](https://github.com/wakairo/NewLang_Compiler/commit/72a004b4eddba18a4d42a38ae726e4489d070d25) の tree は `06df061226022df7b36ff8b3bebbe0dc88e089bb`。
- 規範は [基線 `8b52bf68245183f78925d92160229515ab632514` の Pank Minus 0.7](https://github.com/wakairo/NewLang_Compiler/blob/8b52bf68245183f78925d92160229515ab632514/docs/reference/NewLang_v0_spec.md)。
- [公開 S1x／S2x](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8015496604) のソースを引用し、公表 digest と照合した。N4 の対照は公開された目的 `P6-PAYLOAD-DISCARD` に合わせて S2x から作成した。 [N4 の公開判定](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8013801863)

## 実行記録

- 基線で公開 S1x の CHECK 0／C17 exit 4 と、S2x の CHECK 3 `SUM-BORROWED-MATCH-PROFILE` を再現した。
- 候補は25入力のうち14入力を受理し、GCC 14.2.0 と Clang 19.1.7 の厳格な C17、`-O0` と `-O2` で計184回実行した。残る11入力は CHECK で停止し、既存の名前付き出力と未作成状態を保全した。登録済み CTest は8件通過し、候補の p2468 ランナーは Clang の実行でも通過した。
- S1x と直接 MATCH、両方の束縛、順序・型の対照を照合した。同じサイズ・整列の `u32` と `i32`、同じサイズで整列の異なる `u32` と `Quartet` も各試行の実型を記録した。独自の観測器は `A`（成功）、`N`（失敗）、`F`（その試行の解放）と元の要求サイズを記録する。S1x の全成功は `A1:1 F1:1 A2:4 F2:4`、全失敗は `N1:1 N2:4`。
- S2x と、実データを2度読む対照を照合した。任意名の Domain ref は元の payload occurrence に結び付き、腕を出ると子 scope が閉じた。親貸出が閉じた後、同じ Domain と backing を使い、消費 MATCH、destroy、解放、最終化が完了した。貸出中の消費・ref の腕外持出し・別 Domain・N4 相当の値 `Full(_)` はそれぞれの目的診断に到達した。
- 確保結果の同時保持、名前付き Domain ref の通常関数への引き渡し、既知 Empty の名前付き Full 腕、実 Full の二 variant で後続の腕によって外側 Allocation の可用性が異なる形は CHECK で停止した。既知 Empty で借用腕をワイルドカードにした対照は後続の値 MATCH の Full 腕で `P3-DEAD-DOMAIN` に達した。

## 再現と観測の読み方

[独立実行の終了値・標準出力・診断](observations/matrix.json)、[検査済みグラフの観測](observations/inspect.log)、[CTest](observations/ctest-focused.log)、[p2468 の Clang 実行](observations/p2468-clang.log) を保全した。

GCC 14.2.0、Clang 19.1.7、CMake 3.31.10、Python 3.12.14、Linux x86-64 を使用した。Compiler は両 SHA を GCC の frontend-only Debug で構成した。C17 は `-std=c17 -Wall -Wextra -Wpedantic -Werror` とリンカーの `--wrap` で計測した。独立実行の各 failure mask は試行順のビットであり、各試行の単独失敗と全失敗を含む。

再実行時は、新しい一時領域に作業コピーを置き、候補を `candidate`、候補のビルドを `build`、基線のビルドを `baseline-build`、記録した `observations` を同階層に配置する。`observations/matrix.py` の先頭のホストパスを確認する。Clang は当時 Debian のパッケージをローカルに展開して使用した。

`inspect.c` は候補の `include`、`src`、`tests/support` とビルド済みの `newlang_semantic`、`newlang_parser`、`newlang_lexer`、`newlang_checked`、`newlang_syntax`、`newlang_source`、`newlang_diagnostic` を参照する。引数で与えた NewLang ソースから検査済みグラフを読み取る。各数値 ID はその検査世界の中で照合する。履歴の再検査でも同じソース操作が現れる。ネイティブでの確保・解放回数はアロケータのトレースで確認した。

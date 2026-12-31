# 第31回 Track P 短絡右項と所有者の継続

[#2654](https://github.com/wakairo/NewLang_Compiler/issues/2654) の基点は `79541b5cbd96fc00486ea168d9438142c9bd06c9`。実装候補 `68d19ba389817ef27ef3cbe9494b7284d68acc86` と、入口を通常の実行ファイルの `main` に絞った追補 `b67fca302913ac68b6d51c344dd220582a242f50` の観測を記録する。

## #2654の公開原本

独立Fの [公開入力](https://github.com/wakairo/NewLang_Evidence/blob/f27f58167eafe85805a4d685bd2348f88dbed885/inputs/own-v5-probe-true.nl) をそのまま収録した。右項の `probe()` は独立したHeapArrayを一度試行し、成功したときだけその実領域を解放する。左が偽の `&&`、左が真の `||` では右項を呼ばない。右項到達時は、試行が失敗すると既存の右側の元を返し、成功すると一時領域の終了後に左側の元を返す。選ばれなかった元は選択関数の内側で、返した元は呼び出し先でそれぞれ一度終了する。

基点の両入口は `P13-JOIN-PRECISION`。短絡の合流は、右項を評価したときの一時領域の終了を確認する。非決定のBoolが所有者を選ぶ実呼出しでは、候補は既存の実元と終端の検査を両経路に適用する。候補の通常CHECKと名前付きC17はいずれも終了0。保持した二つのC17生成候補はバイト一致し、候補の通常ビルドの公開出力とも一致した。

[通常入口と別入口の実測](observed/cli.tsv) と [GCC 14.2・Clang 23.1.3 ASanの実行列](observed/native.tsv) を参照。正常の列は `A1:1 A2:1 A3:2x1 F3 F2 F1`、右項の確保失敗は `A1:1 A2:1 N3:2x1 F1 F2`。左で決まる対照と逆のOR、確保失敗、相手の元を閉じ忘れる拒否はCompilerの `tests/p2557/holding.py` に追加した。

## #2655に残るC17の精度制限

[縮小対照](inputs/owner-effectful-incompatible-c17.nl) では、選択前に外側MATCHのSealed腕から実元を渡す。右項の成否で、後続の `close_letter(chosen)` が見る型は同じ `Cabinet` でも、一方ではVacantまたはSealed、他方では既知Sealedになる。CHECKはどちらの経路でも成功する。両候補の通常C17は終了4 `V1-BACKEND-UNSUPPORTED`（`owner continuations need different C17 plans`）となり、指定出力を保全する。Mはこの対照を現行版内と裁定した。 [#2655](https://github.com/wakairo/NewLang_Compiler/issues/2655)

[生成差分](observed/path-difference.diff) で、選択条件・一時確保・選択関数内の終了処理は一致する。異なるのは後続の `close_letter` の特殊化と、呼び出し付近のローカル番号。両タグ版ではVacantの処理が0を返して解放せず、既知Sealed版ではそのタグが `default: abort()` に入る。両版のSealed腕はローカル番号を除けば同じで、実payloadの領域を読み、同じ実Allocationを一度解放して読み出した値を返す。出力差はローカル番号に加え、実行時の到達タグと退出処理に及ぶ。

## C向けの別入口

`68d19ba` の段階で同じ動的選択を `export(c)` の入口に置くと、基点の精度拒否から、CHECK成功・Cライブラリ出力拒否へ変わった。実験用u8 exportも精度拒否3からバックエンド拒否4へ変わった。どちらの拒否でもCの出力は生成されず、ライブラリの既存の `.c` と `.h` は保全された。`b67fca30` は通常の引数なし `main` の実入口にパス検査を絞り、両方の別入口で基点と同じ精度拒否を再確認した。通常のCopy値を扱うCライブラリとu8 exportは基点と両候補で成功した。

## 再現

Compilerで固定コミットをビルドする。記録の通常ビルドはGCC14.2 Debug、`-DNEWLANG_FRONTEND_ONLY=ON`。各候補の実行ファイルの照合値は [SHA-256表](observed/compiler-sha256.tsv) に記載した。診断と指定済みファイルの保全は、候補の `tests/p2557/holding.py` の回帰で再実行できる。

```bash
newlangc --check inputs/own-v5-probe-true.nl
newlangc --emit-c17-to /tmp/p2654-observe.c inputs/own-v5-probe-true.nl
newlangc --check inputs/owner-effectful-incompatible-c17.nl
newlangc --emit-c17-to /tmp/p2655-observe.c inputs/owner-effectful-incompatible-c17.nl
newlangc --emit-c-library /tmp/p2654-library inputs/export-owner.nl
newlangc --experimental-c17-u8-export owner_result inputs/experimental-owner.nl
```

生成候補の観測には `68d19ba` の別checkoutに [観測差分](observe.patch) を適用する。指定ディレクトリへ一時候補を書き出すだけで、通常の出力可否と生成コードは変更しない。

```bash
mkdir -p /tmp/p2654-c17-paths /tmp/p2655-c17-paths
P2654_C17_PATH_DIR=/tmp/p2654-c17-paths newlangc --emit-c17-to /tmp/p2654-observe.c inputs/own-v5-probe-true.nl
P2654_C17_PATH_DIR=/tmp/p2655-c17-paths newlangc --emit-c17-to /tmp/p2655-observe.c inputs/owner-effectful-incompatible-c17.nl
diff -u /tmp/p2655-c17-paths/path-{0,1}.c
```

`observed/optional-path.c` と `observed/sealed-path.c` は拒否した一時候補の観測資料。

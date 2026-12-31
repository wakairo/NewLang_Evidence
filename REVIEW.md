# 第31回 #2652 独立Track F

**要修正。** 固定HEAD `9406b6d07eab8873f231646c1707148bc6c278eb`／tree `a45188cd374591c1715a809cbcefd188af9dd550`。自然PR仮合成 `7ac5d7ccd1af31748a9da19ecc8b85e6c4a31ac2` は同tree。比較実main `677dd17f97d34cbd6e2dc51e4d7571594906e103`／tree `0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2`。参照仕様・errataは一致。別F CloudでGCC 14.2・CMake 3.31.10のRelease frontend-onlyをビルドした。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8241995926) · [固定版](results/identity)

## 採用を止める回帰

既存 `p2557_holding.integration` の `taken-conditional-trial` はCHECKと名前付きC17が両版0。基線は `nl_release_one` の宣言と解放腕の呼出しを生成する。候補は到達しない所有タグの腕と呼出しを省く一方、C17前置きは `plan->uses_grants` で確保と解放を一緒に出力し、未使用の定義が残る。Clang 19.1.7の `-std=c17 -Wall -Wextra -Wpedantic -Werror -O2` はASanあり・なしとも基線0、候補1／`-Wunused-variable`。完全なClang holdingも同じ位置で失敗した。最初の実装コミット `e7541ef8943a39575336622c92dbd4cafadfa837` でも局所再現。自然PRの必須ASan a1はClang 23.1.3で同じ失敗を記録した。 [再現表](results/taken.tsv) · [CIジョブ](https://github.com/wakairo/NewLang_Compiler/actions/runs/52887448777/job/163731008534) · [生成C・診断](results/raw-logs.tar.gz)

## 公開原本と責務

- 公開Git blob 104本を照合。版内74本の基線での両入口受理は61/74（ptr 16/29、HeapArray 45/45）、候補は74/74（29/29、45/45）。n1/n2/v9で名前付きC17まで、c08/v1/n3、c02/v4、v5、d05/v8、e01/e03で両入口まで到達した。候補の厳格GCC C17 O2の通常実行は74/74。n5は未使用定義で、関数本体の実行から区別した。 [候補表](results/public-head.tsv) · [基線表](results/public-base.tsv)
- Fの35対照の正例32本のうち31本を実行し、GCC、Clang、GCC ASan＋UBSanで各100/100。両選択で別payloadを検査し、解放順は `F2 F1` と `F1 F2`。短絡の左偽、右偽、両真と、d05のHeld/Lostが保持する実値・元の解放を照合した。p2199/p2557の指定GCC CTestは両版4/4。通常CLIの既存下限3054本も終了と先頭診断が完全一致した。 [対照表](results/controls-head.tsv) · [既存下限](results/lower-comparison)
- e01のptrで、無失敗・初回失敗・2回連続失敗・全3回失敗を注入。実payload 0/1/2またはVacantをマーカー長3/4/5/9で識別した。成功時はその周回の元だけをReturnし一度解放、全失敗ではVacantの通常Breakでownerは生じなかった。e03のptrでは3回のContinueとBreakで同じ元を運び、1回の確保と最後の1回の解放、確保失敗時の空も実行した。e01の成功元を落とすptr/HeapArray、e03の終了済み元を返す3負例は両入口で `P5-SCOPE-OBLIGATION` または `P3-USE-AFTER-CONSUME`。全拒否で出力を保全した。 [実行期待](inputs/plan.json) · [原ログ](results/raw-logs.tar.gz)
- 意味検査の `loop_return_frame` と `join_fresh_custody_return` は該当Returnの状態と実payloadを照合し、その関数の退出先、元のroot・Domain・backing、他方の継続状態の比較を経て結果を記録する。C17の `copy_call_custody_return_join` は実状態の通常・Returnタグ、所有側のptr参照・Allocation・Domainを照合する。 [意味検査](https://github.com/wakairo/NewLang_Compiler/blob/9406b6d07eab8873f231646c1707148bc6c278eb/src/semantic_check.c) · [C17](https://github.com/wakairo/NewLang_Compiler/blob/9406b6d07eab8873f231646c1707148bc6c278eb/src/c17_copy_call_internal.h)

## 拒否・残る適用条件

公開規範負例17/17は両入口の目的診断と出力保全を確認した。重複分類y05はHeapArrayで消費後使用、ptrでは型位置が先行。純Deferred 8本は両版とも受理2・拒否6。HeapArray e03は `HEAP-ARRAY-LOOP-PARAMETER`。E2構文外3本の受理も基線から同じ。左が真で効果のある右項の実行結果からptr ownerを選ぶ派生は、基線・候補とも両入口 `P13-JOIN-PRECISION` と出力保全。左が偽の右項非実行と、対応するHeapArray派生の右項成功・失敗は実行で確認した。全CTest・LLVM・非公開RはFの実測範囲外。 [裁定表](VERDICT.md) · [復元手順](REPLAY.md)

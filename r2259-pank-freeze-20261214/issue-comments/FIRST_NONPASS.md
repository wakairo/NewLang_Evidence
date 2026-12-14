## R — first meaningful NONPASS

固定済みの正例 `01_route.pank` は通常 CLI の CHECK で safe rejection。規範 oracle は nested IF の Copy 値を比較した3個の実値 `37, 61, 19` を要求する。初回の拒否は `assert` に渡す direct call result の等値式の source precision で発生し、nested IF の実値レベルには達していない。

```text
LC_ALL=C timeout 30s build/newlangc --check inputs/01_route.pank
exit: 3
stdout: 0 bytes
stderr:
inputs/01_route.pank:11:42-11:44: error(unsupported)[USIZE-EQUALITY-SOURCE-PRECISION]: only one flat binary operation of names or typed literals is supported
```

比較 compiler `3452a83fee2679057ff1c5366d1f7026cee774f2`／tree `b6bb3c7b254ef9e05adb9c1926fb4a25102b544a`。新規 Cloud の GCC 14.2.0 で pinned production translation units 33 個を strict C17 で一度だけビルド。初回取得の overlay ENOSPC と原記録を保存し、pinned Git archive のビルド対象 105 blob を照合して回復した。run 中の production/spec/Actions 変更なし。

この通知時点で `01` の C17／strict C17／native O0/O2、および `02`〜`07` の全層は未実行。最初の結果を C に通知済み。 [固定 source と oracle](https://github.com/wakairo/NewLang_Compiler/issues/2259#issuecomment-7696159014)
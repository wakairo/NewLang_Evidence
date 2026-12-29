# 第22回、Cによる採用前の基線

Compiler `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` の GCC 14.2.0 Release frontend-only。同じCloud内で P と一部の実行が重なった単回の観測。時間は負荷の影響を含む。peak RSS は Linux の子プロセスの rusage。G07 の生成物は GCC 14.2.0 と Clang 23.1.3 を使用。Full CI は Compiler のワークフローで判定する。

| 原本 | CHECK | 秒 / MiB | C17/native |
| --- | --- | ---: | --- |
| G07 | 受理 | 9.286 / 1296.7 | C17 受理、GCC と Clang と両計装が実行成功、通常は確保／解放14／14 |
| V07 | `P3-RESOURCE-LIMIT` | 12.919 / 1409.7 | C17 も同じ診断で拒否 |
| B19 | `FIELD-STALE-BASE` | 9.412 / 1071.7 | C17 も同じ診断で拒否 |
| S30 | `USIZE-ADDITION-PRECISION` | 2.228 / 16.6 | C17 も同じ診断で拒否 |

G07 の `history_limit` だけを16から64に変えた対照は CHECK と C17 が通る。元の G07 の期待値をそのまま使った native 判定は行っていない。V07 には履歴の破棄・詰替えと呼出しの追加があるので、V07 の代わりに合格へ数えない。

`--audit-summaries` の `answered` は監査走行の呼出しの指標。本体を開いた回数と保持値ピークはこの表から算出せず、Pの計測版で別に記録する。

#2611 では公開されたループを前の `b82b021c` と現行基線で照合した。前の版では `UNENTERED-ARM` が出て現行は出ない。両版の CHECK と、同じ関数を `export(c)` にした対照のCライブラリ生成は成功。現行CをGCCで実行し引数0と5で戻り値1を確認した。このケースで注意の差を再現したという記録で、特殊なループ一般の保証は未確認。元形をライブラリ生成に渡すと公開関数なしになるため、その試行は対照と区別する。

[Compiler の固定版](https://github.com/wakairo/NewLang_Compiler/commit/fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79) · [G07/V07/B19 原本とオラクル](https://github.com/wakairo/NewLang_Evidence/tree/8d3cd31cfe51a0fb1077cfa61ec255b54d70461d) · [S30 原本](https://github.com/wakairo/NewLang_Evidence/blob/8465a196cd44264298e57418f4b9f7125ac7482b/good/S30.pank) · [ループの元報告](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8161018146)

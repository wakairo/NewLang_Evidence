# 第26回 追加 payload と具体 owner の包み返し

固定 Compiler `700879a5cc5bc7e29bf934cb0bfacddb21752272`、tree `3927524edbc0f3d83b6635cad12521dabb6d8a8e`。e2 修復 `514662c1daf5ce309918a26ef9721a30b50a9631` が親。基点 `569d7452c85284e4d437b567eda9417f9938abb8`。GCC 14.2 Debug frontend-only、`-O0 -g0`。

§26.1 と §18.1a の現行範囲として、完成した名義直和の実 variant の payload 型を調べ、対応する original ptr、Allocation、LifetimeDomain を実引数から検査する。Copy または空の variant に資源を仮定しない。既存の terminal は独立定義内で全 variant を検査し、実 call の当該 variant で責務を終了する。既存の whole replace §18.1c と、借用や異なる origin の合流の境界を維持する。`HeapArray` は既存経路。

- 公開助言版原本 01/03 と c_fill/d_wrap、実 Broken/Retired の派生、別型・別の field 配置を使う恒久対照が CHECK と指定先 C17 を通過した。GCC 14.2 と Clang 23.1.3 の O0/O2、各通常と ASan/UBSan で、56組152 native 終了。確保サイズ、各確保失敗、結果値と解放列を照合。
- 9拒否対照は CHECK と指定先 C17 の先頭診断が一致し既存出力を保持。p2468 と p2557 holding harness、整形、追跡の3,041件の終了コードと先頭診断を確認。この候補の LLVM 全件は未実施。
- `--trace-definition-proofs` はこの恒久対照を `bodies` で検査。一部の戻り variant は `--audit-summaries` に現れるが、owner の call は `answered:false`、`takes another owner or link` が残る。本文がない場合は variant ごとの元の ptr・領域・Domain、資源の終了・解放または同じ資源を返す効果、実引数の貸出し条件を明示できる契約が必要。現行の型署名と C の境界にその方式はない。

| 公開原本 | この固定候補の通常入口 |
|---|---|
| 09 `open_letter` と 10 二回の確保 | CHECK / C17 とも exit 3、`ALLOCATED-ORIGIN-JOIN-PRECISION` |
| 11 `try_put` と 13 未確定の bool | CHECK / C17 とも exit 3、`P193-CALL-ROOT` |

原本の根は Evidence `670e20b610de4e2890e234fa75a28b5d4037e07c:advisor-probes/compiler-569d7452`。同じ Compiler checkout から `verify-variants.py <展開先> <newlangc> gcc-14 <clang-23>` を使い、分岐ごとの既存観測器を再利用できる。

# 第23回 C · 統合候補の実行

PR #2629 のHEAD `56bbd418724dc7d40636aac87a86bb4fe2e93918`、tree `f717033ed1e2bf746b0bc2a06ac400ab76ff886f`。GCC 14 Release frontend-only。通常順と最初の要約入口をnever/alwaysとした3版を同じcheckoutから作成した。対象CTestは26/26。p2596_exchangeはオーナー原本7拒否・2受理を3版で照合し、拒否時は既存出力を保持し、正例でO0/O2と確保失敗を含む42のnative traceを比較した。

| 公開原本 | 通常CHECK/C17 | native |
| --- | --- | --- |
| V07 | 受理。標準保持値上限4,096 | GCC14 / Clang23のO0/O2と、それぞれASan＋UBSanの計8実行。確保／解放18/18 |
| G07 | 受理 | 同じ8実行。確保／解放14/14 |
| B19 | 両入口とも `FIELD-STALE-BASE`、exit 3、既存出力を保持 | 該当なし |
| S30 | 無変更で受理。never/alwaysの両版もCHECK/C17受理 | 同じ8実行で原本の4フィールド、合成文字列、確保／解放3/3 |

S30原本は診断だけの候補では拒否。統合候補の通常入口では成功したが、監査入口には `USIZE-ADDITION-PRECISION` と `PROOF-SEARCH-LIMIT` の未解決行がある。監査入口の生出力は `contracts/S30_original.candidate.audit` とstderr。Mの定数実値 `direct_fact` は基線と候補で要約回答1/6。短い交換契約 `exchange_contract` は基線と候補のどちらも `Exchange(data)` と別fieldへの `Change` を記録し、監査での回答は0/6。これは監査入口での値であり、通常入口での全回避や署名だけのコンパイルを実証する数字ではない。§18.1cおよび所有者入り積の組み直しcontinueの基線と同じ拒否も再確認した。

`raw.tar.gz` に公開原本・対照・両入口ログ・実行traceを保存。Cは固定原本と固定コンパイラから生成できるためSHAを記録し、実行ファイルは保存対象外。V07/G07の実行手順はrawの `original-native.py` と同じで、LLVM SDK・trace.cのパスは実行環境に合わせる。S30は `--emit-c17-to` で得たCと公開 `tests/p2507/trace.c` を `-std=c17 -pedantic-errors -Wall -Wextra -Werror -O0` または `-O2` および `-Wl,--wrap=malloc,--wrap=calloc,--wrap=free` で結び、`P2507_FAIL=0` で実行。サニタイザー付きは `-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -fno-pie -no-pie` を足した。

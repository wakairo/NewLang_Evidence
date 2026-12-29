# 第23回 C · §18.1cの固定対照と字句的な所有者移転

基線 `ec0fd296e54facaf55a935917cab30123d6b3306` と #2629 HEAD `56bbd418724dc7d40636aac87a86bb4fe2e93918` のGCC 14 Release frontend-only。規範の宣言と呼出しを入れたMの `deposit_complete.nl` を `holding-exact-harness.pank` として再検査。両版でCHECKとC17が `Holding` の型宣言の `SUM-PAYLOAD-PROFILE`、C17拒否時に既存の出力ファイルを保持。

`holding-lexical-owner.pank` は、旧ownerを字句的に `displaced` へ動かし、新ownerを `custody` に束縛する対照。元のptr、Allocation、LifetimeDomainは一体で運び、元のScopeで読んだ値を保ち、同じ実backingを解放する。2件成功時はキー17と23、後の確保失敗では先のキー17を照合。0件、1件、2件の確保で実解放列を追跡した。両版のCHECK/C17、GCC14とClang23のO0/O2とASan/UBSan、各3経路のnative計48件。表の故障番号0は故障なし、1と2は各mallocを失敗させる。初回の計測スクリプトはcallocのtrace表記を期待し、malloc trace `A1:40` を見て照合を修正した。

この代替形で表せるのは、利用者が字句的に旧・新のownerを束縛できる用途。貸した永続placeに新値を入れて実旧値を返す §18.1c 全体の適合は未達。

再実行は固定compilerで両ソースの `--check` と `--emit-c17-to`。対照の生成Cを `-std=c17 -pedantic-errors -O0` 又は `-O2`、Compilerの `tests/p2507/trace.c`、`-Wl,--wrap=malloc,--wrap=calloc,--wrap=free` でリンク。サニタイザー構成には `-fsanitize=address,undefined -fno-sanitize-recover=all -fno-pie -no-pie` を追加。 `P2507_FAIL=0`、`1`、`2` でそれぞれ実行する。

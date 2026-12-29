# 第24回 · 診断・所有者返却要約・所有者ループの合成照合

診断 #2633 `6c840898d59357fe05db00e01d89d4c7e33e0808` に要約 #2632 `c8dc410675ef0ccb3271354aa69a1318f3dde0fb`、ループ #2634 の初回HEAD `7a11122e321a6ed8373ad5b79b982cbb5d1f960c` の順に合成。ローカル合成 `410d2b3671c1c590486b6594202247f9636035c5`、tree `f6f78a29b2532736c4fabd671ce5029d04ddb690`。この合成は採用前の確認。GCC 14.2 Release、frontend-only、CLI SHA-256 `443b764ea80149a5fb3a02333c3535ca887addc0b933184b9533fc9676de6f73`。

- 診断、CLIヘルプ、規範例、S30、配列交換、owner result、owner continue、関数効果とcaptured-closureの重点CTest 15/15成功。初回の追跡CLI台帳の確認は、#2634が追加した `.nl` 6本の期待値行が不足して停止した。台帳修正だけの `74f20dedfe5d509eaeb530d7e25834e04cced3ff` を取り込み、同一コンパイラで通常C17の終了判定と先頭診断コードは3,027/3,027。修正版の合成treeは `fe24e89fbd7030855be7ef0b4b2413e9d7ae24b4`。
- `owners.pank` は、確保したHeapArrayを生かしたまま、実 `ptr`・`Allocation`・`LifetimeDomain` をカウンタ付きループで運び、続いてHeapArrayを所有者入りの戻り値と中継呼出しで移す。HeapArrayは第24回の所有者ループの引数へ渡さない。基点 `a7d6f11a` の通常CHECKは `P14-LOOP-CARRY`、合成の通常CHECK/C17は成功。別の要約監査では5定義に要約を採集し、13呼出しで不一致と未完は0。
- GCC14・Clang23それぞれの `-std=c17 -pedantic-errors`、O0/O2、通常／ASan＋UBSanで、通常と確保4位置の故障を合わせて40 native実行。すべて期待する確保と解放、エラーなし。観測値は `observations.tsv`。

再現する際は、上の公開HEADを同じ順に `git merge --no-ff` してtreeを照合する。`cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 -DNEWLANG_FRONTEND_ONLY=ON`、`cmake --build build --target newlangc newlangc_first_never newlangc_first_always captured_closure_test` で焦点CTestを実行できる。混合例は `build/newlangc --check owners.pank` と `build/newlangc --emit-c17-to owners.c owners.pank` で検査・生成する。生成Cを公開済み `tests/p2507/trace.c` と `-Wl,--wrap=malloc,--wrap=calloc,--wrap=free` 付きでリンクし、`P2507_FAIL` に0–4を設定して実行する。

## 採用候補の試験期待値の修正

統合PRの初回はClangの整形指摘で停止した。3ファイルの整形後 `f2fbf9357c870b834f604be21ddc078904ec372f` では、既存 `p2557_places.integration` が今回受理する選択済みの `carry_rebuilt_owner` を旧来の `P14-LOOP-CARRY` 拒否と期待していた。修正 `811c653588aafdac55ec95f7a3484b0eac5d5d62`／tree `fcfb10e781c0637e0b46165a1b7e89e3ca9a7d31` は同一原本（731 bytes、SHA-256 `498317801f5817eac4bd6a258d6515ff741ee7d156774b0f90bb566103f0c912`）を正例の実行へ移す。基点では拒否、受理候補では通常CHECK・厳格なC17・UBSan native成功を実測した。 [修正の記録](https://github.com/wakairo/NewLang_Compiler/pull/2635#issuecomment-8183646401)

Clang 23.1.3、Release、frontend-only、`NEWLANG_SANITIZER=undefined` の最新候補で追跡CLI 3,027件成功。 `p2557` のintegration 18件も通過。ローカルの初回は `p2557_unchecked` の補助CLI `newlangc_entries_never`／`newlangc_entries_always` を未ビルドで、両ターゲットを同じソースからビルドして残る1件を取り直した。 `final-p2557-ubsan.tsv` に各成功時間を記録した。CLI SHA-256は `23c18af5d4b4f4033eb4b2375edf5be2ca021399ee640fa4c2886b45829ae9da`。 [統合Fの判定と証拠](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8183505960)

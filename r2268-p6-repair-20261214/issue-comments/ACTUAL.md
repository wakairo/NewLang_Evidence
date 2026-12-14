## R ACTUAL — P6 修復 head の独立校正

著者兼 executor `/root/r_pank_freeze_reach`。同じ R 著者が修復 scope の目的を知ったうえで行う独立校正。判断入力は C RELEASE、公開の凍結仕様、旧 R の原本／固定期待／証拠。P/C の code review、diff、fixture、結果、handoff は新規 oracle の入力にしていない。旧 R01/R03 guard は公開固定記録から SHA-256 を照合して復元した。

`refs/pull/2272/head` の指定対象は `42be234568e36740d4bb4e485976f1cd233be7cf`、tree `c220b3b9a513c0e8446fba15f107e84a4d99be35`、単親 `7152ab8822b6d50307454287baae3fefd4ed4539`。規範は annotated tag `spec-minus-0.8` が指す `e634cdad8b9e307252f7b80fc28ae222804b8112` の本文。照合用 synthetic `1bbe04796d1f1e2b938fb6f6e7138bd56d6f9d58` は親順 [`e634cdad8b9e307252f7b80fc28ae222804b8112`,`42be234568e36740d4bb4e485976f1cd233be7cf`]、tree `39fe941c0f2fd432d8e95097fb7eb4479fa8b435`。修復 head のみを build する。

独立 Cloud 領域 `/workspace/r-pank-p6-repair-2268.OZtmwr`、GCC 14.2.0・Linux x86_64。開始時に workspace 空き 44,276 KiB、`/dev/shm` 空き 9,220,036 KiB。公開 Git を一時専用 tmpfs に fetch し、build 用の固定 blob のみを照合して取得する。通常 CLI の production source list を strict C17 Release で1回 build。新規4入力を `2026-12-14T14:56:53Z` に固定した。両方の POST と個別 GET 完了までは compiler source 取得・build・実行に入らない。

上限は ACTUAL から40分、一度の Release build、最大6入力、native O0/O2。順序は新規 block 正例 → Result MATCH 正例 → 異なる値の guard 負例 → 正常 join 負例 → 予算内の既存 R01/R03 guard。負例は CHECK 拒否と named C17 の新規出力なしを区別して記録し、native は実行しない。最初の実値と最初の不成立を速やかに C へ送り、誤受理、wrong-code、来歴喪失は STOP C。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703139194) · [旧 R FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7702379525)
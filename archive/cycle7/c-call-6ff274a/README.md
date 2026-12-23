# 通常関数境界の先行候補（Track C）

対象は NewLang_Compiler `6ff274a827eda70418d8c8190dc7732e99ac13e0`、tree `9a6b9994c8cd980e4feea5fd1cb145db32441029`。親 `a6643eb0500a2d402ff3f81be505113a4e4d91d7` との差は `ci/minimum/corpus.tsv` の期待診断2行です。専用 receiver の回帰が出たため、この版の公開は留保しました。

GCC Debug の全1,708登録を実行し、`live_tail_handoff_backend`、`live_tail_handoff_native`、`typed_owner_evidence`、`typed_owner_source` の4件が失敗しました。 [全件の失敗記録](gcc-ctest-red.log)

- C が別にビルドした GCC 14.2.0 Debug、ASan、frontend-only の `newlangc` で、先行候補の追跡入力2,393件の終了コードと先頭診断が一致しました。274.52秒は他のローカル試験との並走時の経過です。 [候補のコーパス出力](c-asan-corpus.log)
- 同じコンパイラのソースで通常関数と所有者移転の p2463 2登録は ASan で成功しました。元の `t2_fn.nl`、直接形、既存 helper 形、中間形は strict GCC 14.2.0 O0/O2 の各7条件で実値と解放列が56/56一致しました。 [親のビルド・実測](../c-call-a6643eb/README.md)
- p1517 の不揃いな確保責務は `P6-AVAILABILITY-JOIN`、p778 の2つの nominal 型を使う登録済み関数は `P208-TYPE-PROFILE` に進みました。両入力とも基線と同じく CHECK exit 3 で、出力は保全されました。 [診断差分](../c-call-a6643eb/diagnostic-delta.json)
- P の先行候補 `6f7b1bef23efd8a7f63cab1ad56598177e910181` の全件実行では p1863 の既存 writer 判定と p2412 の旧診断期待で失敗を観測しました。p1863 は従来の受理境界を回復し、p2412 は仕様で許される Domain 借用を正常例として明示しました。 [先行候補の全件ログ](previous-6f7b1be-gcc-ctest.log)
- B が同じ再構築集合を先行候補で再計測し、固定 main と4,000行全20列が一致しました。正例670件の C17 の SHA-256 と非空のログ3,167件も一致しました。修復後の基点は別に指定します。 [再測定](b-pre-stage-c-comparison.json)

仕様維持にかかる変更量を見るため、4形で定義上の明示 Domain 借用引数と、借用をそのまま先へ渡すだけの関数を数えました。中間形では挿入と除去の2経路それぞれに1段を追加しています。

| ソース | Domain 借用引数 | 中間関数 |
| --- | ---: | ---: |
| 直接形 `t2_inline.nl` | 0 | 0 |
| helper 形 `t2_helper.nl` | 0 | 0 |
| 元の関数形 `t2_fn.nl` | 2 | 0 |
| 中間形 `t2_relay_c.nl` | 4 | 2 |

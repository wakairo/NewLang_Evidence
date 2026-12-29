# 第23回 §18.1c の `Holding` と `deposit`

基線は Compiler `ec0fd296e54facaf55a935917cab30123d6b3306`、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`。GCC 14.2のフロントエンド専用Release `newlangc` のSHA-256は `9ec5c0b9dd16fbf58eff741f6753e1a3788e551fee2ae83fec39dfa0fbf7f136`。通常の `--check` と `--emit-c17-to` を同じ入力で実行した。

`canonical-helper.nl` は§18.1cの `Node`、`Owner`、`Holding`、`deposit` と、実行用の空の `main`。`holding-type-only.nl` は `deposit` だけを除いた。両方とも `Holding` の型完成で `SUM-PAYLOAD-PROFILE`。`nl_ordinary_sum_payload_layout` の完成済みCopy搬送・リンク・直接のDomainなどの選択に、`Allocation` と元ptrとDomainをまとめた `Owner` は入らない。

`Held(LifetimeDomain)` だけを持つ対照では空の入口までCHECKとC17が成功し、型に関する壁を切り分けた。同型を `ref<write,Holding>` formal にした対照は `P8-SIGNATURE-PRECISION`、局所whole sumの `loan_write` は `LOCAL-LOAN-PROFILE`。既存のCopy型対照では実際に `deposit` を2回呼び、Emptyと直前の値1、最後の値2を確認する。受理した2形はGCC 14.2とClang 23.1.3の厳格C17 O2で4/4実行成功。

次に一貫して必要なのは、`Owner` 直和の正確な非Copy型完成、貸したwhole sumへのwrite formal/actual、単一のreplaceとその実旧値の消費責務、各出口での元Domain・Allocation・rootの対応と通常C17実行。今回の測定では条文原本は未達。 [条文例を固定した第22回記録](https://github.com/wakairo/NewLang_Evidence/tree/0883b8d5e9267c376e013b1b31a6e52442fd0900/cycle22/c-deposit)

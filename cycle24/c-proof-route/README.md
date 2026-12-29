# 第24回 · S30の通常検査と監査

- 起点 `a7d6f11abb83f458a0806242932b3217d4a47478`／tree `a8bbd7effde4d5082b8dd3b602319426a3ecf2b0`。恒久試験の候補 `06161e2d914439e0815e26f96915b0d5562b0a36`／tree `28a59cef2876e5ff99f222ebe46f8dda9bd37189`。 [PR #2631](https://github.com/wakairo/NewLang_Compiler/pull/2631)
- 原本は `tests/p2596/S30.pank`、SHA-256 `b666ea30e871eb9e10e7ebf320f11eac6eb5981c5a38b04bdef8cbf11595498a`。GCC 14.2・Release・frontend-onlyで `ctest -R 'p2596_s30_proof_route|p2557_published_examples' -V` は2/2成功。厳格なC17をO0/O2で実行し、S30両実行の確保・解放は各3回。規範例は11件。

## 普通の入口

`newlangc --trace-definition-proofs tests/p2596/S30.pank` は通常の `--check` と同じ検査を行い、各定義の試行を記録する。`rejoin` の要約による狭い試行は267,937仕事単位で精度不足、広い試行は24,761仕事単位で成功した。ほかの経路に再試行せず全体を受理した。下の比較の旧2行は助言の固定計測で、現行行は恒久試験と再照合した。 [旧版・上限単独変更の固定記録](https://github.com/wakairo/NewLang_Evidence/tree/b0829ed92d057be86f8b97fb1a6b39606ec06e99/advisor-probes/compiler-a7d6f11a)

| 版 | `rejoin` の要約による広い探索 | 結果 |
| --- | ---: | --- |
| `ec0fd296` | 1,000,000 | 上限で終了 |
| `ec0fd296` で上限だけ増加 | 3,323,018 | 受理 |
| `a7d6f11a` と恒久試験の候補 | 24,761 | 受理 |

`ec0fd296` の上限を増やすだけで同じ入力に証明が見つかる。配列交換で既存の要約を使えるようになったことによる探索量の差を示す。現行の狭い探索の精度拒否も残る。テストは広い試行の受理と仕事量10万未満を固定する。

## 比較のための入口

`newlangc --audit-summaries tests/p2596/S30.pank` は定義ごとに要約を作ってから、本体を用いる呼出しの検査で比較する。241試行を取得。`main` から `rejoin` に入る2試行で算術精度が不足し、`rejoin` から `field_end` に入る3試行で探索上限。比較できた範囲の不一致は0件。監査入口の拒否は行72の追加。採用の通常入口で成功した `rejoin` の要約による広い試行と区別する。

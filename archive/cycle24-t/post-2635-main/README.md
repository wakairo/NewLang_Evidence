# 第24回 #2635 採用後のmain Full

統合PR #2635は2026-12-29 11:32:46 UTCに実main `27111f448b86ae82852fa2e31ecaaccdcde38d2b` に採用された。第一親は `50a98a8584d2387f5ae328a54aac56e911d141cd`、第二親は候補HEAD `811c653588aafdac55ec95f7a3484b0eac5d5d62`。tree `fcfb10e781c0637e0b46165a1b7e89e3ca9a7d31` は候補と一致し、GitHubのファイル比較は差分0件。Git transportの `refs/heads/main` も同じSHAを返した。 [PR #2635](https://github.com/wakairo/NewLang_Compiler/pull/2635) · [Gitオブジェクトと参照の照合](provenance.json)

Fullの起動は11:32:48 UTCの実mainへのpush。固定PRの通常PR範囲と旧2版の失敗の証拠は、別に保存・復元した資料に記録した。 [固定PRの証拠](https://github.com/wakairo/NewLang_Evidence/tree/56c945988a304c7ad1e7ae3097b51e7fe2624b08/archive/cycle24-t/pr-2635)

| 自然push run（初回） | job成功 | job失敗 | UTC完了 | 経過秒 | runner秒 |
| --- | ---: | ---: | --- | ---: | ---: |
| [Compiler validation 52511603639](https://github.com/wakairo/NewLang_Compiler/actions/runs/52511603639) | 4 | 9 | 12:04:18 | 1,890 | 14,008 |
| [Production 52511603646](https://github.com/wakairo/NewLang_Compiler/actions/runs/52511603646) | 1 | 2 | 11:42:18 | 570 | 1,090 |
| 必須2本 | 5 | 11 | 12:04:18 | 1,890 | 15,098 |

経過はrun作成から最後に終わったjobまで、runner秒は各jobの開始から終了までの和。必須8件のcheckはすべて失敗で、app ID 15368と各runの実job IDを照合した。範囲を決めた11 workerの原ログは、すべて実mainのcheckout、Full、prefix `[]`。 [jobとcheckの個票](ci-observation.json)

最初の失敗はProduction f2の `p2362_arithmetic_call_diagnostic.integration`（11:38:52.7832886 UTC）。`accumulate` の最初のCHECKは終了3とstdout空の検査を通過し、stderr完全一致で停止した。先頭の `INTEGER-ARITHMETIC-PRECISION` と位置は同じで、実測には左右の範囲と結果がu32に収まる条件を説明するnoteが2行あった。固定PRのProduction両分割では同登録が一覧にあり、実行はされていなかった。 [最初の失敗とPR範囲の照合](first-failure.json)

この同じ登録1件で停止した6 workerは、GCC、GCC Release、Clang、UBSan u2、ASan a2、Production f2。Validationの集約4件とProductionの集約1件が失敗し、残りの5 workerは成功した。後続3入口と出力保全のassertへの到達は、当該登録が失敗した元runのログにはない。 [各構成の原ログ](job-log-excerpts.json) · [診断期待値の修正 #2636](https://github.com/wakairo/NewLang_Compiler/pull/2636)

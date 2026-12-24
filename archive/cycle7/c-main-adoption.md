# 第7回のmain採用

2026-12-24 00:15:21 UTCに、[PR #2471](https://github.com/wakairo/NewLang_Compiler/pull/2471) をmergeしました。実main `8b52bf68245183f78925d92160229515ab632514` の親は `103c058dc362e74732f79d1f86017387973bcdb5` と `9a483d431f39f4a5675724f19b1f47f875be832e`。tree `00b323a063e6bbb7e70a0659cbdf1a2ed89ff0a3` は審査済みHEADと同じです。旧Draft #2470のHEADは採用commitの祖先にあり、GitHubのmerge記録も同じmain SHAでした。 [Cの採用裁定](https://github.com/wakairo/NewLang_Compiler/pull/2471#issuecomment-8014183628)

- 同じ候補で通常PR必須8件と全16 jobが成功しました。 [Tの計測](t-integrated-pr/README.md)
- 独立Fが明示Returnの保留を解除しました。CHECK 27件、正常21例でGCC 14.2 strict C17 O0/O2の158実行、関連CTest 45件。実リンクの選択、確保の順序と元のgrant、元のDomainと借用wildcardの観測を照合しました。未消費の確保結果2個、Domain payloadの名前付き借用、sumの別関数への再転送は適用保留です。 [Fの報告](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8014153072) · [Fの原本と測定記録](https://github.com/wakairo/NewLang_Evidence/tree/ef7fb7c78d44b21d9d9d3a05e2c1247f34c3377a/f2467)
- 独立Rの旧STOPと到達を保持しています。#2416の native 8/10・同値対3/5は事前目標に未達で、E1bとE4bを継続します。 [Rの比較](c-independent-integrated.md) · [実装の追補](https://github.com/wakairo/NewLang_Compiler/issues/2468#issuecomment-8013974348)
- 旧C17経路を抑止すると既存35行の生成が停止します。通常登録全1,710件ではC17停止19件、生成形式またはobserverで11件の差が出ました。この35行を一般経路へ移し、既存登録の実値・解放・必要な観測が揃うことが撤去条件です。 [旧経路の比較](c-legacy-fallback/README.md) · [Cの撤去裁定](https://github.com/wakairo/NewLang_Compiler/issues/2469#issuecomment-8014912737)

実main pushのFullは両workflowの attempt 1 で必須8件・全16 jobが成功。失敗・スキップ・キャンセルは0件。GitHubの作成時刻00:15:23 UTCから最終必須job完了の00:50:02 UTCまで2,079秒（34分39秒）、全実行・集約のrunner時間18,066秒（5時間1分6秒）。実mainのHEADとFullのログを照合した。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/51471216686/attempts/1) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/51471216719/attempts/1) · [到達表 #2256](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-8014233862)

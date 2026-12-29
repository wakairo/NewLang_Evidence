# 第25回 #2638 先行候補の再開Full

先行HEADは `f315261a9081cb2e635f585e0483ab13034d4916`、基点は `34a0c9efbb37f42fcb3c612f00dcac343d179876`。2026-12-29 14:29:35 UTCに `ci-full` を付与し、14:29:55に同HEADで再開。再開後の両runは14:29:58に作成された。11 workerの原ログの実checkoutは `58df5cda93787b2429db2382770abf403b67abce`、Full、prefix `[]`。観測時の合成ref `e261adf308c4d2eed716f2baf1fdba686173f5b7` と実checkoutは、親順とtree `d3d91f23c9627a7f4dada7d78b6376625c790899` が一致した。初回openedの同実checkoutは原ログで通常PR範囲だった。 [PR #2638](https://github.com/wakairo/NewLang_Compiler/pull/2638) · [初回openedの証拠](https://github.com/wakairo/NewLang_Evidence/tree/4604232abed9d7f340432c214366a22bfcee3766/archive/cycle25-t/pr-2638-opened)

| 再開後の自然run（初回） | job成功 | job失敗 | UTC完了 | 経過秒 | runner秒 |
| --- | ---: | ---: | --- | ---: | ---: |
| [Compiler validation 52541718751](https://github.com/wakairo/NewLang_Compiler/actions/runs/52541718751) | 4 | 9 | 15:04:20 | 2,062 | 15,007 |
| [Production 52541718761](https://github.com/wakairo/NewLang_Compiler/actions/runs/52541718761) | 1 | 2 | 14:44:10 | 852 | 1,426 |
| 必須2本 | 5 | 11 | 15:04:20 | 2,062 | 16,433 |

経過はrun作成から最後のjob完了まで、runner秒は各jobの開始から終了までの和。app ID 15368と固定runの実job IDで照合した必須8件は全件失敗。実行ジョブではGCC、GCC Release、Clang、UBSan u2、ASan a2、Production f2の6構成が、同じ `p1968_guarded_narrowing_span.integration` と `p2524_checked_calls.integration` の2件で失敗した。失敗の残り5件は集約。6構成とも、失敗したCHECKの終了3とstdout空を確認し、新たな助言2行がstderr完全一致または1行の期待に掛かった。必須外の再開後早期2構成は同じ実checkoutで2/2成功。 [jobとcheckの個票](ci-observation.json) · [6構成の失敗行](first-full-red.json)

手元のGCC Release＋LLVM初回Fullは、180成功・2時間切れの182件を記録して中断。時間切れの `p1654_native_scope.unit`（90.20秒）と `p1738_guarded_scoped_helper_native.integration`（240.37秒）は、自然FullのGCC Releaseで13.14秒と57.01秒、Production f2で18.08秒と78.60秒で実行成功し、いずれも6構成で成功した。`p2362_arithmetic_call_diagnostic.integration`、`p2584_spelling.integration`、`p2584_more_findings.integration` も各6構成で実行成功。 [手元初回ログ](https://github.com/wakairo/NewLang_Evidence/blob/42e294bcff43ff24b12e743e3a3fb06d7c818ba5/cycle25/c-first-advice/local-full-first.log.gz) · [自然Fullの原ログ](job-log-excerpts.json)

# 第24回 #2636 の診断期待値修正と固定PR CI

診断の期待値を修正した固定HEADは `99342e65b241b1c3fcce623108d32b525da5f7b4`、基点は実main `27111f448b86ae82852fa2e31ecaaccdcde38d2b`。合成checkout `81e5678fc5afc1fa647213fd5d1986606de661e1` はこの順に両版を親とし、tree `32223d1aab4bf528fd7b4082a17ee4413bfdee5e` は候補HEADと一致した。変更は `tests/p2362/run.py` の1ファイル。 [PR #2636](https://github.com/wakairo/NewLang_Compiler/pull/2636) · [固定Gitオブジェクトとjob個票](ci-observation.json)

整数範囲を表示する診断に合わせ、`accumulate` と `nested` の完全一致の期待に2つのnoteを含めた。引数個数の `nested-arity` は従来の1行を完全一致で確認する。テストは各3入力を4入口で確認し、終了3、stdout空、既存の出力の保持、未作成ファイルが増えないことを検査する。有効な `guarded` は生成Cのnative実行を確認する。 [修正した回帰](https://github.com/wakairo/NewLang_Compiler/blob/99342e65b241b1c3fcce623108d32b525da5f7b4/tests/p2362/run.py)

| 自然run（初回） | job成功 | UTC完了 | 経過秒 | runner秒 |
| --- | ---: | --- | ---: | ---: |
| [Compiler validation 52513873569](https://github.com/wakairo/NewLang_Compiler/actions/runs/52513873569) | 13/13 | 12:04:27 | 1,051 | 4,296 |
| [Production 52513873697](https://github.com/wakairo/NewLang_Compiler/actions/runs/52513873697) | 3/3 | 11:51:34 | 278 | 226 |
| 必須2本 | 16/16 | 12:04:27 | 1,051 | 4,522 |

両runの起点は2026-12-29 11:46:56 UTC。経過はrun作成から最後に終わったjobまで、runner秒は各jobの開始から終了までの和。必須8件はすべて成功し、app ID 15368と固定runの実job IDを照合した。範囲を決めた11 workerの原ログは、すべて同じ合成checkout、通常PR範囲、prefix `[p2362]`。 [規則・runとjobの個票](ci-observation.json)

`p2362_arithmetic_call_diagnostic.integration` はGCCで776/943、UBSan u1で430/443、ASan a2で191/275の位置で実行され、全構成で成功した。GCCとASan a1のCLI台帳は各3,027件成功した。ProductionのPR範囲はsmokeで、両分割に同登録の一覧行があり、実行の原ログはこの3 validation構成にある。 [各構成の原ログ抜粋](job-log-excerpts.json) · [修正前の実main Full](../post-2635-main)

# 第23回 Track T　#2629 の固定照合

公開PRの候補は `56bbd418724dc7d40636aac87a86bb4fe2e93918`、tree `f717033ed1e2bf746b0bc2a06ac400ab76ff886f`。基線は `ec0fd296e54facaf55a935917cab30123d6b3306`。Actionsが実際にcheckoutした `5f9c51c39b4c82754295e01b1806bae889d45102` は第一親が基線、第二親が候補で、treeは候補と一致した。 [#2629](https://github.com/wakairo/NewLang_Compiler/pull/2629) · [第23回の方針](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8175941829) · [固定候補の指定](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8176374194)

## 公開R40とS30原本

両版のGCC 14.2 Release frontend-onlyを一つずつ実行した。ソースのcommit・tree、候補ビルドログの完了行、生成されたsource identityヘッダ、実行ファイル内のsource identity、実ファイルSHA-256を照合した。測定時の同居処理を含む各1回の値を個票に収めた。 [実行版の記録](provenance.json)

| 公開R40 | 基線 | 候補 |
| --- | --- | --- |
| 通常CHECKとC17で受理した正常・変更後の原本 | 19/20 | 20/20 |
| 受理例のstrict C17/native実値と確保・解放の一致 | 19/19 | 20/20 |
| 本来の拒否を両入口で拒否 | 20/20 | 20/20 |
| 全40本の試験経過 | 116.338秒 | 61.294秒 |

入力40本のSHA-256を公開原本の台帳と照合した。合否と先頭診断の変化はV07の1本。V07は基線の両入口で `P3-RESOURCE-LIMIT` 行435、候補の両入口で受理され、ネイティブassertと18確保・18解放が一致した。G07は両版とも受理して14確保・14解放。B19は両入口とも `FIELD-STALE-BASE` 行496を維持した。 [基線の個票](r40-baseline.jsonl) · [候補の個票](r40-candidate.jsonl) · [比較](r40-compare.json)

| 原本 | 基線のCHECK / C17 wall秒 | 候補のCHECK / C17 wall秒 |
| --- | ---: | ---: |
| G07 | 12.864 / 10.827 | 0.470 / 0.714 |
| V07 | 13.945 / 13.664 | 0.386 / 0.833 |
| B19 | 13.817 / 11.063 | 11.166 / 10.447 |
| S30 | 2.322 / 2.406 | 0.066 / 0.087 |

S30は公開の `good/S30.pank` を無変更で照合した。基線は通常CHECK・C17の両方で終了3、`USIZE-ADDITION-PRECISION` 行72。候補は両方で終了0。strict C17のO0とO2で、4欄、`red | green |  | blue` 相当の源のassert、3確保・3解放が一致した。候補の `--audit-summaries` は終了3。先頭は通常の基線と同じコード・行で、audit末尾のopen内訳は `USIZE-ADDITION-PRECISION` 2件と `PROOF-SEARCH-LIMIT` 3件。 [通常入口とnative](s30-ordinary.json) · [audit](s30-audit.json) · [公開期待値](https://github.com/wakairo/NewLang_Evidence/blob/8465a196cd44264298e57418f4b9f7125ac7482b/EXPECT.md)

## 固定HEADのPR CI

規則の必須8名に対応するcheck-run 8/8、必須2 workflowの実ジョブ16/16がattempt 1で成功した。11の選択・ビルドjobが実ログで `PR` を報告し、prefixは `p2557`、`p2584`、`p2596`。GCC Debugで `p2557_published_examples.integration`、`p2584_more_findings.integration`、`p2596_exchange.integration` が実行され成功。ASanとUBSanの該当shardにも実行行がある。GCC DebugとASan a1では全登録sourceのCLI終了コード・先頭診断の照合が各3,009本成功した。 [チェックとジョブの時刻](ci-observation.json) · [checkout・範囲・試験の原ログ抜粋](job-log-excerpts.json)

| Workflow | 区分 | 成功job | 作成から最終job完了 | runner秒の和 |
| --- | --- | ---: | ---: | ---: |
| [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52462222767) | 必須 | 13/13 | 783秒 | 3,861 |
| [Compiler frontend/C17 reference](https://github.com/wakairo/NewLang_Compiler/actions/runs/52462222671) | 必須 | 3/3 | 150秒 | 205 |
| [Compiler early coding GO](https://github.com/wakairo/NewLang_Compiler/actions/runs/52462222689) | 必須外 | 2/2 | 301秒 | 350 |
| [Track T candidate](https://github.com/wakairo/NewLang_Compiler/actions/runs/52462222847) | 必須外 | 4/6時点 | 06:27:07 UTCに進行中 | 観測継続 |

必須2 workflowは06:10:55 UTC作成、06:23:58 UTCに最終jobが完了し、runner秒の和は4,066秒。Track T試行の完了済み4 jobの実ログは同じcheckoutとPR選択を示した。06:27:07 UTCの観測ではTrial ASanとTrial UBSanが継続し、作成から15分を経過していた。

## 入力と証拠の復元

R40の公開元、入力manifest、既存ネイティブオラクルの復元は第22回の固定手順を使う。ここにある `measure-public.py` を復元した `r21` と同じ親に置き、各固定Releaseに `python3 measure-public.py NEWLANGC r40 RESULT --native --jobs 1` を実行する。S30の原本は `8465a196cd44264298e57418f4b9f7125ac7482b:good/S30.pank`。`s30-controls.py` に計測器、原本、既存の `r21/tools/count_alloc.c`、基線と候補の実行ファイル、出力先を渡す。各入力の復元・照合後に実行する。 [第22回の公開復元手順](https://github.com/wakairo/NewLang_Evidence/blob/ea8f23322062613cf0fcdd9a7d8a2ec60e0ebad9/archive/cycle22-t/baseline-preflight/README.md)

判定範囲は同じハッシュの公開R40とS30原本、固定HEADで実行されたPR CI。元の43,269本全件の観測は第22回の固定候補資料にある。 [この保存物のmanifest](SHA256SUMS.tsv)

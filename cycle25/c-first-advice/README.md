# 第25回、初回診断の助言の実測

| 固定項目 | 値 |
| --- | --- |
| 基線Compiler | `50d290adcf5f10e3f7ff2edcc987322e85f63063` |
| 診断候補 | `1788a6349493dbaa3c07483210b29577930d71b3` |
| 基線CLI SHA-256 | `967d0a9b192ad43b2595e3302524ef54b213eec4dbcda97002f2d8a094ebfa0d` |
| 候補CLI SHA-256 | `c4f6c9c9f9a30f05fec0500888f88b37da95fe78782d8d2f342900c87a73c254` |
| ビルド | GCC 14 Release。候補の構成は curated LLVM 23.1.3 付き |

`archive-refs.tsv` の公開R原本11枝にある `.nl` と `.pank` をGit blobで重複排除し、`inputs.tsv` の1,232本で比較した。どのCLIでも、受理582・拒否650。既定の終了値と先頭診断の文字列に差はなかった。助言の調査は、先頭エラーから3行以内の `note:` を数えた助言役の手順に対応する。こちらの入力固定と助言役の657拒否標本の分母は異なる。 [助言役の測定手順](https://github.com/wakairo/NewLang_Evidence/blob/a3ea17b331827ed499922cec0347e6392d6b41a2/advisor-probes/compiler-27111f44/tools/tm.py)

| 構成 | 先頭3行以内にnoteを出した拒否 | subprocess経過時間の和 |
| --- | ---: | ---: |
| 基線の既定 | 44 / 650 | 332.43 s |
| 候補の既定 | 218 / 650 | 308.90 s |
| 基線の `--errors=some` | 588 / 650 | 415.49 s |

基線の `--errors=some` にだけ数えられた370件を再実行したところ、370件すべてが「その関数の残りを調べなかった」等の探索状況だけだった。旧 `--errors=some` の先頭の助言は今回の候補の既定に揃った。上の時間は他Trackとビルドを並走した同一環境の2ワーカーによる経過時間で、単離した性能試験ではない。

出力に差が出た先頭診断15コードを `tests/` で固定文字列検索し、380ファイル・163直下ディレクトリを照合候補として列挙した。前回の `tests/p2362/run.py` も含まれた。候補の重点実行では診断の位置・拒否コード・既存注記・新しい助言の完全一致と、4入口での出力保全を確認した。

再現には各行のcommit・pathからblobを照合し、`<blob>.nl` として一つの入力ディレクトリに置く。`measure-first-advice.py BASE CANDIDATE INPUTS OUTPUT` で全件比較し、`classify-some-notes.py BASE INPUTS OUTPUT CLASSIFICATION` で差の理由を追加確認する。

## 最終候補の手元Fullと代替

`f315261a9081cb2e635f585e0483ab13034d4916`、tree `d3d91f23c9627a7f4dada7d78b6376625c790899`。GCC14.2 Release＋LLVM23.1.3で全targetのbuildを完了。手元の全1,477登録は、他の固定版のbuildと同じ4 CPU環境で並走した。 `p1654_native_scope.unit` は90.20秒、 `p1738_guarded_scoped_helper_native.integration` は240.37秒の制限で停止した。初回は182件の結果が出た時点で中断（成功180、時間切れ2）。どちらも名前付きのC17とnativeを繰り返す既存試験。元ログを上書きせず、最終HEADの採用前の全件は既存 `ci-full` の自然CIに回す。

初回の並走を止めた後、同じHEAD、同じLLVM付きGCC Releaseビルドと標準の試験制限のまま、2件だけ1 workerで再実行した。 `p1654_native_scope.unit` 40.16秒、 `p1738_guarded_scoped_helper_native.integration` 154.12秒で両方成功。中断前の全件ログと、再実行のJUnitを区別して保存した。

`p1654-source-and-observations.tar.gz` は初回停止と再実行の入力・生成C・個別コマンド・終了値・出力。実行ファイルは `local-final-cli.sha256` と `local-build-options.txt` の固定情報から再生成できる。

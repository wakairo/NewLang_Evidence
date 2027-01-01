# NewLang 独立検証 Track R 第33回

実行時に選んだ所有者を一度だけ終えることを、正例18題（`ptr` と `HeapArray` の36本）と負例12題で確かめました。測定対象は開始版 `a674fc068420426734ee92a248e8a60274f27a66` と RELEASE 版 `5b1a13b0d576dbe0fb5e7d7ac7816371c889e1e4` です。[比較結果](https://github.com/wakairo/NewLang_Compiler/issues/2664#issuecomment-8275975059) · [C の最終裁定](https://github.com/wakairo/NewLang_Compiler/issues/2664#issuecomment-8276038054)

## 固定した入力と測定ログ

- [track-r33-v1.tar](track-r33-v1.tar) に事前固定した48本のソース、期待値、仕様根拠を収録しています。
- [track-r33-v2.tar](track-r33-v2.tar) は errata E3 に沿って、正例の観測結果を返す数値変換だけを訂正した版です。所有権の操作、制御の流れ、期待する実行値と解放順、負例は同一です。[訂正の記録](measurements/repair-v2.json)
- [集計](measurements/summary.json) にコンパイラ2版 × 入力2版の全ケースの結果があります。[測定ログ](measurements/case-logs.tar.gz) にビルドログ、コマンドと終了状態、標準出力・標準エラー、負例で保持された出力を収録しています。
- RELEASE 時に追加された errata E9 に該当するケースはありませんでした。[仕様差分の確認](measurements/canonical-review.txt)

訂正版では、開始版の `ptr` 14/18本と `HeapArray` 18/18本が通過しました。RELEASE 版では各18/18本が通過しました。開始版で拒否された `ptr` のループ4本は、`P13-JOIN-PRECISION` のため実行に到達しませんでした。RELEASE 版では確保失敗を含む各312試行が通常実行・ASan・UBSanで通過しました。負例12題は両版で目的どおり拒否され、既存の C ファイルとヘッダーは保持されました。

## 再実行

Linux 上で Bash、CMake 3.28以上4.0未満、Python 3.12以上、GCC と GNU リンカー、Make、curl、tar、sha256sum を使います。測定時は CMake 3.31.10、Python 3.12.14、GCC 14.2.0 を使用しました。スクリプトは指定した2つのコミットのソースを取得し、`NEWLANG_FRONTEND_ONLY=ON` で `newlangc` をビルドします。

このディレクトリで次を実行します。出力先には新しいディレクトリを指定します。CMake の実行ファイルを指定する場合は `R33_CMAKE` に絶対パスを設定します。

```sh
sha256sum -c SHA256SUMS
./reproduce.sh r33-rerun
```

再実行の集計は `r33-rerun/summary.json` に出ます。アーカイブの目次は次のコマンドで確認できます。

```sh
tar -tf track-r33-v1.tar
tar -tf track-r33-v2.tar
tar -tzf measurements/case-logs.tar.gz
```

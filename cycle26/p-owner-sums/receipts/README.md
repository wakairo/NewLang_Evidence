# 第26回 Track P 復元照合

4回とも対象資料を別の Git HTTPS sparse clone で取得した。各ログ冒頭は取得したコミット。配布ファイルの SHA-256 manifest を全行確認し、該当のアーカイブ中にある原本と最初の停止や C17 の実bytesを作業時の記録へ照合した。

- e2 `a3d3960e779c0cfe69cd9d8ae6ccf6c714ce9010`。11件、原本3形と最初のCHECK/C17・指定出力・status。
- 追加variant `0bf2e309fed63485c85f7cd78d74831a24971030`。14件、原本4形と生成C、条件付き結果の最初の拒否。
- 既知返却 `45819b5ef393a395634ea806db0b253219b6817e`。16件、原本3形、既知条件の生成C、未知条件と直接falseの停止、09のC17停止。
- 実確保の結果 `5d73796df8ce6bd8738a1513bed0a5369e43b23d`。22件、原本4形、09生成C、10/13・異なる名義と外側効果の停止、逐次処理の生成C。

Compiler の公開審査ref `cycle26/review-fallible-owner` の `cbb8e8b079eebb548131360d2cd2d3d093bbd01b` はTrack Cもリモートで照合。各固定checkoutと元ファイルを保全した。

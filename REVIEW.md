# 第29回 Track F #2270 の残る二条件

固定実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb`、tree `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2`。**合流後に代表値だけで許可しないことは、指定した固定経路で確認。公開前認証は固定4行のうち3行で試験した境界の省略を検出し、合流後の結果の公開検出は保留。** [固定判定条件](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8215837303) · [先に掲載した#2649採否](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8216061702)

## 合流後の許可根拠

- 真正な左右の入来辺を持つ同一ownerの対照を二方向で確認。左右ともpackage 3/backing 1の同じ代表値を持つ。 `owner_choice_frame` では両腕が元の選択とpeerの終了を独立に照合し、 `nl_h_owner_select` は選んだ腕の再実行を記録。後続の `binding_use` の実際の許可にも、その入来元を記録した。独立登録・CHECKした別履歴、同一数値の別腕は既存読取り器で拒否を再現。
- 早期Returnと通常腕を混ぜ、typed receiverへの通常直接呼出しまで追加した。固定経路の早期側は、IF正常結果の代表値がpackage 7/backing 2でも、実際にReturnする側はpackage 3/backing 1。同じ3/1の `binding_use` から `owner_entry` に達し、root/incarnation/backing/Domainは12/15/1/1。正常側は実値7/2を受け取り14/17/2/1を照合した。実行の解放順はそれぞれ `F2 F1`／`F1 F2`。これは固定の許可経路の観測であり、公開認証全般の結論は次節に従う。 [左右・代表値・最終許可の対応](results/authorization.tsv)

## 公開前認証の4経路

| 固定行 | 省略対照 | 検出結果 |
| --- | --- | --- |
| 通常の結果 | `relay` のBODY commitを省く | 通常CHECK・名前付きC17で終了3/`P3-INTERNAL`。元の版は両入口0 |
| 実world付き結果 | entryの `grant_result` sealを省く | 7/7で通常CHECKは0、名前付きC17は1/`V0-C-EVIDENCE`。第28回の結果を再現 |
| 早期退出 | 既存のexit unionを保ち、実腕のexit projection記録を省く | 名前付きC17は4/4で4/`V1-BACKEND-UNSUPPORTED`。通常CHECKの2/4は省略へ到達して0、残り2/4は射影記録に未到達 |
| 合流後の結果 | 選択記録を省く8例と、真正な反対腕番号を渡す4例 | 各例の両入口0、生成Cのバイト列も一致。試した経路ではこの差を公開前に検出できず保留 |

最後の試験は `source_owner_choice` で記録へ渡す腕を切り替えた。実際に選んだbodyの再実行と入来辺自体は保った。これらの対照は通常ビルドと分離し、各省略に到達したことをログで確認した。拒否された名前付き出力の保全を確認した。 [到達・診断・省略対照](results/omissions.tsv)

GCC 14.2／CMake 3.31.10、Release frontend-only。18本の先行固定対照を再実行し、通常CHECK・名前付きC17で10受理／8拒否、通常nativeとASan＋UBSan各54/54。同じownerと混在Returnを含む新しい陽性6本は厳格C17 O0/O2の通常・ASan＋UBSan各36/36。初回native行列は期待ファイルの項目形式が旧runnerと合わなかったため、期待したトレースを変えず配列へ直して再実行し、初回ログも保存した。無改変版と読取り版の診断・生成Cは一致。競合拒否は既報を維持し、現行固定mainの出力も再確認。旧 #2201 固定12件の履歴上の `NOT_RUN` は維持。LLVM、全CTest、未指定のworld／合流の一般化は未確認。 [原ログ](results/raw-logs.tar.gz) · [再現手順](REPLAY.md)

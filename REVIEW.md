# 第30回 #2270 合流後の結果の公開前判断

**判定は整理。** 選択記録が存在する場合には出口の一般走査を省く。既に個別の選択経路で検査したことを示す印として使うため、記録の整理ではこの挙動と独立した公開前の検査を維持する。腕番号・再実行BODYを取り出す経路は、固定ソースの生産呼出しと実測の双方で確認できなかった。観測した通常経路で追加の腕番号照合を要求する根拠は得られなかった。初回判断は助言資料を読む前に固定した。 [初回判断](FIRST-JUDGMENT.md) · [第30回C依頼](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8219039105)

- `source_owner_choice` は両腕の元資源と責務を `owner_choice_frame` で照合し、実際に選んだ腕を再実行する。`owner_function_result` は実結果・Returnでの退出集合または通常tail・元資源のframeを改めて照合し、`walk_body` がBODYを登録する。混在Returnの早期側では正常結果の代表7/2から実結果3/1を選び、BODYにも実3が登録された。通常側は実7/2だった。C17入場では認証済みentryのworldとBODYを照合し、通常IFでは `nl_h_custody_normal_if_edge` を用いる。真正な別腕と独立した別履歴は数値IDが一致しても交差照合を拒否した。 [意味検査のソース](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/src/semantic_check.c) · [観測表](results/observations.tsv)
- `nl_h_owner_replay` の224回の参照はすべて存在確認で、値の読出しは0回。確認用コピーで記録の省略と真正な反対腕番号の代入を各8入力×2入口で行い、変更点への到達、実結果の照合、BODY登録を観測した。省略時は一般の出口走査への到達が延べ340件。両対照で受理と生成Cは一致した。対照のCは実行していない。 [対照表](results/controls.tsv)
- 通常版の通常CHECKと名前付きC17は双方10受理と6拒否。責務残し、合流不一致、別Allocation、移転元再使用、開いたloanとの競合を目的診断で拒否した。既存出力の内容・inode・更新時刻、新規先の非生成を全拒否で確認した。GCC 14.2.0 strict C17のO0/O2、ASan＋UBSanのO0/O2とも実行は各58/58。公開p2199の8入力を所有者view試験で再確認した。 [原ログ](results/raw-logs.tar.gz)
- 初回判断固定後に助言資料を読み、選択記録の値の利用について一致を確認した。追加の公開派生対照では、一時Domainの作成終了と、相手のrawを型付きにしてから解体・返却する二つで、専用経路の `owner_choice_frame` が `valid=0` を返し、その専用経路のBODY登録はなかった。通常CHECKと名前付きC17はともに受理し、C17入場でworldを観測した。確保と解放を挿入した対照は当該検査に到達しなかった。これは専用経路の適用条件の観測であり、公開拒否の例は得られていない。派生対照のnative実行は今回の対象外。 [助言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8218907326) · [派生原本](extra) · [実測表](results/frame-results.tsv)
- 初回試行では観測器が文脈更新前の関数名を更新後に読んだため一部ログの復号に失敗した。読み取り先を安定した数値IDに直し、全対照を再実行した。通常版のソースとビルドには変更を加えていない。本アーカイブは再実行後のログを収録する。 [再現手順](REPLAY.md)

固定main `e165edcdaee105632f821ff88d74baec78dddc5b`／tree `4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c`。先行3行の判断、競合拒否の既報、旧 #2201 の履歴12件の `NOT_RUN` を維持する。最終候補の採否と #2270 全体の判断には、その候補の独立審査を要する。 [第29回の固定結果](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8216527210)

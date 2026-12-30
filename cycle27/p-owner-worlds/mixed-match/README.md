# 第27回 混在する所有者MATCHの固定候補

Compiler `3e45dffa958d2db893b1f6a4554e1435d24bbeea`、tree `1f50753562bac78b773376bbb3839d562b670976`。親は公開済み #2646 の固定 `557e84431a1cc651b0e451183433fa53c7e5d4ed`。GCC14.2 Release frontend、CLI SHA-256 `58998578e266eeb4e03b4d4cef586e61623b2dc091eadb64086e142f96d54dce`。#2646の公開HEADを変更せずに測定した。

既存のMATCH合流へ唯一の通常辺だけを渡し、元ownerの終了、外側の可用性・frame・現値のimportを従来どおり検査する。各腕のReturnは登録済みの射影で一度だけ関数出口へ渡る。関数境界でkind、target、型を確認し、その後に通常の結果と各Returnの呼出し元への効果を照合する。生成Cは既存の実tag分岐と発行済み証拠を使う。

基点では、空腕Returnの固定入力、両向きのReturn、外側の可視な書込みと外側Domain貸出しを持つ対照が `CUSTODY-MATCH-CONTINUATION` で停止した。書込み対照の予備生成では構文を修正し、比較には修正後の固定源を使用した。候補はこれら、正常2腕、両腕Return、通常腕内にも別の実Returnを持つ対照の計11形を通常CHECK、指定先C17で受理した。

GCC14.2／Clang23.1.3、strict C17、O0/O2、通常／ASan+UBSan、各実確保の失敗を含む224のnative観測が成功。外側の実Domain貸出しは両早期退出と正常辺の後で同じ現値を読める。呼出し元への外側書込みは結果値と組にしてassertした。元のownerを閉じないReturnは `P5-SCOPE-OBLIGATION`。早期Return側の書込みで後段加算の前提が崩れる両向きと、通常腕内の別Returnだけが前提を崩す例は `INTEGER-ARITHMETIC-PRECISION`。4拒否の名前付き出力は保持した。追跡3,042/3,042。登録済みの助言比較（ptr18、HeapArray18）と負6の両入口と診断は親と全行一致。既存期待の変更と新規 `.nl` は0。GCCとClangのholding sanitizerも成功した。

別の計装用Debug frontendでは4対照の全てで `normal=1 changed=1 join_receipt=1 world_sealed=1`。終端腕が持つReturnと、通常腕内の条件付きReturnを含め、実退出の個数だけが親へ射影された。生成Cは通常Release CLIと4/4バイト一致。計装差分はこの測定専用。公開、独立F、Full CIの裁定はCが担当する。

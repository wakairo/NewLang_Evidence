# 第27回 実行時の所有者返却と反復の固定対照

実行時IFのCompiler差分は `d9f66c465cbbd05105332e8cfe526136a16fe72e`、tree `89ccd2ae3ecdb63607823d01208e30ff0deb495b`、親 `2767b18b28394af534178c35de4a002e5af456a2`。固定CLI SHA-256 `6f65d1b2f4cf8b7b1a6b004eb7fee0a4acb239cdfbad366dba07da5dbc273a29`。実験フォルダの先行4差分とCopy payload 07・IF・04を統合した `c486ec48a4de438811cf6f4a381a9c64aaa3ee65`、tree `e62a0999c6958d140b729ae9f90c895958fab9f1`、固定CLI SHA-256 `296e838d87028671f987870499d3c54b1f2e74fff1bd7a843ce3fe407c4efabe`。GCC14.2 Release frontend。完了判定はCが管理する。

統合版は台帳5行の6入力とMの独立7入力でCHECKと名前付きC17とも成功。助言原本18組で ptr 13/18・HeapArray 17/18。両側が選択済み17組で ptr 12/17・HeapArray 17/17。ptr側の08、09はP13、12、14はP8、16はALLOCATED-RETURNで停止。追跡3,042/3,042。GCCとClangのholdingを通過し、Clang側はASanとUBSanも計装した。

IFで元の型付き領域を返す辺には入口の同じroot世代・Allocation・Domainを要求する。他辺がその元を終了したことと、返却した一組の責務を取り除いたあとに残る全体の一致を照合する。失敗側のCopyスカラーは実tag固有で、所有権は供給しない。double、drop、別BackingRegionはCHECK拒否、C17の既存出力は保持。別入力の「誤assert83」を保つ助言原本は通常と両入口で測り、最初の確保を失敗させた実falseの実行は値83/9を区別する公開原本由来の別対照で検査した。GCC14.2／Clang23.1.3、strict C17、O0/O2、通常／ASan+UBSan。IF固定差分と統合版でそれぞれ136の値・実確保と解放順。

04はループからの有限なdirect発行関数が戻す元grantを、その反復の受け手が閉じる。既存ループの貸出しと退出検査を適用する。固定04、実Break、明示Return、無関係な外側の実Domain loan保持の4形で112 native。Continueに未消費のownerを残す対照はP5-SCOPE-OBLIGATION、C17の指定出力保全。

`production-first-scale.tsv` は固定基線と統合候補に同じ1–3×2配置×2所有者を各7回交互投入した中央値。候補のptr同時1/2/3は全て許可。時間4.56/11.89/12.77ms、RSS 3476/4244/5088KiB。逐次は7.46/7.10/10.41ms、3476/4244/5132KiB。ホスト負荷下の実時間であり、試行のuser/systemとRSSも保存した。元の基線同時2/3は精度拒否。

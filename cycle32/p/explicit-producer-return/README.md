# 第32回 e7の明示Return

#2659の固定HEAD `433eedfc28f57312f1c04fab7fe5f99aa011eb0f` に1コミットを加えた。#2661の固定HEAD `153e374e3817baf7fd973155c5ed95f81e603bf3`、tree `0bee9c65e8e351f95386f3d0c9a66a3dceb85c17`。#2660の固定HEADはこの作業で変更していない。 [Draft #2661](https://github.com/wakairo/NewLang_Compiler/pull/2661) · [固定差分](explicit-producer-return.patch)

唯一の正常退出を記録した関数所有のexit state、正本関数ブロックの終端Return、同じ実値を作った通常の登録済みproducer callを対応させる。通常tailのproducerと同じ、旧formalの全責務が終わったことと、新しい結果のlive root、世代、Allocation、LifetimeDomainの関係を要求する。条件腕内のReturnや複数の退出は、この追加範囲に入らない。

- Fの公開15対照に、GCC 14.2のRelease frontendを使った。基線側は#2659の親 `7ef06944891ae0a125a6722e647585b17fc42e1f` で作成済みのバイナリで、固定baseとの差分は完成判定文書の4行だけ。 [固定baseとの比較](https://github.com/wakairo/NewLang_Compiler/compare/7ef06944891ae0a125a6722e647585b17fc42e1f...433eedfc28f57312f1c04fab7fe5f99aa011eb0f)
- 判定が変わったのはFの明示Returnの正例1本。CHECKとCライブラリ生成が成功し、入力1と7を3確保の全8成否組に通した。返る値0/7と、旧元の解放後に新元を確保し最後に解放する実際の列をGCC厳格C17・ASan＋UBSanで各16/16確認した。実行ファイル入口の派生は両構成で終了0。 [Fの公開原本](https://github.com/wakairo/NewLang_Evidence/blob/a73a85171ac9dd129ae2497482441fd9887a3741/inputs/producer-explicit-return.nl) · [Fの再現器](https://github.com/wakairo/NewLang_Evidence/blob/a73a85171ac9dd129ae2497482441fd9887a3741/tools/controls.py) · [基線](f-baseline.tsv) · [候補](f-candidate.tsv) · [native原ログ](producer-native-logs.tar.gz) · [実行ファイル](explicit-main-native.txt)
- 条件腕内と複数退出、旧formalを残す場合、Return式で別の束縛を参照する場合は従来どおり両入口で拒否し、既存のC/Hを保全した。別の束縛のケースでは、直接のproducer call以外へ追加の根拠を流用しないことを確かめた。 [追加対照](edge-controls.tsv)
- 公開114本でCHECK/C17の終了コード・先頭診断・既存の記名出力を比較した。受理側C/Hも、ライブラリ先頭のコンパイラのソース識別コメントのハッシュ以外は一致した。公開原本と連続選択4本は先行のe7表にあるSHA-256と一致させてから実行した。 [比較表](public114.tsv) · [比較器](compare-public.py) · [前回の入力一覧](../producer-exit/candidate.tsv) · [公開原本](https://github.com/wakairo/NewLang_Evidence/tree/acbe556e92a86a170172242c49b6c2cc7a7bcfcc/advisor-probes/compiler-e3295614) · [連続選択4本](https://github.com/wakairo/NewLang_Evidence/tree/26329a7cf798796f1bde2c7a79e1932edfc4860a/cycle32_m/observed/sequential)

d4/s5が必要とする、別関数から返る所有者をcallerの後続端末まで追う仕事は別に記録した。独立審査、Rの固定計測およびmainへの採否はCの記録を参照する。 [別関数の退出観測](../paired-post-observation/README.md)

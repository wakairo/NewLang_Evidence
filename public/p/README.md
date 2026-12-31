# 第32回 Pのproducer退出の部分候補

基線は `e32956140c001e4dcfa0234479d8ddaab4a70ba9`。部分候補は `7ef06944891ae0a125a6722e647585b17fc42e1f`、tree `fbef9472ef1ea40f08cec9ac9b17d141b2670e36`。GCC 14.2.0 Release frontend、固定 clang-format 23.1.3。 [部分Draft](https://github.com/wakairo/NewLang_Compiler/pull/2659) · [本線 #2657](https://github.com/wakairo/NewLang_Compiler/issues/2657)

## 実装と対象

既存ownerの終了チェックを先に行う。正常な関数出口では、関数ブロックの通常列で実行した登録済みcallと、その実calleeが発行した結果を照合できる場合に、新しいproducerのownerを運べる。結果のAllocation、領域、LifetimeDomainが関数内で得たもので、ptrが指すrootと世代が現在の実結果と一致することを要求する。仮定のroot、定義モデルの領域、各IF腕の検査やreplay中だけの呼出しは根拠にしない。正常出口から直接返す形と、束縛を介して同じownerを返す形を試験した。

114本の基線対照は公開110本と、Mが別に作った定数条件の4本。e1/e2/e5/e7/e8の5本は通常CHECKとC17の双方が `CUSTODY-RETURN-ORIGIN` から成功に変わった。残り109本は両入口の終了値と最初の診断が一致。Deferredのe3は拒否を維持。e1/e2/e5/e8はこの原本の具体的な呼出しを通った結果で、実行時条件の一般化の分母に入れない。 [基線](baseline.tsv) · [候補](candidate.tsv) · [原本](https://github.com/wakairo/NewLang_Evidence/tree/acbe556e92a86a170172242c49b6c2cc7a7bcfcc/advisor-probes/compiler-e3295614) · [Mの入口再現手順](https://github.com/wakairo/NewLang_Evidence/blob/2ffb4a111fe0500118b966a83b485b4d252d1f5a/cycle32_m/replay.py)

5本について通常1回と4番までの確保失敗、厳格C17とUBSanの50回を照合した。e7は旧元を終了してから次のownerを求める。ほか4本は先に二つを求め、選ばない方を先に終了する。既存のholding試験に正常2形、旧元の閉じ忘れ、腕の中だけのproducerを足し、GCC通常とUBSanが通った。両負例で記名C出力を保全した。 [実行個票](native.tsv) · [再現コード](replay-native.py)

## 残る一般化

未知の実行時条件に対し、別の生存rootを運ぶ両正常腕を一つの結果の由来として保存する仕組みが必要。`nl_h_custody_normal_if_edge` は既に実腕とその結果を照合し、C17のselectionは実行した腕から一つの実値を運べる。残るのは、片方の実rootを共有worldに流用せず、評価済みの条件辺と各元・終了済みのpeerを同じ結果位置へ結び付け、後続呼出し・scope・後退辺での権限を同じ事実で検査すること。 `nl_sem_same_continuation` は、各辺が運ぶownerの責務を比較用cloneに射影した後の周辺フレームの比較に使える。比較用の射影自体は所有者を閉じた証拠にならない。 [Mの合流レビュー](https://github.com/wakairo/NewLang_Evidence/blob/2ffb4a111fe0500118b966a83b485b4d252d1f5a/cycle32_m/SUMMARY.md#2657の実装レビュー二つの正常腕が別の既存ownerを返すif)

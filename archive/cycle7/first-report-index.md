# 第7回の第一報に使う証拠

## 原本を先に固定したことで見えたこと

- #2448 の同じ18例は、基線の1例、段階Aの5例、段階Bなどを採用した後の17例が結果まで一致した。段階Aで確保個数による早い停止が減った時点でも、17例が動いたわけではない。 [1→5の採否](https://github.com/wakairo/NewLang_Compiler/issues/2448#issuecomment-7985918924) · [17/18の到達表](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7993781091)
- 5〜6回目を含む同値対の集計は16から33/35になった。正例が値まで一致した数と、仕様上拒否すべき操作が目的の検査に到達した数を、各原本で読めるようにする。 [到達表](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7993781091)
- #2453 の既知対照は4/4だった。別に固定した18件では10/18で、検査の選び方の見直しにつながった。変更後は事前に定めた最初の20件で19件、Fullが検出した全40件では35件。Fullでも検出できなかった4件と、見逃し事例の追加後に起こる選択の変化を個別に記録する。 [初回の独立評価](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-7992911746) · [再評価と採用](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-7997581368)
- #2456 では、リンクを合流させる試作の比較で、名前付き19件がすべて揃っていても、特定の分類誤りはそのうち3件しか見つけなかった。試料の種類で何を観測できるかが分かり、合流後に候補全体を確かめる実装単位を選んだ。 [B の試作結果](https://github.com/wakairo/NewLang_Compiler/issues/2456#issuecomment-7987662700)

## 第7回の基線

- [既知の実用例の基線](c-baseline/README.md)では、直接形とヘルパー形が成功時・確保失敗時の実行まで達し、関数の原形が署名で止まった。
- #2416 の公開縮小例は R1 が確保結果の束縛、R4 が sum の宣言で停止。M は選択済みの仕様内と確認し、N4 は目的の検査に達していないと裁定した。 [公開縮小例](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-7934709071) · [M の照合](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8008901267)
- 独立 R の初回は試料の凍結前に入力隔離の逸脱を検知して停止。新しいセッションは、ビルド手順を含めた専用 Issue の本文と固定仕様を入力にする。 [元の停止記録](https://github.com/wakairo/NewLang_Compiler/issues/2462#issuecomment-8008939804) · [後継 ISSUE](https://github.com/wakairo/NewLang_Compiler/issues/2466)
- 後継 R は候補の公開前に8入力と予測を凍結した。固定 main の初回では R-F01 が CHECK の `PRODUCT-MEMBER-TYPE` で停止した。C は元の予測と結果を保全し、同じ対象で未測定の7件を続けると裁定した。 [FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8009229141) · [最初の基線観測](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8009590655) · [続行裁定](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8009757864)
- B の再構築集合では4,000行を固定し、原本のある3,837件を照合した。固定 main の正例 native 到達は670件、拒否期待1,199件のうち目的診断は137件。以前の C と拒否期待に40件の差があり、元の集合との行別一致は未確認。 [段階Cの比較基線](b-join-baseline/README.md)
- T が旧見逃しに対応する5登録を現行 GCC Debug で実行し、正常版で5/5を確認した。現行 GCC の選択にも5登録が入る。旧不具合が Full で検出された記録は採用前のもので、今回の正常版計測とは観測条件が異なる。 [採用前の固定記録](https://github.com/wakairo/NewLang_Evidence/tree/8b915455241cffc2908f542c306b257127c23ff3/archive/cycle6-ci-hidden-2) · [現行の選択監査](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703)
- F は通常関数の候補公開前に、実引数・元の責務・実操作・正常と失敗の各出口が同じ source と実状態に対応する条件を記録した。候補差分での実装確認は後続。 [F の固定基線](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8009519753)

## 追加で切り分けた差

- B は旧審査と同じ段階Bの固定頭でも、現存する再構築集合を再測定した。現 main と4,000行全20列が一致し、旧審査との拒否期待40件差と目的診断3件差をコンパイラ頭の差では説明できなかった。 [段階Bの再測定](b-stage-b-replay/README.md)
- 独立 R の基線8件は CHECK まで実測し、受理期待6件の C17・native と、拒否期待2件の目的診断は未到達。FIRST と同じ入力・期待値を候補の測定にも使う。 [8件の独立観測](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8009899146)
- T の旧見逃し12は、現行版で確保失敗時の診断、receipt の未発行、状態の保全、再試行の成功を確認した。旧故障版での資源状態は未計測で、影響と重大度は未確定。 [T の見逃し調査](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703)
- C の公開縮小 R1–R5 は候補で全件 native に到達した。R1 の移転間に別評価がある形、R4 の `Ticket` の関数移転と借用 match などに実装残件がある。独立原本15例の結果は候補を指定して測定する。 [公開縮小例と仕様例の照合](https://github.com/wakairo/NewLang_Compiler/issues/2468#issuecomment-8010959105)
- 固定の通常関数候補では、元の関数形、直接形、helper 形、中間形の4ソースで実値・解放列の56観測が一致した。全件回帰で専用の所有者引き継ぎを検出して修復し、1,706件と別構成2件が成功した候補で独立測定へ進んだ。Domain 借用の明示引数と中間関数の定義数も記録した。 [通常関数の証拠](c-call-5377f2/README.md) · [借用の計数](c-call-6ff274a/README.md)
- 最初の通常PR #2470 では必須8件・実16 job がすべて通り、経過6分44秒・runner合計32分45秒だった。直前の main Full は経過36分15秒・runner合計4時間42分21秒。 [PR の固定計測](t-first-pr/README.md) · [main Full の計測](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703)
- 独立Fは、公開された資源解放例の末尾式を等価な明示 Return にすると、固定候補で CHECK の後に C17 生成が止まると確認した。C が同じ2形を再現し、#2470 の採用を保留した。 [F の所見](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8012322998) · [C の裁定](https://github.com/wakairo/NewLang_Compiler/pull/2470#issuecomment-8012368270)
- 独立Rの固定候補8件は、基線と同じ場所で CHECK に停止した。公開原本による動作確認と、別著者のプログラムが実際に到達した層を別々に記録する。 [固定候補の独立実測](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8011975725)

## 統合候補で確認したこと

- 統合候補 `9a483d43` は明示Returnの2形を含む4ソースでC17・実値・解放列の80観測を照合した。段階Cの先行候補で全件回帰が見つけた正常ループの停止も、同じ登録で修復を確認した。全1,710登録のうち、1,709は同一構成の全件実行、残存出力で起動できなかった1件は個別実行で成功。 [統合Draft #2471](https://github.com/wakairo/NewLang_Compiler/pull/2471) · [全件と個別の生ログ](https://github.com/wakairo/NewLang_Evidence/tree/cdc88040eaf3589049c05a39a692412580b1bcdc/cycle7/track-p/integrated-return-loop)
- 固定4,000行は native 670→805、目的診断137→187、拒否期待1,199件をすべて拒否。C17とnativeに達した既存670件では生成物と出力が一致した。旧経路の出力を止めた比較でもこの集合同士は全行・全列で一致した。公開heap/linkを使った別測定が、旧経路の撤去条件を与える。 [段階C](c-stage-c-6f14dd49/README.md) · [旧経路の比較](c-legacy-fallback/README.md)
- 独立Rは #2416 の15例を固定mainで再測定し、native 7/10、同値対3/5、目的診断4/5、誤受理0/5を確認した。統合候補のRELEASEは8例と15例の原本保有者へ別々に出した。 [15例の基線](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8012556695) · [統合候補の公開記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8013635782)
- 段階Bの再測定で目的診断137のうち、単一の期待ラベルは134件（Domain 69、stale 65）。残る3件は `domain+stale` の両方が期待され、Domainの診断が最初に出ていた。現存台帳の拒否期待1,199と旧集計1,159の行別照合には旧台帳が要る。 [ラベルと第一診断の計数](b-stage-b-replay/cohort-accounting.json)
- 統合Draft #2471 の通常PRも必須8件・全16 job成功。固定HEADで5分23秒、runner合計28分49秒を計測した。 [統合PRの固定計測](t-integrated-pr/README.md)
- 独立Fは明示Returnの保留を解除し、リンクの二つの実候補と貸出、確保結果の評価順、元のDomainを照合した。Cは検証した範囲の #2471 を `8b52bf68` に採用した。実mainのFullは必須8件・実16 job成功、34分39秒。 [採用とFullの結果](c-main-adoption.md)
- 旧C17の出力抑止版では1,710登録中30件が失敗した。C17停止が19、生成形式・observerが11。追跡35入力のC17脱落と、生成が変わった12入力の216対一致を確認し、35入力を一般経路に移すことを撤去条件とした。 [Cの撤去裁定](https://github.com/wakairo/NewLang_Compiler/issues/2469#issuecomment-8014912737) · [全登録の固定結果](https://github.com/wakairo/NewLang_Evidence/tree/19a3ee6b483dc8a8eab214eb1181a1d433ed9f9d/cycle7/track-p/fallback-comparison)

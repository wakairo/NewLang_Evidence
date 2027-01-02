# Track C（Coordination）メモ

Cの判断に効く教訓と、引き継ぎに要る現在地を書く。規則の正本は [Development Process](https://github.com/wakairo/NewLang_Compiler/blob/32df9c81b323d0d2a0f8bf5494e5387496ebe9df/docs/NewLang_Project_Development_Process.md)、裁定の正本は [#2136](https://github.com/wakairo/NewLang_Compiler/issues/2136)。食い違えば正本に従う。**独立Rは、このメモと他のTrackのメモを読まない。**

## 第36回（完了、2027-01-03 JST。0.7.2 の公開はオーナーの操作待ち）

- 最後の版は main `ddb91f13e3eb73a507c6184c17af4f51e3277359` 。[締めと第37回の候補](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8316083265) 。独立Rは[合格](https://github.com/wakairo/NewLang_Compiler/issues/2702#issuecomment-8313102627) （分けても同じ 11/12）。
- 入った物：PR 2708（順1と順2）、2709（順3と #2710 の直し）、2712（#2713 の直し、記録の削除）、2714（順4）、2715（ふつうの gcc 14 で組める直し）。
- **公開中の 0.7 と 0.7.1 に #2710 と #2713 がある。** 公開の文と手順は `cycle36/release/next/` 。
- 先行着手の順と分担は [#2596](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8316091211) 。mainへは開始の指示まで入れない。

### 第36回で分かったこと

- **「前の版との差0」は、前の版も一緒に誤る物を隠す。** #2710 と #2713 は、基準も候補も同じに誤っていた。審査には、正解をプログラムの外で決めた表を必ず入れ、基準の誤受理も別に数える。
- **「その版は断るので影響なし」と、1つの形だけで書かない。** 引数で受け取る形は断っても、関数の結果をその場で使う形は通った。公開した版への影響は、渡し方を替えた表で言う。
- 受理を広げる変更は、前からある穴に届く形も広げる。順2で、#2710 に届く形が54本から408本相当に増えた。
- 抜け穴を3度ふさいでも新しい物が出る時は、ふさぐのをやめ、**言う事を減らす**（#2677 の「全範囲」を消した）。
- 古い版への直しの継ぎ足しは、新しい版と同じだけの審査が要る。審査を通った1つの版を出す方が、言える事がはっきりする。
- CIの環境の親切（Ubuntuの gcc が足す `_FORTIFY_SOURCE` ）が、ほかの環境での組み立ての失敗を隠していた。見つけたのは独立R。
- mainのCIを流している間に、ほかのPRを入れない（strict のため、流し直しになる）。次の候補は、先に入る物の先頭に載せておく。
- 終わったスレッドはissueを見に来ない。頼む時は、issueに書いた上で、短い伝言で起こす。

## 第35回（完了、2027-01-02 JST。比較試験の本番はオーナーの環境で実行中）

- 最後の版は main `5c39e197cb62999797cde485fc038a61bdc13c75` 。[締めと第36回の候補](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8303333886) 。独立Rは[合格](https://github.com/wakairo/NewLang_Compiler/issues/2686#issuecomment-8302025454) 。ただし、関数に分けても同じ答えの題は 9/12 のまま。
- 入った物：PR 2690（前提の監査）、2691（段0b）、2692（ `HeapArray` のくり返し、#2693 の直し、入れ子の時間）、2694（守りの試験）、2695（段3：要約だけで判定）。締めの数は [T](https://github.com/wakairo/NewLang_Compiler/issues/2689#issuecomment-8302181618) 。
- 残り：分類表の未確認28行、行8-2（候補のどれかを指すlink）、変数を指す `ptr` の借り直しは断り、`ref` へ案内する診断（オーナー決定）、古い専用の道を消す、#2696、#2677 の要らない失効 426（線265、うち人が読み直すのは88）。
- 本番が戻ったら：受理されたPankの版を `5c39e197` で検査し直し、Vが分析、#2675 の採点、次の試験をオーナーと決める。

- **先行着手（第36回の要約）**：範囲と線は [#2596](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8302554167) 、訂正は 8302622467 と 8302712463、持ち主の設計の裁定は 8302807888。mainへは開始の指示まで入れない。

### 第35回で分かったこと

- **「要約だけで判定できる」を、受理の数で測ると進んで見える。** 本体なしの版で断る数（353）と、新しい独立の題で「分けても同じ」の数（9/12）で測ると、進んでいなかった。次の線は、この2つで置く。
- 独立Rの題は、専門の集合が1度も作らなかった一番普通の形（変数を指す `ptr` を関数へ渡す）を、最初に踏んだ。**内側の集合の大きさは、軸の抜けを隠す。**
- 誤受理 #2693 は、欄の一覧に「出る時」の行が無かったため。一覧の行は、入る時、次の周、出る時に分け、正しい例が通らない欄は「まだ試していない」と数える。
- 守りは、1つずつ外して試験が落ちるかを見るまで、有るとは言えない。誤受理につながる4つに、試験が無かった。
- **締めの後に、段3の誤受理 #2697 が見つかった**（PR 2699、main `7d3e04ad` で直した）。F、T、独立Rのどれも、「腕の中で知った事が、腕と一緒に消えた後」を試していなかった。乱数ではほとんど当たらない。要約の審査では、軸を掛けた総当たりの表を先に作る。
- 「誤受理0」は、必ず「調べた集合では」と書く。
- 候補を前のPRの先頭の上に積み、審査とCIを並べると、待ちが半分になる。古い先頭のCIは、持ち主がすぐ取り消す。
- 合格の線と、問いの答えを分けて書く。線を全部満たしても、問いの答えは「いいえ」のことがある。

## 第34回（完了、2027-01-02 JST。比較試験の予備だけが残る）

- 最後の版は main `f0115b3399991e495300f295e5e38b450d024ebe` 。全件CI16件成功。[締めと第35回の候補](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8287289714) 。独立Rは[合格](https://github.com/wakairo/NewLang_Compiler/issues/2679#issuecomment-8287289395) 。
- 配布版 0.7.1 と 0.7 の警告は公開ずみ。タグとリリースは、この環境から作れない（403）。オーナーに `cycle34/release/apply.sh` を頼んだ。
- 残り：比較試験の予備（オーナーが流す）、本番、#2675 の採点。資料は、予備の後はSHA-256だけ、本番の後に固定URLで公開する。

### 第34回で分かったこと

- **断る形の数を減らすより、道の数を減らす。** 合流の場所ごとの専用の道を1つの規則に替えたら、594本のうち50本だった受理が594本になった。
- 仕様の下限を足す時は、**前の約束を狭めていないか**を必ず見る。Cは1度、証明しにくい形を下限から外しかけ、Mが止めた。
- 「乱数で誤受理0」は、ねらった負例がある所でだけ意味を持つ。34,799本で0だった試作に、Mが30分で反例を出した。
- 必須CIは、PRを1本にまとめ、判定をCIと並べると速い。回り直しの原因は3つとも手元で先に見つかる物だった（変数の隠れ、番号の照合表、ASanの45秒）。
- 結果を見てから的を動かす線（予備の費用差で題材を変える）は、設計の審査で外す。

## 第33回（完了、2027-01-01 JST）

- 最後の版は main `5b1a13b0d576dbe0fb5e7d7ac7816371c889e1e4` 。全件CI16件成功。[締めと第34回の提案](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8278358828) 。第34回の提案は、パイロット2組目の結果で [改訂した](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8280160661) 。開始はJojiの判断待ち。
- 入った物：PR 2666（errata E9）、2667（#2663）、2668（本体を開く理由の一覧）、2671（型の組合せ）、2673（くり返しの誤受理2種類 #2670。2672を含む）、2674（ `choose` の要約、structとsum）、2669（本線）。
- 本線の規則は1つ：[合流で、何人から選んだかを `Allocation` の同一性で数える](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8271958403) 。くり返しの決まり：[先頭に置く事実は、それだけを仮定した1周で証明し直す](https://github.com/wakairo/NewLang_Compiler/issues/2670#issuecomment-8272133097) 。
- 未達： `match` で選ぶ `ptr` の形、 `ptr` の `choose` の要約。#2657 、#2596 、#2568 は開いたまま。
- パイロットの裁定は [#2568](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8278358481) 。機能は両言語とも満点で天井。次は保証の側を測る。

### 第33回で分かったこと

- **失う受理は、形を足しても見つからない。軸を足すと見つかる。** Cの審査も、最初の1回は見落とした。1形ずつ直すのをやめ、規則を1つにし、全部の軸を掛けた表で判定してから収まった。
- 差分を読むだけでなく、 `--check` とCの生成の両方を比べる。食い違いは、最後の小さい変更で出た。
- 直しを重ねる時は、先に「次にもう1つ出たら外す」と戻す条件を書く。判断が速くなった。
- 新しい試験は、ASanで1本45秒以下にしてから出す。上限90秒を3回超え、CIをやり直した。
- 独立Rの題は、開始の版でも測る。問いの軸の6題は開始の版でも通り、進歩の証拠にならなかった。
- 候補を同じ日に何本も入れる時は、審査を並べ、pushと取込みを1回にまとめる。古いheadのCIは、持ち主がすぐ取り消す。

## 第32回の引き継ぎ（部分採用・実main Full確認済み）

- **採用。** #2660は直接端末消費と#2659の通常producerを限定採用。#2661は通常処理列末尾の明示Returnの修復に限定して採用。独立Fは新HEAD `ab00de0b032039528d1f328e5fe7a4d7cab9d055` を承認し、自然PR Full必須8/8、実16/16、仮合成checkout 11/11を照合した。実main `a674fc068420426734ee92a248e8a60274f27a66` の親は `e1cfa1601f5236eb8a11ca0c98b0ef37f94c6fff` と当該HEAD、tree `1573e71bc32818179faaa1e5fb592e97a06e9938` は仮合成と一致。既存完成タグは `e3295614`。 [第32回の締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8268823057) · [同一HEADのF判定](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8268714024) · [採用前のCI証跡](https://github.com/wakairo/NewLang_Evidence/blob/c63783ce7ca356b2faf7547077cb4dad6bbc89e5/cycle32/c/ci/2661/pr.json)
- **実mainの結果と正式な締め。** 第32回は部分採用として正式に締めた。実main `a674fc068420426734ee92a248e8a60274f27a66` への自然pushの2 runは最新attempt 1で必須8/8・実16/16成功。元ログでは実checkout 11/11が同じmain/tree、Full、`NEWLANG_TEST_PREFIXES=[]`。5集約で配下の成功と分割計画の一致を確認した。実main監視は終了。 [正式な締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8269486499) · [照合証跡](https://github.com/wakairo/NewLang_Evidence/blob/601c42ef95a8f70d0bcd99b0f99de01ad29b0d57/cycle32/c/ci/2661/main.json) · [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/53060611808) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/53060611790)
- **引き継ぐ残件。** #2657のd4/s5は関数を越えて運ぶ実元と相方の終了を、両正常出口から呼出し側まで保つ実装が残る。二つの観測用パッチは固定 `b51abef6` に順に適用可能。#2662は型受付の別件。Rの24主題と追加通常入口4主題は#2660に対する集計で、原本は独立R環境に保全。#2661の差分は独立Fの同一HEADの限定審査で採用した。 [d4/s5の観測・再開点](https://github.com/wakairo/NewLang_Evidence/blob/69bc67d342db893d76ea57fdd978eaf2a6c3a7ba/cycle32/p/paired-post-observation/README.md) · [R初回](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8249143757) · [R追加](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8249282007) · [型受付](https://github.com/wakairo/NewLang_Compiler/issues/2662)
- **比較試験。** 有償パイロットの受領・公開・採点は完了。C 21/85・33/100、Pank初版85件観測不能・変更1/100。F1の観測境界の不具合を追試で確認。独立保証採点は27/28行一致、全範囲0/16。共通範囲が成立せず、本試験移行は保留。難度を維持し、操作終了の観測と著者の早期ビルド診断を改善する再パイロット案を次の裁定に渡す。著者実費0.29123450 USD。 [採点・再現](https://github.com/wakairo/NewLang_Evidence/blob/14ecc0a3c2348903be86012603babdcb4ebaf928/cycle32/v/pilot-runs/cycle32-owner-pilot-01/REPORT.md) · [実験台帳 #2568](https://github.com/wakairo/NewLang_Compiler/issues/2568)

- **別件の診断。** #2663は `m8` 同士の順序比較を仕様どおり拒否した際、補足が片辺の変換を案内する不具合。第32回の採用対象と区別して引き継ぐ。 [再現と期待する診断](https://github.com/wakairo/NewLang_Compiler/issues/2663)

## 第32回の作業履歴

- 実main `e32956140c001e4dcfa0234479d8ddaab4a70ba9` を基線とし、実行時条件で選んだ `ptr` の由来と他方の終端を合流後も保持する不具合を本線に固定。Mの行別裁定をEvidenceに保全。リリース説明へ既知事項を反映し、完成判定文書はPR #2658。 [指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8247788210) · [本線 #2657](https://github.com/wakairo/NewLang_Compiler/issues/2657) · [M裁定](https://github.com/wakairo/NewLang_Evidence/blob/9f9ab0a0723df0635bda0a399fcb0dac59a6e336/cycle32_m/VERDICT.md) · [リリース](https://github.com/wakairo/NewLang_Compiler/releases/tag/compiler-minus-0.7) · [文書PR](https://github.com/wakairo/NewLang_Compiler/pull/2658)
- 独立Rは別環境で起動済み。中継・後続利用、退出辺・後退辺、場所の同一性と貸出し、値を運ぶ形の追加軸を報告済み。新作を事前固定する。比較試験は設計文書1本を改訂し、独立Bのレビューと反映を #2568 に掲載。有償パイロット1組×2段階と別承認の本試験3組×2段階を同じ高難度の世代付き区間復旧台帳にそろえ、初版F1〜F4を一括、固定後に封印F5を開示。機能は初版85点・変更後100点。機能点・詰まりの経路・予算やツールの制約を切り分け、パイロット後に事前登録した条件で一箇所の調整又は維持を判断する。当時の設計段階では鍵なし準備と有償試行は未実施。主要比較は事前固定G1/G2/G3、機械検査のみと読解込み、利用者の確認費用。鍵なし小証明の実ソースとの対応を両側で確認し、本試験予算はパイロットの実測から決定。API費0。公開済みMinus 0.7で非公開骨組みのCHECK・C生成と確保失敗時のdriverを鍵なしで局所照合。原本と生成物は公開しない。副線1で前提／証拠失効・解析不足等を独立軸にし、実行可能C ABI対照48/48。副線2は同じ由来で保存量と検査時間を測定、外部書込みでの旧版再利用は4通り中2誤り。raw所有者の本番要約単独判定0件。 [Rの追加軸](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8247903741) · [比較設計](https://github.com/wakairo/NewLang_Evidence/blob/55d3547a1fe5bc1909dfd6daefedc3d7b45472f1/cycle32/v/ASSURANCE-COMPARISON-DESIGN.md) · [改訂記録](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8250093914) · [副線1](https://github.com/wakairo/NewLang_Evidence/blob/2a338a9e657484fc668f68671d7ec0e97637cdca/cycle32/b/assurance-state/README.md) · [副線2](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8248040755) [R起動](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8247873622) · [着手記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8247898269)
- 完成判定文書 #2658 は実main `5ecfdb879a070ce7799e14fcbf82bf260c344960` へ採用。自然PR必須8・実16・実checkout 11 を文書の既定PRスコープで照合。実main Full 52927214917と52927214896も必須8・実16・実checkout 11を元ログで照合済み。 [実main Full](https://github.com/wakairo/NewLang_Evidence/blob/e0adc6b051475d52f651fe4cb1d495cae48722c5/cycle32/c/ci/2658/main.json) [PR根拠](https://github.com/wakairo/NewLang_Evidence/blob/6324a8d/cycle32/c/ci/2658/pr.json)
- 独立Rは新作24件（各型正6・負6）を固定済み。最終候補のRELEASEまで保持。独立Fは別環境で起動済み。 #2659 は通常producer出口の部分候補で固定HEAD `433eedfc28f57312f1c04fab7fe5f99aa011eb0f`。本線Draft #2660 の固定 `b51abef678038a5425225b9af8ea62fb36c1c83d` は公開114件中32件改善、他82件一致。独立の動的5選択は704実行、d1/d2は52実行を照合。Cは固定HEADでASan holding・owner_continue・ordinary成功。一般の関数越しの所有値移転（d4/s5等）は、正本の各正常出口と実callの結果を対応づける証拠が残課題。 [独立R固定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8248078876) · [部分候補](https://github.com/wakairo/NewLang_Compiler/pull/2659) · [本線Draft](https://github.com/wakairo/NewLang_Compiler/pull/2660) · [Pの個票](https://github.com/wakairo/NewLang_Evidence/tree/7516298c9e883deeb287e8e15325ff65e040f427/cycle32/p/canonical-terminal-selection) · [Cの再測定](https://github.com/wakairo/NewLang_Evidence/blob/85ae5c2b845ca27a77df24125e2e991c02609077/cycle32/c/ci/2660/LOCAL-ASAN.md) · [独立Fの照会](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8248707828)
- R初回はCライブラリ入口11/12生成、native 25/27（通常・ASan/UBSan各25/25合格）、目的負例両入口12/12。通常プログラムの生成は固定外部Cヘッダーがその入口の対象外で、native 0/27未実行。ptr正例の型判定1件と別枠を追跡。独立Fは #2659・#2660の限定範囲を同一HEADで確認。通常producerの明示Returnは版内の追加残件としてDraft #2661。 [R初回結果](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8249143757) · [F固定審査](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8248982418) · [明示Return PR](https://github.com/wakairo/NewLang_Compiler/pull/2661)
- #2660 は独立F・Rと自然PR Full必須8/8・実16/16・11 checkoutを照合し、同tree `33abc30c753c5aaab17644d3661d3fcbcdf530e0` で実main `e1cfa1601f5236eb8a11ca0c98b0ef37f94c6fff` に限定採用。 #2659 の通常producerも含む。実main Full 52936430484・52936430545の結果は上の引き継ぎに記録。実mainのCI照合は完了。関数越しのd4/s5は継続。 #2661 は新main上のHEAD `ab00de0b032039528d1f328e5fe7a4d7cab9d055` と必須Full 52936539315・52936539461を確認し、独立Fに再照合を依頼。Rの型入口は別課題 #2662。 [限定採用](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8249625069) · [明示Return再審査](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8249630089) · [型入口 #2662](https://github.com/wakairo/NewLang_Compiler/issues/2662)

- 同等保証比較のパイロットを実装。WSL準備後の一操作で、C/Pankの初版・変更後、機能の機械採点、独立保証採点の二束、受け渡し用のアーカイブ生成を連続実行する。既存通算台帳の予約と原応答を保存し、不確かな送信は自動再送しない。Ubuntu 24.04のCIで準備10件、鍵なし4段階で8枠の通常・ASan/UBSanビルド、同一コマンドでの再開、最終候補の機械再採点を確認。WP/Evaは両言語共通の公式Frama-C 33.0。原記録のアーカイブSHAと収納3,203件を照合。実API送信・支出0。オーナー承認後に実行する。 [実行手順](https://github.com/wakairo/NewLang_Evidence/blob/f01bc9a3a7a7d1ff88f4342ccd3e9a7216b0071e/cycle32/v/pilot/README.md) · [準備証跡](https://github.com/wakairo/NewLang_Evidence/tree/archive/cycle32-v/cycle32/v/pilot/preparation) · [CI](https://github.com/wakairo/NewLang_Evidence/actions/runs/52947108220) · [#2568実装記録](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8251364745)

- 有償パイロット `cycle32-owner-pilot-01` はWSLの梱包まで完了。GitHub認証で止まったため、主催者が添付 `pilot-result.tar.gz` を受領し、承認書、準備・封印の指紋、収納3,580件、19件の費用台帳を照合してEvidenceへ保存した。実費は0.29123450 USD。機械採点はCが初版21/85・変更後33/100、Pankが初版は構文エラーで観測不能・変更後1/100。機能・保証の詳細は次項。WSL実行と受領後の公開を分け、`pilot.py run` は梱包で終了する。 [結果原本](https://github.com/wakairo/NewLang_Evidence/tree/934db0d53545e6bcd1dd04c7d486e614c4a4e9ec/cycle32/v/pilot-runs/cycle32-owner-pilot-01) · [受け渡し手順](https://github.com/wakairo/NewLang_Evidence/blob/f01bc9a3a7a7d1ff88f4342ccd3e9a7216b0071e/cycle32/v/pilot/README.md)

- 有償パイロットの後処理を完了。二つの新規コンテキストの独立採点とCの裁定は28行中27行で一致し、全範囲のGは0/16。C初版・変更のF1で、最終操作にエントリの後片付けが帰属する採点器の問題を同一候補で追試確認。固定の機能点はC 21/85・33/100、Pank初版は構文拒否で観測不能・変更1/100。追試でCのF1は20/20相当。共通G0がないため同等保証の到達費は未算出。4段階は予算の手前で著者停止。高難度の契約を維持し、本試験への移行は保留。次回は操作終了の観測境界と、両言語の著者に早期ビルド診断を返す手順を点検する。別イメージによる互換再採点は4候補一致。追加の著者API費0。 [採点報告と原本](https://github.com/wakairo/NewLang_Evidence/blob/14ecc0a3c2348903be86012603babdcb4ebaf928/cycle32/v/pilot-runs/cycle32-owner-pilot-01/REPORT.md)

## 第31回（完了・実main CI確認済み）

- Pank Minus 0.7は事前固定した仕様の下限と台帳の範囲で完了。版内の未修復・未裁定errata・重大な保証根拠不足は各0。Deferredと旧 #2201 原本12件の履歴上の `NOT_RUN` は完了判定に明記。比較の採点と記録も終えて第31回を締めた。 [完了判定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8244880418) · [第31回の締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8245055418)

- コンパイラ完成版の注釈付きタグ `compiler-minus-0.7` は採用コミット `e32956140c001e4dcfa0234479d8ddaab4a70ba9` を指す。既存の仕様タグ `spec-minus-0.7` は仕様の採用時点。GitHubリリース「Pank Minus 0.7」を公開。 [完了宣言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8246309873) · [GitHubリリース](https://github.com/wakairo/NewLang_Compiler/releases/tag/compiler-minus-0.7)
- 実main `677dd17f97d34cbd6e2dc51e4d7571594906e103`、tree `0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2` を基線に開始。固定採用treeの版内未達・未裁定・重大な保証不足を0にし、独立R/Fと必須Fullを照合する。 [開始裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8241531835) · [基線台帳](https://github.com/wakairo/NewLang_Evidence/blob/691062cafb36e10c87d8b4e02bebfe0c6cfc7e3f/cycle31/c/ledger/BASELINE.md)
- Mは公開104本文を裁定。独立Rは外部環境で新作正20・負4、予定native45経路を候補開示前に固定。旧22正・旧5負・旧7系統は別回帰。 [M裁定](https://github.com/wakairo/NewLang_Evidence/tree/c65caa4dee0d6f9a0b3f9856b2ce097d9f26042b/cycle31_m) · [R固定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8241723557)
- Mの補正でk01–03は現行§5.2/A12の追加構文。#2652の固定HEAD `79541b5cbd96fc00486ea168d9438142c9bd06c9` は公開正74/74・負17/17、独立F可、隔離新作24/24・native45/45、自然PR Full必須8/8・実16/16・実checkout11/11を照合し採用。実main `9f28497f0b37a52d7af1ddf74085bb57521ac3e1`、tree `f2c2673a3668f1a3439213428634b4323179c8fb`。自然main FullのCompiler validation 52893479513とProduction 52893479551は最新attempt 1で必須8/8・実16/16・同mainの実checkout11/11・Full・接頭辞なしを原ログ照合済み。 [実mainの記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8243599514) · [Tの実main原ログ根拠](https://github.com/wakairo/NewLang_Evidence/tree/7abeb32746e0abe86b45e67cbbacbc2b798fee6f/archive/cycle31-t/main-2652-9f28497) [採用記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8242953480) · [Tの原ログ根拠](https://github.com/wakairo/NewLang_Evidence/tree/e38558af03c813a0813140153e3de0f05dd8f305/archive/cycle31-t/pr-2652-79541b5c)
- #2656の先行HEAD `4375d52a` は独立F可・R新作24/24・native45/45。PR FullのClangにコメント整列1行のRED、Production f2にswap後にa=falseの原本を拒否扱いしていたREDが出た。固定clang-formatで整形を直し、Mの裁定と通常実行に従って元を正例に残し、実到達する `z=c` を目的負例にした。GCC DebugとClang ASanコンパイラで79/79。 [先行F](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243238023) · [先行R](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243071668) · [swapの原本と観測](https://github.com/wakairo/NewLang_Evidence/tree/d0fcdb48b3a78d6c238182448b74170a57504cb1/cycle31/c/ledger/after-calls-70a2ebe)
- #2656の採用候補は #2653・#2654・#2655を統合したHEAD `70a2ebe68041662039d129723578845e6eb7a626`、base `9f28497f0b37a52d7af1ddf74085bb57521ac3e1`、仮合成 `218b06da80230b9f51f5f8fd534b83c480508e6c`、tree `1eddf197ccd5606e2e5b7d301abcba629b2b5a85`。直前 `5526400` からは試験1ファイルのみ変更。採用対象は自然synchronizeの52896693289・52896693218。同じ最終HEADで独立F採用可・R24/24・native45/45を確認。Production Full（f1 739/739、f2 740/740）とCompiler validation Fullは成功。 [最終HEADの独立F](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243809599)公開104件の入口・診断・native、旧22正、旧7系統（実行20/20）、追跡3,055件を最終HEADで再照合済み。 [最終HEADのR](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243697222) · [最終HEADの公開・旧回帰](https://github.com/wakairo/NewLang_Evidence/tree/1f74f0a689d0a3cf5450954c0fd781f0870b8908/cycle31/c/ledger/candidate-70a2ebe)旧負5件は全拒否・出力保全、目的到達4/5。有限タグは異なるVacant=0とDenied=1を確保成否の全8通りで照合し、GCC・Clang ASanで16/16。採用前の自然Fullは最新attempt 1で必須8・実16・実checkout11すべて成功。任意Trial ASanは750/750の出力後に取消。#2656を固定HEADで採用し、#2653・#2654・#2655を閉じた。実main `e32956140c001e4dcfa0234479d8ddaab4a70ba9` の親は `9f28497f…` と `70a2ebe…`、tree `1eddf197ccd5606e2e5b7d301abcba629b2b5a85`。実main自然push 52901543420・52901543373の最新attempt 1で必須8/8・実16/16・集約5/5・実checkout 11/11。Fullと接頭辞なしを元ログで照合。 [採用後Tの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/f01c5e04f43a382ad962ef2b181d4885ac6e9546/archive/cycle31-t/main-2656-e3295614) [採用](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8244208576) · [採用前Tの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/1c2de32d6a08d319eb64c6fd89770d8477dd49d4/archive/cycle31-t/pr-2656-70a2ebe6) [最終照合RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243454593) · [有限タグC実測](https://github.com/wakairo/NewLang_Evidence/tree/de740a4a47d22ef57cad38bc2d24aad020d4dada/cycle31/c/ledger/candidate-9bc408e)
- 区間台帳とチェックポイント変更の課題、応答・費用記録、候補、封印試験、独立評価を公開保全。第31回の比較はC/Pank計12段階の鍵なしDocker予行を完走。オーナー承認は追加3.00 USD、通算18.00 USD、2027-01-07 23:59:59 JSTまで。配布画像の再現に使うDockerfile・依存の指紋はEvidenceに保存。オーナーWSLで配布画像のOCI manifest IDと較正時のconfig IDの違いが発覚。同一画像を照合し、保存済みの応答・台帳から続ける補助を提供済み。有償実行は12段階・42応答、実費1.18192480 USD。封印の保存17時点は各768/768（通常とASan/UBSan）。固定CBMCを含む全ゲートはC初版3/3・変更後3/3、Pank初版2/3・変更後0/3。共通のホスト前提でのソース水準A1–A5は主催者が補った証明を含め両言語6/6。固定比較のPankは基線 `677dd17f`。 [採点の報告](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8244984054) · [保証別の分析](https://github.com/wakairo/NewLang_Evidence/blob/38abc04e93090d6413b989a269a7c535126a38e9/cycle31/c/experiments/assurance-comparison/results/REPORT.md) · [Evidenceの復元照合](https://github.com/wakairo/NewLang_Evidence/tree/6d3b7cc70f9556474a78b1b58531ecb8e5fc4a0a/cycle31/c/ledger/restore-assurance-38abc04) [第30回2試験の再現資料](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8241926642) · [承認](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8242394808) · [Docker再現](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8242604295) · [WSL再開](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8242763507)
- 副線1は既存区間台帳4試料の10項目で維持5・再証明2・失効2・不明1。確認した同一式の利用2件で誤維持0。 [独立対照と原測定](https://github.com/wakairo/NewLang_Evidence/blob/bf60bbcad04753bf063072f8b083f03f3755e30a/cycle31/c/assurance-audit/REPORT.md)
- 副線2の通常要約は改名対照を含む対象比較0/12。8条件の同一所有者で到達辺列挙28,539 B・順序付き761 B、独立の場合765 B。これは有限対照での保存形式の比較。 [Mの固定実測](https://github.com/wakairo/NewLang_Evidence/blob/ce994452343c725daba87795f9cc3220f5136c6e/cycle31_m/SUMMARY-EXPERIMENT.md)

## 第30回（2026-12-30 JST、採用済み・実main CI確認済み）

実main e165edcdaee105632f821ff88d74baec78dddc5b、tree 4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c から着手。第29回の実main確認は完了済み。 [オーナー提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8218907326) · [C着手](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8219025674)

- 本線はh07/m3/m4/h09/A2/B4と追加の単一所有者終了、Copy直和a05/a06、終端しなかった実引数の返却a10、入れ子の所有MATCHからのcontinue/break/return i1/i2/i5。Mは現行下限内と裁定し、Pが通常CHECK・C17・nativeで検証。A2/B4では到達辺ごとに結果条件・所有者の実occurrenceと世代・長さを関連付け、一般化した関数要約へは公開可能な部分を同じ意味論で射影する。
- #2270の前回既確認3行、拒否時の保全、旧#2201の履歴を維持。合流した結果の公開前判断について別環境のFへ独立に依頼した。Rも別環境に分け、新規12正・12負、型別の分母、旧22本の別回帰を事前固定。 [F起動](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8219039105) · [R起動](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8219047205)
- 旧四倍規模版16件を停止。旧訂正版の個別結果を固定した。次はVの変更作成から機械検査・残存を測る試験を先行する。副線1は複数根拠と失効・不明、副線2は3条件の事後状態を条件・所有者を増やしながら検証中。 [実験記録](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8219083038)

### 統合候補の固定と並行試験

- #2651 HEAD 3d4d65f584ccf6b8ac544f544421ad39faf4fd3b、tree 0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2、仮合成 1926b15c68530afe8ccb77da2563173af6a28889。公開6原本とa10、追加終端・退出を含む公開38対照をCが通常両入口で照合。Pは追跡3054件、公開17本・357 native実行、GCC/Clang/ASan＋UBSanのholdingを照合。先行HEADの整形REDと既存taken-conditional-trialのClang回帰を修正し、F/Rを最終HEADへ依頼。自然PR Full 52742892766・52742892863を同じHEADで待つ。 [公開台帳](https://github.com/wakairo/NewLang_Evidence/blob/fc30485d86866b4a3d04a99201393733881df36d/cycle30/c/ledger/README.md) · [P証拠](https://github.com/wakairo/NewLang_Evidence/tree/a83e242bc7d64ab30e08c6d18fcf0dbd2a7948f4/cycle30/p-ordinary) · [最終RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8219770307)
- #2270は独立Fと「存在記録を維持し、読み手のいない値の保持を省く」と裁定。実結果・退出・BODY・C17の検査を保持した 6d2cc095 は固定候補の祖先。Cの比較コピーで旧3047本と公開7本の結果を照合済み。独立Fの最終同HEAD判定を待つ。 [Cの証拠](https://github.com/wakairo/NewLang_Evidence/blob/9e7f4b0968cb30a8393397b33f57cf1553745510/cycle30/c/carrier/REPORT.md) · [F基線判定](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8219377623)
- 副線1は17ソースで新規成立5・維持4・再証明2・失効6、証拠欠落対照2は不明。副線2は通常CHECKで3条件の到達辺から実ownerと長さを抽出し、737 bytesの保存要約で別プロセスを照合。通常CLIの公式要約はこの関係を消失させ、取込みとowned ABIの接続は今後。 [副線1](https://github.com/wakairo/NewLang_Evidence/blob/2af3a894a81768476bab41723550dcc15f1b975d/cycle30/c/assurance/REPORT.md) · [副線2](https://github.com/wakairo/NewLang_Evidence/blob/77f7c921d7a1a951d3115329e7d8c82d4bfdaa78/cycle30_m/projection/compiler-bridge/README.md)
- 新しい変更作成の固定資料は 11ac3a95fd8a5320096bd09f02f856a9d6133dae。無変更mainで参照を再走済み。最初のレベル4の2件は両言語・両構成各756/756一致、実費$0.03260725。事前規則に従ってレベル5をオーナーに案内。C/Dの追加ソース取得比較は設計を別に保全。 [レベル4の結果](https://github.com/wakairo/NewLang_Evidence/blob/2080cb0499482507899d85932080cf04df92b660/cycle30/c/change-authoring-level4/RESULT.md) · [C/D設計](https://github.com/wakairo/NewLang_Evidence/blob/11ac3a95fd8a5320096bd09f02f856a9d6133dae/v2568/audit30/change-authoring/ON-DEMAND-AUDIT-PLAN.md)

### 第30回の締め（2026-12-30 JST）

- #2651 の固定HEAD `3d4d65f584ccf6b8ac544f544421ad39faf4fd3b` を採用。実main `677dd17f97d34cbd6e2dc51e4d7571594906e103`、tree `0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2`。同じHEADの独立Fが採用可、自然PR Fullは必須8/8・実16/16・実checkout11/11。#2270は公開前の実結果と許可元の判断を維持した整理として完了。旧#2201の12件は履歴の `NOT_RUN`。 [第30回の締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8220905568) · [独立F](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8220096010) · [T固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/313f5ec4968e298c1341c744a387e1577990b047/archive/cycle30-t/pr-2651-3d4d65f5)
- 新規独立Rは5正・5負の実ptr系、7正・7負のHeapArray系で全予定経路が期待一致。隔離した旧正例は16/22から22/22、6/6系統。旧負例は5/5拒否、目的規範に直接到達4/5。旧7系統の形は実ptr1、HeapArray6。 [新規R](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8219944926) · [隔離回帰](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8220241862)
- 実main CI確認完了。固定HEADの自然pushで、Compiler validation `52749771901` とProduction `52749771790` は最新attempt 1で成功。main必須8/8、2 runの実16/16、11実行枠で原ログの実checkout一致・Full・接頭辞指定なし（`[]`）を照合。5集約では各集約内の分割計画一致と対象全枠成功を確認。ProductionのFullはCHECKとC17/native参照（LLVMなし）の全範囲。 [第30回の実main確認](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8224311570)
- 高難度履歴の初回はCが両構成で各1,153/1,153、Pankは構文拒否。構文だけ直した別対照も `SPAN-ELEMENT-BOUNDS`。チェックポイントの比較は別途 #2568 で扱う。両言語で同じ保証要件を共通の根拠で評価し、未確認なら修正を続ける。 [履歴初回の結果](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8220535019)

- 反復試験の固定Evidenceは `c958c1d4fa9eaa5ff156ebd1718386eec184e48a`。C/Pankとも最大6回。共通の保証合格線は同一ソースで公開試験、5義務の独立レビュー、保留試験の全通過。正常参照は公開121/121、保留2,092/2,092が各構成で一致し、独立レビュー5/5。課金APIは0件、期限は12月31日JST末。 [#2568の起動・保証条件](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8221194063)

## 第29回（2026-12-30 JST、採用前）

実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb`、tree `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2` で着手。第28回の実main Fullは必須8/8・実16/16・実checkout11/11を確認し、前回の監視を終了。 [第29回指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8215553853) · [着手](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8215682404) · [第28回main結果](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8216139518)

- 現行下限内の公開9例を台帳に登録。最終候補 [#2650](https://github.com/wakairo/NewLang_Compiler/pull/2650) HEAD `17039ebb6c7d59b8919886713a9f2e3962786353`、tree `4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c`、仮合成 `a721f0dc9668b68803ef244d36d7e27620014491`。先行 [#2649](https://github.com/wakairo/NewLang_Compiler/pull/2649) HEAD `cb54bc2e02079c27c7b7181a78669ef9b1dd9b04` を祖先に含む。m1・h06・h17および別のCopy積結果対照が両入口0。公開残り6例は基線診断、追跡3,047/3,047、既存3,043の期待変更なし。GCC/Clang通常とASan+UBSan holding4/4。最終HEADの自然PR Full（52719099262、52719099252）と独立Fを採用条件とする。 [最終F RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8216120811) · [P証拠](https://github.com/wakairo/NewLang_Evidence/tree/e6a5e489604197aec14de35e197e1b5fe2b6a04c/cycle29/p-owner-copy-result) · [公開9例の判定](https://github.com/wakairo/NewLang_Evidence/blob/3879272f2369b892a64e2b2695ca283fb0892fcf/cycle29/c/ledger/final.tsv)
- 内容が独立したRは正例7・負例7の試行を先に固定。基線4/7から最終Release5/7、予定native15/20・到達後15/15。残る正例は長さと条件の2系統。負例7/7で出力保全、狙った規範拒否5/7。完成には必須処理の未達と重大な保証不足がゼロ、事前固定の規模で独立R全合格が要る。 [M裁定](https://github.com/wakairo/NewLang_Evidence/blob/3668e5748d06c098c2b37d4f340c00adc39ef260/cycle29_m/VERDICT.md) · [最終R集計](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8216206984)
- #2270の重大な未確認条件は `foreign_world` の合流後の許可根拠と、4行に限った公開前認証。元の拒否時状態は独立F確認済み。#2628は現行の先行ガード付き固定版では重大項目から外し、未確認として追跡。 [#2270の条件](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8215837303) · [読取り観測](https://github.com/wakairo/NewLang_Evidence/blob/3879272f2369b892a64e2b2695ca283fb0892fcf/cycle29/c/carrier/REPORT.md)
- Vは候補4を両言語ともSWAP応答だけの欠陥へ修正。全索引・タグ・解放まで厳格C17とASan+UBSan各105対で照合。訂正版16件の課金APIは準備時0、上限1ドル、12月31日JST末。旧予約が有る場合は帳面保全を優先。 [固定手順](https://github.com/wakairo/NewLang_Evidence/blob/c2c5e6a080c49429d10ef73b97840d94e725455e/v2568/audit29/owner-audit/OWNER-WSL.md)
- 保証情報の配列アクセス一件は維持2・失効3・外部契約変更で不明1、観測欠落も不明。条件付きHeapArray要約は525 bytes、別プロセスで本体なしの正負を識別した。通常CHECKに要約取込みは追加していない。 [原結果と手順](https://github.com/wakairo/NewLang_Evidence/tree/3879272f2369b892a64e2b2695ca283fb0892fcf/cycle29/c) · [Bレビュー](https://github.com/wakairo/NewLang_Evidence/blob/455201e68152c2f20f0b022c8ec0279b052bd872/TRACK_B_MEMO.md)

- 採用前の検証を継続する。最終HEADの独立F報告と自然PR Full確認を待つ条件確認をこのチャットに登録済み。両条件が揃えば #2650 の固定HEADを採用し、実main CIだけになった時点で締める。 [採用待ちの記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8216277399) · [最終C証拠](https://github.com/wakairo/NewLang_Evidence/tree/093ab6c240a511125e399ce568bfab2d9d1e41d3/cycle29/c)

### 第29回の締めと実main Fullの結果（2026-12-30 JST）

- #2650の最終HEAD 17039ebb6c7d59b8919886713a9f2e3962786353 を固定して採用。独立Fは同HEADを採用可と判定。自然PR Fullは必須8/8、実16/16、11実行枠の実checkoutとFullを確認。実main e165edcdaee105632f821ff88d74baec78dddc5b、tree 4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c。実mainの結果照合だけとなったため、オーナー指示どおり第29回を締めた。 [#2136締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8217125690) · [F判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8216460301) · [T原記録](https://github.com/wakairo/NewLang_Evidence/tree/15a2a8f2a215aaef9ba6c5da798b95325d5e7455/archive/cycle29-t/pr-2650)
- 同じ実main push の [Compiler validation 52725544617](https://github.com/wakairo/NewLang_Compiler/actions/runs/52725544617) と [Production 52725544687](https://github.com/wakairo/NewLang_Compiler/actions/runs/52725544687) は最新attempt 1で成功。必須8/8・実16/16、実checkout11/11で上記コミットとtree・Full・接頭辞指定なしを原ログで照合。ProductionはLLVMなしのCHECK・C17/native参照の範囲。第29回のCI結果確認を完了。Rの正例2件と#2270の合流後公開前認証1行が残り、Minus 0.7の完成は保留。 [実mainの固定証拠](archive/cycle29-c/main-ci/RESULT.md) · [#2270の独立F](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8216527210)
- 第29回のオーナー監査の次の試験は別枠で準備完了。C/Pankの有効行数4.11/4.64倍、機械観測8,940件。独立監査16要求はオーナー実行待ち。 [四倍規模版の固定証拠](https://github.com/wakairo/NewLang_Evidence/blob/53c369e3e558fe1973abcb6495440188813a5037/v2568/audit29/owner-audit-4x/RESULT.md)

## 第28回（2026-12-30 JST、採用前）

実main `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d`、tree `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4` から着手。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8213466957) · [第28回の進捗](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8214006165)

- [#2648](https://github.com/wakairo/NewLang_Compiler/pull/2648) のHEAD `a7dc21b74e6f49f0b452017469c533a5fdce7d38`、tree `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2`。旧§18.1cの公開七入力は両入口の内部エラー0、4受理・3目的拒否。追跡3,043/3,043、native128/128。仮合成 `dfcb05142c04f5a111fe29138174342a20537084`。自然Fullのvalidation 52703801103、Production 52703801039と、独立Fの同一HEAD採用判定を確認後に採否。実main CIだけになった時点でサイクルを締め、失敗時は開き直す。 [F RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8213723123) · [P証拠](https://github.com/wakairo/NewLang_Evidence/tree/26845585da67a6af0c76ba994b09f7eb7dcdc3f9/cycle28/p-unentered-owner-call)
- 非公開Rは両版で正例16/22、4/6系統。6件 `P8-SIGNATURE-PRECISION` が先行。負例5/5拒否と出力保全、目的規則の照合4/5。Deferred 3。原本は隔離保存し、Pに渡すのは合否と最初の診断コード。公開m4の別名義直和結果、m1/p4の二つのowner formalを別の実装単位に置く。閉じた後の次修正は別サイクル。 [R匿名集計](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8213910551) · [Mの裁定](https://github.com/wakairo/NewLang_Evidence/blob/9b8037435f46e76c42dfb61a6a8acc29c562afbf/cycle28_m/PUBLIC-SCOPE.tsv)
- #2270の貸出し競合前後はCの読取りで4条件×2入口。貸出し中に拒否された元の状態は保全、貸出し終了後は元placeを消費し実元は同一。合流代表値とcall公開前の検査一式は未確認。旧 #2201 の12件は `NOT_RUN` のまま。Minus 0.7の完成宣言は保留。 [#2270の記録](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8213994628)
- C/Pank所有移転対照は基線と正常版が各85/85。静的検査通過の三欠陥は動的に両側検出。解放漏れはCで警告、Pankで拒否。独立監査16件の実APIは0。オーナー実行の上限$1、期限2026-12-31 JST末。 [手順](https://github.com/wakairo/NewLang_Evidence/blob/801e6ddd79bb2b0fa57854f8cd4f4e452b2708d8/v2568/audit28/owner-audit/OWNER-WSL.md)
- 保証情報の小対照は基線約6.3 KB・0.27秒と差分約7.4 KB・0.26秒、欠落時は不明。関数要約は別processでCの書換えによるフレームのみを検証し、A/Bの由来と長さの相関、通常の別コンパイルは未確認。 [Cの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/95ad51c3bcea6024895511eaaad66237375d7251/cycle28/c)

- 採用前Productionは3/3成功。Compiler validationと同一HEADの独立F採用判定を引き続き確認する。Cの条件確認はこのチャットに登録済み。公開の署名切り分けは既存候補と分けて #2557 に保存。Bの上限対照は `<` の維持版が受理、`<=` への変更版は範囲診断、独立関数の範囲 `7..7` の出力は共通。 [公開残件](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8214048286) · [上限対照](https://github.com/wakairo/NewLang_Evidence/blob/71da48dc3fa71e044dfb6ab65ccb8e52f3a2a1bf/cycle28/c/assurance/range-control/statuses.tsv) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801039)

### 第28回の締め（2026-12-30 JST、実main Full待ち）

[#2648](https://github.com/wakairo/NewLang_Compiler/pull/2648) を08:08:02 UTCに採用。実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb`、tree `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2`、両親 `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d` と `a7dc21b74e6f49f0b452017469c533a5fdce7d38`。同一HEADの独立Fが旧§18.1cの採用可。自然PR Fullは最新attempt 1の必須8/8、実16/16、仮合成 `dfcb05142c04f5a111fe29138174342a20537084` の実行枠11/11でFullとcheckoutを照合し、Tが別取得で復元。 [採用前F](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8214269666) · [採用前T](https://github.com/wakairo/NewLang_Evidence/tree/78d604bb41287a37a0d724aea8366a348d9667bc/archive/cycle28-t/pr-2648)

#2270は独立Fも競合拒否時の移転元を照合。公開前認証を一経路で省くと7本のC17が拒否。合流後の許可根拠、`foreign_world` と認証全経路を保留。Rの `P8-SIGNATURE-PRECISION` も残件とし、Minus 0.7の完成は見送った。 [独立観測](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8214380457) · [第28回の締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8214532751)

実main自然pushの [Compiler validation 52708895577](https://github.com/wakairo/NewLang_Compiler/actions/runs/52708895577) と [Production 52708895452](https://github.com/wakairo/NewLang_Compiler/actions/runs/52708895452) を確認対象に固定。残りが実main CIだけなので第28回を締め、自動確認をこの2runに絞った。失敗時は当回を開き直す。

## 第27回の開始（2026-12-30 JST）

実main `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`、tree `02e6e31ea512f666b2e17df03bad03e519205e39` を基点とする。前回の自然main Full 52671582583/52671582581 は両本成功。4修復＋CHECKとC17の食い違い1件、#2270、保証上の不確実性の別表、C/Pankの条件一致実験を進める。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8209664190) · [着手](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8209785208)

- #2270は実mainを対象に独立FへRELEASEした。通常のcarrierの移転とloanの対照、真正なactual／formal／resultと到達辺の読取り照合。旧12件のNOT_RUNを保持する。Tの補助観測を独立Fに数えない。 [#2270の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8209786266)
- Mは18組のptr側18件を全て版内と裁定。15のHeapArray側は既存のwhole-loan/replace Deferred。生18と版内比較17を分ける。公開のCHECK→C17食い違い例は確保失敗時の期待値を修正しても同じ食い違い。追加の台帳行として修正対照も保持する。 [M判定・修正対照](https://github.com/wakairo/NewLang_Evidence/tree/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m)
- 固定550入力の本体遮断は411/421。観測器の有無で通常判定・先頭診断差0。要約の独立指標で完了台帳との合算なし。 [測定と原記録](https://github.com/wakairo/NewLang_Evidence/tree/71785eae2952a53df18a819a1ad795090f206c99/cycle27/c-body-observer)
- オフラインの所有者移転・再確保失敗比較は共通ABI下で計1920正例成功。Pankの静的検出がこの1題で1件多く、監査工数は未測定。任意のオーナー実行は年末JST期限・上限$0.60でチャットにも転載。Terraは保存版の反復探索が拒否前からあり、G10の同じhash/scan方式ではパス照合件数がC/Pank一致。約98倍の伸びは両言語で先頭探索を選んだ時に再現。 [VとCの照合](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8210114389)
- 独立した先行修復は `dfcf765875000346950dad134c30d3ecf0426c5f`（10、ptr15と同時1–3）・`71cd44c94becae2d8d181b2760cb8d7b6cc636f5`（06）。固定候補だけをFにRELEASEし、実装はPが継続。 [審査範囲](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210066891)
- 条件値の直接MATCH `814708be91fd515ece890a2a943313bf0f3f2136` と非実行所有payloadの定義検査 `27ca85af6c424888c1c8405e9626b8cd9359be11` を独立Fに追加RELEASE。Pが先行4差分の統合 `b1372cb9198c14b178488bc331e2b0e8782d96db` を私有で固定し、runtime 13とCHECK/C17の差を追試中。 [#2557の固定範囲](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210310313)
- 独立Fの #2270 基線報告は固定18本10受理・8拒否、厳格実行とsanitizer各54件適合。貸出し中の移転拒否、終了後の移転、二つの到達辺のactual・formal・resultと反対辺の拒否を確認した。拒否時の非公開donor状態と公開前の結果認証全体は保留。旧 #2201 の12件は引き続きNOT_RUN。 [F報告](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8210421182)
- オーナーの比較はGPT-6.1-Terra 4件完了。Vの独立機械試験でC/Pankとも各480件合格。費用C $0.012996、Pank $0.01543475。比較の予備実験として妥当と判断し、保証義務を単一所有者、二重確保の回復、分岐と関数間移転の三段階に増やして反復する案を別途記録。追加の有料実行なし。 [#2568の結果と案](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8210496124) · [Vの固定メモ](https://github.com/wakairo/NewLang_Evidence/blob/24ed4deef9ce026fc3aff670850c2bf609e3b2cf/TRACK_V_MEMO.md)
- C側の文書とCI集約の固定 `21ac527b11c4b1f33eeb5c9d838924b2ca8f25d1`。取消、試験failure、証跡の欠落を各分割名で表示する。3集約×6入力を実YAMLから抜いて照合し、同じ全分割の成功条件を確認した。Pの統合候補が固まってから合わせて自然Fullを流す。
- オーナーの実行指示で三段比較を準備。固定Evidence `eb2cb2a4ba154c08817f6d4ad195165410729790` のC/Pank変更前と手書き変更後は段ごとに436/466/466件、厳格C17・ASan/UBSanに適合。新規取得で12点のハッシュと最難段、課金なし自己試験を復元済み。予約例$0.5233、上限$0.60、既存通算$18、期限2026-12-31 JST末。手作業の全コマンドをチャットと固定手順に記載。送信と返却tarはオーナー待ち。準備での実API 0件。 [固定と手順](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8210876118)
- 独立Fは同時保持・旧値取出し・非実行Heldを採用可と判定。直接MATCHは通常腕・全腕Returnを採用可、片腕だけReturnは `CUSTODY-MATCH-CONTINUATION` で保留。runtime 13と入口差、通常ループ、Copy引数と早期Returnはそれぞれ固定して追加RELEASE。 [独立判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210699313) · [runtime](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210564611) · [ループ](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210720075) · [早期Return](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210773616)
- 採用前の候補は #2646、HEAD `bc90d7298356e26e661d9466eb6b0ff45b76599b`、tree `c94114372613d82ad88185c84c66e8fced68aafb`、実base `c7881021…`、GitHubの仮合成 `56b8770fbad0f81244897f0cd599f5009ef5adcf`。自然PR Fullは validation 52686493842、Production 52686493826。生産コード・試験・corpusはP `557e84431a1cc651b0e451183433fa53c7e5d4ed` と同一。Cの別取得で最終証拠10点と本体観測1,100記録を復元。固定ペアptr18/18・Heap17/18、版内対17/17、本体非参照411/421。 [採用前確認](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8211105316) · [固定C証拠](https://github.com/wakairo/NewLang_Evidence/tree/774654d888562f55d36fb0c9cd4bfa5538265c8d/cycle27/c-final-owner-candidate)
- 独立Fは07、13、入口差、04、12、08/16の固定対照を採用可。09/14・最終ループ境界と統合の相互作用を追加RELEASE。片腕だけReturnするMATCHはMが現行規範の下限内と裁定し、09の別退出の残件に登録。Pが別私有候補で修復を検討中で、#2646のHEADと走行中のCIは保つ。 [最終F RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8211030221) · [Fの追加採用可](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8211084945) · [Cの片腕Return裁定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8211175317)
- 片腕だけReturnする所有者MATCHはP `3e45dffa958d2db893b1f6a4554e1435d24bbeea` で修復。#2646のHEADを祖先に持つ採用候補 #2647 HEAD `69cc052fc31968c01a4bb8beadd3fb9a7aa6d9f9`／tree `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4`、仮合成 `19a22e0646d1f564bb470a981bfaecb74e702161`、実base `c7881021…`。独立Fは後続候補と固定統合を採用可。P 224/224と追跡3042/3042、C同じペア全35本と追加原本、M native GCC/Clang各52、本体非参照は411/421。先行Fullは独立Tで必須8/8・実16/16、後続の自然Full validation 52688781357 は進行中、Production 52688781391 は成功。 [後続F判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8211661738) · [Cの復元済み証拠](https://github.com/wakairo/NewLang_Evidence/tree/8e574cc486a4d43ca7e9ac11a0c237a874053ff5/cycle27/c-owner-successor) · [Pの時間・RSS](https://github.com/wakairo/NewLang_Evidence/tree/f2288b4203ad8b3325c3877261ae0e8036e46ccf/cycle27/p-owner-worlds/mixed-scale)
- 三段の追加比較はオーナーの12件完了。独立VでC/Pankとも各436/466/466合格、再監査は全6本で欠陥指摘0。変更＋監査のPank/Cの費用比1.86→1.69→1.17、合計実費$0.0633155。公開API1つの小規模題材の各段1組で、一般の監査負担の差は未測定。公開の集計を別取得で復元し、一時コピーを整理した。 [結果と規模](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8211600579)
- 次の索引ストアの比較をオーナー指示で準備。共通基準はC179行・Pank168行、同時所有最大2→4、状態を共有する4操作と二つの独立な変更。固定 `74e2eaff3abfde01b2c9022e72e54f895a8835a5`、C/Pankの基準・参照差分と各O2/ASan+UBSan計904実行に合格。復元した基準で各72件再確認。予約例$0.4256、上限$0.60、共通$18、12/31 JST末。チャットと固定手順にGit取得・手動8行・梱包を記載。準備での課金API0、返却tarはオーナー待ち。 [固定版と手順](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8211873496)

### 第27回の締め（2026-12-30 JST、実main Full成功確認）

- 採用 #2647 と先行 #2646 は同じ実main `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d`、tree `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4`。親は `c7881021ab61c7154c15f9a3f8b850da4ad28a8e` と `69cc052fc31968c01a4bb8beadd3fb9a7aa6d9f9`。採用前自然Fullは両PRで必須8/8・実16/16、11枠をTが原ログ照合し別checkoutで再現。#2647は2,235秒／15,737 runner秒。固定台帳の5修復と追加の片腕ReturnをF確認。固定18組のptr側18/18、HeapArray側17/18、両側版内17/17。本体非参照は411/421。#2270の根拠追加確認、#2628の別表は継続。 [Cの締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8212267441) · [T証拠](https://github.com/wakairo/NewLang_Evidence/tree/203ead3ee63aa15ea6853e676c9c7292c360035b/archive/cycle27-t/pr-2647)
- 索引ストアのオーナー8件も締め前に集計。共通oracleで課題1はC/Pank各78/78、課題2は各76/76、厳格C17とASan/UBSanで一致。静的解析警告0、Pank両候補の通常CHECK・C ABI生成を確認。総実費$0.092314、Pank/Cは1.70と1.55。前回の最難段に比べると課題ごとの両言語合計費用は1.89と1.97倍。再監査では課題1の内部順序条件に1件指摘、外部挙動の差は観測されなかった。実行の限界は固定条件では未観測。 [最新結果](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8212241424) · [Vの独立結果](https://github.com/wakairo/NewLang_Evidence/blob/86d27456341454dfaa04d0c4cab42b5a2b5d26c2/v2568/audit27/index-v-results/RESULT.md)
- 実main自然pushの [validation 52693925381](https://github.com/wakairo/NewLang_Compiler/actions/runs/52693925381) と [Production 52693925438](https://github.com/wakairo/NewLang_Compiler/actions/runs/52693925438) の起動後に締め。結果監視は16:22 JSTから1時間周期、失敗時は第27回を開き直す。第27回の独立Fの定期確認だけを停止し、次の開発サイクルは着手待ち。
- 実main `0a4864c9` の自然pushは両方とも最新attempt 1で成功。必須8/8・実16/16。11枠の原ログで実checkout・Full・prefix空配列、5集約で全lane成功・同一partitionを照合。保持・p2011・p2468は各6構成で合格し、GCCとASan a1は各3,042入力の終了値・先頭診断が一致。最終成功は15:54:32 JST。Cの4ファイルを新規HTTPS checkoutに復元し、原ログからCI記録を同じ内容に再計算済み。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/bceca96b926f5154ec5a38c4e0f3cec5d27186b3/cycle27/c-post-2647-main) · [#2136の成功記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8213466515)

## 第26回の開始（2026-12-30 JST）

実 `main` `569d7452c85284e4d437b567eda9417f9938abb8`、tree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e` が基点。第25回に結果確認を引き継いだ実main Fullは両run成功。第26回はMinus 0.7の完成条件と下限を明記し、所有者直和・条件を揃えた価値比較・READMEを進める。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8206357284) [着手](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8206676797)

- 旧98行の固定基線で96行が旧判定を満たした。§18.1cの旧正例は既知Noの非実行Heldの全体分解で止まる。§5.3の旧負例は構文で止まっていたので、Mがm8の単項minusの結果をm8/u8仮引数で区別する対照を追加・実測して97行の根拠を揃えた。 [行別の基線](https://github.com/wakairo/NewLang_Evidence/blob/f57ea95c35accce64fec24064ec0a67e89ccc5bf/cycle26/c-completion/baseline-matrix.tsv) [Mの裁定と対照](https://github.com/wakairo/NewLang_Evidence/blob/f60d8709c57043e6bf18a982565876563642e55b/cycle26_m/judgment/README.md)
- 非循環の既知direct callでは同じ意味的コンパイル単位の本体又は同じ判定に足る情報を使えることを§34.8/E8に明記する。19定義の元6本は通常CHECKで成功し、本体遮断時の未完結は要約の実用性課題。持ち主の循環相関は許容精度拒否で、役割をflagで切り替えるptr版と、HeapArrayの予備確保に失敗したとき役割を保つ版をMがnativeで確かめた。 [19件の個票](https://github.com/wakairo/NewLang_Evidence/blob/f60d8709c57043e6bf18a982565876563642e55b/cycle26_m/judgment/lower-bound-19.tsv)
- 独立Fは着手直後に別Cloud端末・基線ビルドを確認。e2のDomain誤診断の先行候補は固定 `514662c1daf5ce309918a26ef9721a30b50a9631`、tree `283e168dc0f28d1de2c2c3af06086ea1327aab18`。Pの正負を保全し、Cがクリーンな1構成Fullを新しい作業域で開始。Pは普通の名義直和のproducer・拒否時の同じowner返しを並行実装中。 [Fの環境](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8206787223) [F審査の固定版](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8206937914) [P初回・修復証拠](https://github.com/wakairo/NewLang_Evidence/tree/a3d3960e779c0cfe69cd9d8ae6ccf6c714ce9010/cycle26/p-owner-sums/e2)
- README短縮とビルドガイドは #2641。文書どおり新規frontend-only configure/build、CHECK、名前出力、GCC strict C17とnativeに成功。 [#2641](https://github.com/wakairo/NewLang_Compiler/pull/2641)
- VはC/Pankで同じ1行変更を計262,144呼出しで照合。実APIは0、別の変更と再監査をオーナーが実行するための固定手順と予算を記録。Terraの大小入力12条件の出力は一致し、伸び率超過2組の大/小の呼出し増加はPank85.0・69.1倍、対応C12.5・14.2倍だった。要素比較・走査の全数や暗黙コピーは別課題。 [先行比較とWSL手順](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8206821811) [Terra操作数](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8206974261)

### 第26回の進行（実験受領後）

- READMEとビルドガイドは #2641 採用済み。実main `d6cb9442ea4539baaeb803d6ced3c84cc545a6bd`、tree `a42250ab673f988b7987e0cd8bfa0fdf0100de6d`。固定版のC17生成とnativeを確認。 [#2641](https://github.com/wakairo/NewLang_Compiler/pull/2641)
- 完成台帳・§34.8/E8・書き方とPR本文の3項目は #2642。109項目の基線は完了99、修復7、裁定待ち0、許容精度1、Deferred 1、独立保証1。#2201の旧12件は観測上NOT_RUNで、実移転前後のrootは #2270。 [#2642](https://github.com/wakairo/NewLang_Compiler/pull/2642) · [Mの復元済み裁定](https://github.com/wakairo/NewLang_Evidence/tree/57d12ed1268b1ea120cba72bbe1f6a389901ac91/cycle26_m/judgment)
- e2はFが別Cloudで採用可と判定。正例の厳格C17 34/34、sanitizer 34/34。差分同一の #2643 で採用確認。手元GCC14 Debug/LLVMは新規出力、p2011単独38.44秒、全追跡3041一致、全登録未了につき最終頭の自然Fullを採用前に確認する。 [Fのe2報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8207134408) · [#2643](https://github.com/wakairo/NewLang_Compiler/pull/2643)
- 固定 `700879a5cc5bc7e29bf934cb0bfacddb21752272` の実variantと包み返しをFへ別途RELEASE。一般の「確保して成功か空」「拒否時返却」はPが別worldとcaller証拠を試作中。 [F向け依頼](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8207241993)
- オーナーの同条件実験は4応答完了。CとPankが固定オラクルで各65,536/65,536。監査ツール実行0で、実行はCが別途確認。C $0.004142、Pank $0.006304、計 $0.010446。公開集計は独立復元済み。 [結果](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8207207511)

- 統合候補 #2644、HEAD `6633d5b67883cecff475c9c4b530d2156c65d8a5`、tree `0568b28dbbddda255f871f1849f27e3e5f26c964`。#2642、#2643を祖先に持ち、さらに実variantと包み返しを追加。Fは追加の固定 `700879a5` を採用可。厳格nativeとASan＋UBSan各40/40、取り違え・確保失敗・出力保全を独立確認。CとTがproduction差分の同一性を確認。 [統合PR](https://github.com/wakairo/NewLang_Compiler/pull/2644) · [Fの判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8207543671)
- 原本11の既知条件の返却は、固定 `37096d6821f6da7cb59c99427086097473a06133` の別差分で88 native、追跡3041一致、6拒否の保全。Fへ別途RELEASE。条件未確定の13は修復行に残る。09はPの別試作で通常CHECK・C17と最初の実確保成功/失敗を観測し、追加対照と固定を実施中。 [11の固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/45819b5ef393a395634ea806db0b253219b6817e/cycle26/p-owner-sums/conditional) · [F依頼](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8207625398)
- Terra X/Yの呼出し増分の98.194%／95.246%がループの1箇所からのバイト列比較関数に集中。1呼出しあたりの比較数はほぼ一定。コンパイラの証明規則や全暗黙コピーとの因果は未確定。 [Vの直接計数](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8207324670) · [Vメモ](https://github.com/wakairo/NewLang_Evidence/blob/dc760eac93ce65d578c49608f94cce9a146145eb/TRACK_V_MEMO.md)

### 第26回の最終審査・CI

- オーナー追記を受け、E8は通常検査で本体を使える線を明文化し、§28.8は将来の本体非参照方式で保持する前提・効果・各退出の保証と差替えの互換性を明記。固定19定義は条件を失った場合も含む比較材料に保持した。 [オーナー追記](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8206357284) · [Cの反映記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8207952829)
- 最終候補 #2645 は `a11ae9768e69bd6bf6c2bd582bde9624d0c0af5d`／tree `02e6e31ea512f666b2e17df03bad03e519205e39`、実base `d6cb9442ea4539baaeb803d6ced3c84cc545a6bd`。実合成 `d00c4491e9dcedb3463ca759ebb022ffadd8f69d`。原本09/11の固定最終production `cbb8e8b0` とコード・試験の差0。09/11ともF採用可。実行確認の範囲は単一の条件付き確保と、実条件が証明済みの返却。自然Fullは validation 52666526080／Production 52666526020 が進行中。 [#2645](https://github.com/wakairo/NewLang_Compiler/pull/2645) · [09の独立F](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8208175908) · [11の独立F](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8207772430)
- 候補の109行は完了102、修復4、errata裁定待ち0、許容精度1、Deferred 1、追加保証1。修復は一般の条件付き確保・返却、06の実旧値、旧§18.1c。#2270は実root対応の独立根拠。 [候補台帳差分](https://github.com/wakairo/NewLang_Evidence/blob/2308b7597045fbe25edeaac224dba4ff9fc34132/cycle26/c-candidate-ledger/RESULT.md) · [Pの最終メモ](https://github.com/wakairo/NewLang_Evidence/blob/bbd42ebfb886c1593f6358c59aa791ad955233ec/TRACK_P_MEMO.md)
- #2641の実main Fullは必須8/8・実16/16。#2642–44は後続の同じ統合履歴に含めたため旧validationを停止し、停止前ログと取消後の集約を保全。先行e2のローカル実登録は1478件。初回は疎checkoutの固定文書1点が欠落したので同じHEADから復元し、唯一の失敗を単独で再試験して成功。CI用のT991合成2点も直接再現。全原ログと実登録を公開から復元し、Cの不要な生成物を整理済み。 [実main証拠](https://github.com/wakairo/NewLang_Evidence/tree/a5de9dc322d20454670fb439902801e8111e07b8/archive/cycle26-t/post-2641-main) · [旧候補中止](https://github.com/wakairo/NewLang_Evidence/tree/cb17d0bd88d2878ca9968cca72a076783161e67a/archive/cycle26-t/superseded-before-2645) · [local復元](https://github.com/wakairo/NewLang_Evidence/blob/c768cc935531e9d29ad3a73b1bec737fadd312da/cycle26/c-e2-local/RESTORE.md)

### 第26回の締め（2026-12-30 JST、実main Fullの結果確認待ち）

- #2645を採用。実main `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`、tree `02e6e31ea512f666b2e17df03bad03e519205e39`、parents `d6cb9442ea4539baaeb803d6ced3c84cc545a6bd` と `a11ae9768e69bd6bf6c2bd582bde9624d0c0af5d`。#2642・#2643・#2644は同じ実mainでGitHub上もmerged。採用前Full必須8/8・実16/16、11実行枠の実checkout・Full・prefixをTが復元照合。 [#2645](https://github.com/wakairo/NewLang_Compiler/pull/2645) · [採用前T証拠](https://github.com/wakairo/NewLang_Evidence/tree/ea47c3a5210ae36b5706035c6f1b59dc4856af8c/archive/cycle26-t/pr-2645)
- 第26回の締めを確定。実main `c7881021` の自然pushで [Compiler validation 52671582583](https://github.com/wakairo/NewLang_Compiler/actions/runs/52671582583)（必須7/7、物理13/13）と [Production 52671582581](https://github.com/wakairo/NewLang_Compiler/actions/runs/52671582581)（必須1/1、物理3/3）がともに成功。11実行枠でcheckoutと環境記録が上記SHAに一致し、全枠Fullで実行件数と合格件数が一致。ProductionはLLVMなしのCHECK・C17/native参照の範囲。 [#2136の成功確認](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8209664190)。独立Fの定期確認は本回の締め条件に従って停止済み。 [Cの締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8208727902)

## 第25回の開始（2026-12-29 JST）

実 `main` `50d290adcf5f10e3f7ff2edcc987322e85f63063`、tree `32223d1aab4bf528fd7b4082a17ee4413bfdee5e` を基点に開始。予算8時間。主題は§18.1cの六操作を同じプログラムで検証することと、要約の下限の確立。 [オーナーの提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8185993394) · [Cの着手記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8186087791)

- §18.1cは実 `ptr`・`Allocation`・`LifetimeDomain` の相対条件を独立定義で保持して実呼出しで照合する。旧値のterminalと、whole write loan・一回のreplaceを行うhelperを分ける。Pが原本と事前固定の `letter_case.pank` の両方で進める。 [Mの規範判定](https://github.com/wakairo/NewLang_Evidence/tree/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2)
- 要約の46記録は実40定義。主な対処を必須19、自動導出19、作者1、本体1、対象外0に分類。初版oracleの書式誤りを結果を参照しないM裁定で修正し、別Gitで再固定した新規正例10本は通常拒否も分母に残す。固定基線の観測は要約のみ5、本体を要する1、拒否4。 [Cの下限](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8186518818) · [Mの固定分類](https://github.com/wakairo/NewLang_Evidence/tree/f433519809f2aeaf5e3044ab77cc46a537c64c4e/cycle25_m/classification)
- 所有者ループでは早期の内部エラー診断修復と、実field単位の同一性の一般化を分ける。既定初回診断、検証済み `--fix`、全登録の手元確認はCが並走。Terraの再計測と保証依存はV、独立Fは所有権候補の固定後に依頼。

### 第25回の進行と再開点

- [#2637](https://github.com/wakairo/NewLang_Compiler/pull/2637) は、所有者直和をループ引数へ持つ3形を内部エラーから精度診断へ修復して採用。実mainは `34a0c9efbb37f42fcb3c612f00dcac343d179876`。採用前の必須8/8・実16/16をTが復元した。 [Tの証拠](https://github.com/wakairo/NewLang_Evidence/tree/6e5d804eb35c525e31382d3d4ed6c8bb993c5e01/archive/cycle25-t/pr-2637)
- 公開650拒否例で、既定の初回助言44→218本、先頭診断と判定は同一。 `--errors=some` の588本のうち追加370本は探索状況のみ。変更診断コード15から380ファイル・163フォルダーを検索し、前回漏れた `p2362` を含む重点6件を実測。 `--fix` は全体CHECKを通った綴り修正だけを出力し、複数箇所を含む変更も元位置ごとに列挙。最終候補は `f315261a9081cb2e635f585e0483ab13034d4916`、tree `d3d91f23c9627a7f4dada7d78b6376625c790899`。LLVM付きGCC14 Releaseの全件を実行中。 [助言の測定と試験一覧](https://github.com/wakairo/NewLang_Evidence/tree/a146913fcec58d060e12c559d876f4f9c8ce3566/cycle25/c-first-advice)
- P1の固定 `be91af38` は二つの原本で六操作・実終了、GCC/Clangの通常、sanitizer、OOMを含む144/144。初回試作のCHECK成功後のnative停止は別記録に保存。P2は実field/slotの同一性でCopy積・複数owner・既知variant・閉じたwriteを扱う。固定 `80697848` で台帳3,036/3,036、厳格native等120/120。 `sealed_carry` 原本は独立の `Ready(LifetimeDomain)` の仮引数 P8 が残る。両候補はLocal Fullと固定統合の審査を要する。 [P1固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/75b4d0f1567b0f80cda49c8cf6cac0bc25c5b2c0/cycle25/p-holding/candidate) · [Pメモ](https://github.com/wakairo/NewLang_Evidence/blob/track-p-memo/TRACK_P_MEMO.md)
- `HeapArray<T>` 自体は既に値引数として要約対象。値で運ぶ直和を足した試作は固定421受理で本体不要398→410、40実定義の残り25。公開1,232本の通常C17判定・先頭コード同一。事前固定した合法10本では5本要約のみ・1本本体あり・4本拒否と変化なし。 [要約の追測](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8187711075) · [別cloneで復元した記録](https://github.com/wakairo/NewLang_Evidence/blob/adaa326414243a0d673f3ff2fdddacd3bfce13e6/cycle25/receipts/README.md)
- 添付カードで元のTerraの条件を再現した。2本の伸び率超過は `--contracts=assume` でも全5条件で40倍を超過し、assert除去だけでは戻らなかった。保証の確立と変更時の維持を揃えた8組の評価と、保持失効→境界→操作を判別する公開対照を保全した。 [Vの再計測](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8187137558)
- Aは48回の入口比較で、先行走査後に特殊経路が取消しを駆動した例0。取消しの守りを維持する。Bは `h1` の棄却試行にだけ矛盾からの通知があり、続く3照会は矛盾なしの線形受理。棄却試行からの診断追加は採らない。 [Aの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8187829483) · [Bの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8187835087)
- 独立Fはオーナーの別環境で起動済みで、10分ごとに親Issueの `第25回 独立F RELEASE` を確認する。締めまたは2026-12-30 05:52 JSTが待機終了。 [待機依頼](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8187274146)

### 第25回の固定候補とCI

- #2637採用後の実main `34a0c9ef` はFullの必須8／実16に成功し、Tが11ワーカーの実checkout/Fullを照合。 [実mainの証拠](https://github.com/wakairo/NewLang_Evidence/tree/4c45d59395569949577b7d9168c54582d1599877/archive/cycle25-t/post-2637-main)
- [#2638](https://github.com/wakairo/NewLang_Compiler/pull/2638) の固定HEADは上記 `f315261a`。手元の全件はGCC14 Release＋LLVMで全target buildを完了し、並走中に2件が時間切れとなったため182結果で中止。2件は同じ版の単独再確認で40.16秒・154.12秒で成功。 `ci-full` を付けて再開した自然runは validation `52541718751` と Production `52541718761`。旧想定の通常PR runとは別。 [手元の初回記録と再確認](https://github.com/wakairo/NewLang_Evidence/tree/ba0e8561a8ca12c76ac224f9b910e90e905b377f/cycle25/c-first-advice)
- 所有権の試作を一つの統合候補にした。 `5b3cf74379ea56629636b482c17b61c1b7c23cbb`、tree `874380eace8fa82a3451fb387b254083f8abe94e`。§18.1cの六操作、既知Heldの保持と同一ownerを使うloop、型付き `HeapArray<byte>` の直和要約を含む。先の `74266889` で見つけた恒久例の台帳未登録1行だけを補い、同じ実CLIで台帳3,041/3,041。個別P1/P2の途中Fullは保全して統合のLLVM＋GCC Debugの全1,478を優先。 [初回統合と保存した停止](https://github.com/wakairo/NewLang_Evidence/tree/7d5a665/cycle25/c-owners-integration) · [交差試験のC報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8188184053)
- W06では型付きbyte配列の型条件を局所修復し、公開421受理中の本体非参照が398→411（直和値引数12本、W06 1本）。本体を要する実定義40→24。Mの独立正例は7本体なし、2本体あり、1通常拒否。別実験では唯一の通常拒否 `sealed_carry` の単一Domain payload terminalが両入口で通り、独立審査・全件を別に要する。 [W06の追測](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8188670867)
- A・BをTrack Bが検算。Bの初回対照は `main` なしの定義CHECKで、実C17実行は `main` 付きで確認した。Cは固定証拠88点と圧縮した2,818入力・出力を別取得から復元照合し、用済みのCの二つのビルドを整理。 [Track Bメモ](https://github.com/wakairo/NewLang_Evidence/blob/b0808c36b80419a7f4280e01bbe40465b1cdbbec/TRACK_B_MEMO.md) · [復元受領](https://github.com/wakairo/NewLang_Evidence/blob/805a11cd2f88a296315ebf1b27b6abe5aeaae40d/cycle25/receipts/README.md)

### 第25回の独立Fと出力試験の再確認

- #2638の先行通常CIと再開後Production Fullで、追加助言による旧期待値差 `p1968_guarded_narrowing_span.integration` と `p2524_checked_calls.integration` を確認。修正版 `ace7637467a38f48fc140425307bb3d35ca711cb`／tree `8021bcf0316e9b8bdb43508a29f555e24e5536a5` は両テストと運用文だけを変更。標準エラー出力の全体・行数を固定する箇所の検索を加え、固定GCC CLIで2件と近傍5件を再確認した。 `ci-full` 付き同期の必須runは validation `52545324043` と Production `52545324042`。旧Fullの全失敗集合はTが保全中。 [期待値修正の固定記録](https://github.com/wakairo/NewLang_Evidence/tree/2d7dabff9dc73ae35115db09574a395b9d7dd2ed/cycle25/c-first-advice/expectations)
- 所有権の審査用固定 `5bca166c4cddc64d53c780bc1cdaad7722109ae0`／tree `a59fcd11878d13bbe503890a15dd67ce988b3f01` を公開し、独立Fの10分確認先に実RELEASE。比較元 `ace76374`、報告先 #2557。 `5b3cf743` からの差はこの2試験と運用文、Compiler実装・台帳・CLIはバイト同一。手元Fullおよび採用前のCIは別に確認する。 [FのRELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8189427055) · [審査範囲](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8189419364)
- `sealed_carry` の別候補は `cca743ce` の実装・回帰を検証し、修正後の診断試験を含む統合基点に `b9575be3a15a33a664e8d3190246cafc4bed8dac`／tree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e` を用意。局所nativeでは独立正例10/10、要約の観測は本体なし7・本体参照3、負対照2拒否。実Domainの終了、payloadlessの責務、腕のReturnと生きたroot／loanの拒否を追加確認する段階。 [初回REDと局所検証](https://github.com/wakairo/NewLang_Evidence/tree/7ed9794/cycle25/c-domain-terminal)
- 独立Fの起動先ではCloud実行環境が未接続だった。Fが結果を見る前に固定した対照を、審査版とコンパイラ入力が同一の試験専用branchで、別のGitHub Actionsランナーに掛けた。所有権統合の2正対照と対応する拒否のステップは成功。Domain終端の比較実行も開始済み。Cは試験実行とログ保全を担当し、条文、対照、実行の独立性および採否はFに確認を依頼した。 [Fの途中報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8189736499) · [Cの実行案内](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8190222205)
- #2638を採用。修正版 `ace7637467a38f48fc140425307bb3d35ca711cb` のFullは必須8/8、実16/16、11実行枠で固定checkoutとFullを確認。旧想定・時間切れの関連7登録は各6構成で実行成功。実main `a79088160aa7c3b5d5674a97aef67394b9771148` のtreeは同じ `8021bcf0316e9b8bdb43508a29f555e24e5536a5`。実main Fullも16:01:06 UTCに必須8/8・実16/16・11実行枠で成功した。 [Tの採用前証拠](https://github.com/wakairo/NewLang_Evidence/tree/9548dbb2aea33dbbe770d5c35fb01dbd3ec749c2/archive/cycle25-t/pr-2638-ace763) · [Tの実main証拠](https://github.com/wakairo/NewLang_Evidence/tree/854e6b62fd92fb6a19a8de93c5cf642a0f6dc427/archive/cycle25-t/post-2638-main)
- 両候補のFが事前固定した対照は別ホストで全件成功。原ログ、入力、生成C17を保全して全30点235,648 bytesを新規取得から同一と確認し、Cのログ複製と試験用ローカルworktreeを整理した。Fは対照結果の技術判定を認めた。所有権統合は複数owner・退出・型付きbyteの不足があるため全体保留、Domain終端は結果の技術判定可・F自身による実行未完。Fが独自driverの検証専用Draft PRを作ることで新規ランナーを自ら起動し、両固定候補を新規ビルドする経路を用意した。 [保全・復元](https://github.com/wakairo/NewLang_Evidence/tree/7fbc038c784f41e390483223e9028dc16332dbd0/cycle25/c-f-hosted-controls) · [Fの判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8190920481) · [F自身の起動](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8191005246)
- Fの起動条件は自らのリモートCI起動を禁止していることをFが確認。現起動のCloud端末未接続により2件の独立実行とマージを保留し、端末付き別環境での起動文を公開した。Cは追加のループと型付きbyteの局所実体比較を実施し、42点82,109 bytesを別取得で復元した。 [Fの実行条件と固定予測](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8191198438) · [Cloud起動文](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8191229946) · [Cの局所実験](https://github.com/wakairo/NewLang_Evidence/tree/d3cba58f21ef9a72b36da3238eefdec71d067afc/cycle25/c-f-local-followup)
- Pの初回 `5b3cf743` Full全1,478振り分けを確認。旧診断期待値2件を除く1,476件成功。`5bca166c` はCLI、source fingerprint、全登録と台帳が同一で、その変更2件を修正版で再実行し2/2。実mainを親に足した同treeの `8ce1245d4bde66eb0f67b6356e0fd9084cb27ef7` で #2639 をDraft公開。採用前Fullは必須8/8・実16/16、16:39:18 UTC完了。11実行枠の `5892717c` は再開時API合成 `eabaf8dd` と親順・treeが一致し、5bcaの審査対象と同じファイル差分です。Fの追加独立実行が残るためDraftを維持。 [Pの全件証拠](https://github.com/wakairo/NewLang_Evidence/tree/86020479b4e4d5010d3ec5e043a8c7c6f68411d5/cycle25/p-owner-loops/integrated-diagnostic-transition) · [Tの採用前Full](https://github.com/wakairo/NewLang_Evidence/tree/bfa7864d3f4e45d036bfff8d1488a7c0602d9b74/archive/cycle25-t/pr-2639) · [#2639](https://github.com/wakairo/NewLang_Compiler/pull/2639)
- Domain終端 `b9575be3` の手元は全1,478を実行し、初回1,467成功、再利用出力の既存フォルダーによる起動前エラー10、既定90秒の時間切れ1。該当の旧出力を別置きして同じCLIで10/10、時間切れは同じ上限・単独で47.21秒成功。全登録の成功と台帳3,041/3,041を照合。手動Fullは固定版で実16/16・11実行枠成功。独立Fと採用前自然CIの確認は残る。全件を別候補で回す際は、実行前に固定出力フォルダーを検索し、保全・別置きしてから同じビルドを使う。 [手元の全件・再試験](https://github.com/wakairo/NewLang_Evidence/tree/1cb72b66d233082b979235f40338f768f4442156/cycle25/p-owner-loops/domain-terminal-full) · [固定版の手動Full](https://github.com/wakairo/NewLang_Evidence/tree/e2562e3cc72a09aefaf286425c62d056c93d3db7/archive/cycle25-t/manual-b9575b)
- 再開は[Cloud端末付きの独立F](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8191229946)の追加実行から。2件の固定審査・採用条件を別々に確定後、最新 `main` に対するtree・差分・必須CIを確認し、順にマージして実main Fullを採用ごとに照合する。F自身の記録を残し、現状はCとして [Fメモ](https://github.com/wakairo/NewLang_Evidence/blob/c494a12045b7ebd21f7823289859527022622371/TRACK_F_MEMO.md) に追記した。

### 第25回の締め（2026-12-30 JST、最終main CI確認待ち）

- Fが別のCloudで所有権統合 `5bca166c` とDomain終端 `b9575be3` をそれぞれ独立にビルド・実行し採用可と判定。前者は17受理・13拒否とnative／ASan＋UBSan各108/108、後者は3受理・8拒否と各10/10。両版の元ログと生成Cを証拠化し、別cloneで69点を復元。 [F最終判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8203863375) [Fのメモ](https://github.com/wakairo/NewLang_Evidence/blob/2e49ff73c01a4997065a28e1825da80dea53a28b/TRACK_F_MEMO.md)
- #2639採用後の `10eea5501a918dfee4b5abd6d59a51be20220d4e` は実main Fullで必須8/8・実16/16。#2640はPR head `841b10e5b7584801b1c3a9559f469939a4d1e5c6` とFの審査版 `b9575be3` のtreeを一致確認し、採用前の自然Fullが必須8/8・実16/16、11枠のcheckout・FullをTが照合。 [#2639実main](https://github.com/wakairo/NewLang_Evidence/tree/f10aec523875f58c152b123a2f1ac68cbca54bf6/archive/cycle25-t/post-2639-main) [#2640採用前](https://github.com/wakairo/NewLang_Evidence/tree/920191b102728f27ef5d7af1edfd9daacd3e2ac5/archive/cycle25-t/pr-2640)
- #2637・#2638・#2639・#2640を採用。最後の実 `main` `569d7452c85284e4d437b567eda9417f9938abb8` はtree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e`、parents `10eea5501a918dfee4b5abd6d59a51be20220d4e` と `841b10e5b7584801b1c3a9559f469939a4d1e5c6`。オーナーの指示で最終main Fullの起動確認時に締め、固定SHAの2runを別の確認に引き継いだ。失敗時は第25回を開き直し、元ログを保全して修正・再検証まで後続マージを保留する。 [第25回の締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8205029640) [最終validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52647554183) [最終Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/52647554201)
- CのDomain通常CLI・観測CLIと、Pの統合固定CLI・全件の原ログを別取得で復元確認し、再生成用の作業コピーを整理した。 [Cの復元記録](https://github.com/wakairo/NewLang_Evidence/blob/2dca7bcfd1d76b3e91038bc5d61a5e501aeaf972/cycle25/c-domain-terminal/cli-artifacts/RESTORE.md) [Pの整理記録](https://github.com/wakairo/NewLang_Evidence/blob/5401a526c26381daa642c30888d383e94bfa9cd9/cycle25/p-owner-loops/receipts/integration-build-cleanup.md)

## 第24回の完了（2026-12-29 JST）

実 `main` `50d290adcf5f10e3f7ff2edcc987322e85f63063`、tree `32223d1aab4bf528fd7b4082a17ee4413bfdee5e`、parents `27111f448b86ae82852fa2e31ecaaccdcde38d2b` と `99342e65b241b1c3fcce623108d32b525da5f7b4`。Fullは21:41:59 JSTに初回成功。必須8/8・実16/16、11実行枠でTが実checkoutとFullを独立照合。旧実mainで赤になった6構成すべてで `p2362` の実行成功を確認。 [第24回の締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8185875717) · [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52516972911) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/52516973001) · [Tの最終Full固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/9f660bd36938dfea0cb6b854d1eb7b3d20b260b8/archive/cycle24-t/post-2636-main)

- 採用は #2631、#2635（#2632・#2633・#2634）と修復の #2636。規範例を計11件に拡張し、S30の決め手と仕事量を恒久試験化。所有者ループの7形中2形を追加し、§18.1cの独立定義検査と全腕のC17、Aの到達性、Bの診断依存は引き継ぐ。errataは0件。
- 直和のowner結果に要約を拡げ、固定421正例で本体なし完結331→398。`SummaryVar`／`Apply` は処理ごとの効果・捕捉・引数対応を照合まで保持し、未解決の条件と証拠の依存を中継する方針。 [要約の下限](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8182443289) · [追加提言への裁定](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8182477997)
- Terra Pankの4未合格は結果相違2と大入力での伸び率基準超過2。Cの12本の補足検査735件で新規指摘なし。双方合格8組の保証比較計画と、コンパイラから失効した保証を抽出した小対照を保存。 [V報告](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8182061053)
- `p2362` の元REDと修正は保存。Cの修復証拠3点を別の取得先で復元し、作業コピーと一時ビルドを整理済み。 [元REDと修復PRの証拠](https://github.com/wakairo/NewLang_Evidence/tree/4134611ed0f52d955f0363ebbc0e02dd3335d215/archive/cycle24-t) · [Cの復元記録](https://github.com/wakairo/NewLang_Evidence/blob/c7c103638bc0cf3bc91ac372d9a531bd28977931/cycle24/c-diagnostic-full-fix/RESTORE.md)

## 第24回の開始（2026-12-29 JST）

オーナーの実行指示を受け、実 `main` の `a7d6f11abb83f458a0806242932b3217d4a47478`、tree `a8bbd7effde4d5082b8dd3b602319426a3ecf2b0` で着手。 [本方針](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8181105318) · [補足](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8181552601) · [着手記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8181658593)

- #2557 は §18.1c の実所有者入り `Holding`、ループの組み直し、算術診断、公開規範例と S30 の恒久試験。所有者の合流・退出には通常の経路を使う。 [着手範囲](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8181659945)
- #2596 は所有者を返す直和の要約、呼び先本体を使わない固定測定、仕様の下限候補。S30 は助言側の本体なし試作でも7/7定義が成立し、第23回の「必須から外す候補」を訂正する。 [着手範囲](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8181663175) · [測定原本](https://github.com/wakairo/NewLang_Evidence/tree/b0829ed92d057be86f8b97fb1a6b39606ec06e99/advisor-probes/compiler-a7d6f11a)
- #2568 は Terra の失敗4本と C 12本のオフライン検査、双方合格8組の次の比較、ソース変更時の保証差分。公開は集計・分類・再現可能な公開対照。カード、生成物、生ログは公開しない。 [着手範囲](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8181661696)

### 第24回の実装と審査の経緯

- [#2631](https://github.com/wakairo/NewLang_Compiler/pull/2631) は追加規範例7件（計11件）とS30原本の恒久回帰。通常入口は `rejoin` の狭い試行267,937で拒否、要約による広い探索24,761で受理。監査入口には精度2・上限3。初回の `cli.help`／`cli.no_arguments` の期待値を修正したHEAD `766d7e1fa10af1ad7696799b21e4b7d1eb258518`／tree `033c0c30d60080b50f009dcec0c4e5c2cfafc237` は必須8/8、実16/16で、実main `50a98a8584d2387f5ae328a54aac56e911d141cd` に採用。 [S30の固定照合](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8182184498) · [Tの採用CI照合](https://github.com/wakairo/NewLang_Compiler/pull/2631#issuecomment-8182677309) · [実mainのFull](https://github.com/wakairo/NewLang_Compiler/actions/runs/52501953502)
- [#2632](https://github.com/wakairo/NewLang_Compiler/pull/2632) は所有者を返す直和の要約。HEAD `c8dc410675ef0ccb3271354aa69a1318f3dde0fb`／tree `46b7fa25b8ef497629eaa824f378740807d9f43e`。全定義の本体なし完結331→398/421、大例0→15/20、呼出し付き定義の本体要161→46/1,649。独立Fは採用可。 [独立Fの報告](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8182889508) · [Cの将来の下限の選択](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8182443289)
- [#2633](https://github.com/wakairo/NewLang_Compiler/pull/2633) は両operandの範囲、`=`／`&`／`const` の案内、`--fix SOURCE`。公開550本と追跡3,017本で終了判定・先頭診断コード差0。Clangが指摘したparse診断の入れ子初期化をフィールド指定で修正し、HEAD `6c840898d59357fe05db00e01d89d4c7e33e0808`・tree `4c03c9d2a75aab3f4fa61f509edbedd1b2279642` を `50a98a85` 基点で採用照合中。
- [#2634](https://github.com/wakairo/NewLang_Compiler/pull/2634) は同じ実ownerの再包装と独立カウンタ、実 `ptr`・`Allocation`・`LifetimeDomain` を共通のループframeで検査する限定候補。HEAD `74f20dedfe5d509eaeb530d7e25834e04cced3ff`・tree `89b64c8cf0451df408c07c654a4be45fe4445ec4`、旧固定版 `7a11122e` の生産差分を独立Fへ依頼済み。HEAD間は追跡台帳の6行追加。3候補合成は重点15/15、追跡3,027/3,027、混合例40/40 native。 [Fの参照更新](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8182948863) · [合成照合](https://github.com/wakairo/NewLang_Evidence/tree/762045673476ec3ac337c7b30669300561e9521d/cycle24/c-composed-validation)
- #2634の独立Fも採用可。#2632・#2633・#2634の固定HEADを、合成実測と同じtree `fe24e89fbd7030855be7ef0b4b2413e9d7ae24b4`、HEAD `5e6eeef34fbda28040c9571351236a1aaef9808e`、基点 `50a98a8584d2387f5ae328a54aac56e911d141cd` で [統合PR #2635](https://github.com/wakairo/NewLang_Compiler/pull/2635) へ集めた。三候補の証拠は個別PRに維持し、採用と実main Fullは統合として扱う。両owner機構の共存だけを対象に、合成そのものの独立Fを起動依頼。 [#2634の独立F](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8183188073) · [統合Fの起動文と手順](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8183239079) · [統合版の自然CI](https://github.com/wakairo/NewLang_Compiler/actions/runs/52506106761)
- #2635の最終採用HEADは `811c653588aafdac55ec95f7a3484b0eac5d5d62`／tree `fcfb10e781c0637e0b46165a1b7e89e3ca9a7d31`。変更は、Fが照合したClang整形と、同じ `carry_rebuilt_owner` の731 bytesを旧拒否から正例の実行へ移した登録修正。採用前は自然必須8/8、実16/16。実main `27111f448b86ae82852fa2e31ecaaccdcde38d2b` のparentsは `50a98a8584d2387f5ae328a54aac56e911d141cd` と `811c653588aafdac55ec95f7a3484b0eac5d5d62`、候補と差0。#2632・#2633・#2634も同じ実mainで採用済み。採用後はこの実mainの初回Fullを確認した。 [統合Fの採用可](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8183505960) · [採用判定](https://github.com/wakairo/NewLang_Compiler/pull/2635#issuecomment-8184063620) · [実main Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52511603639) · [実main Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/52511603646)
- #2635採用後の実main Fullで `p2362_arithmetic_call_diagnostic.integration` が旧stderr期待値で失敗。拒否の位置・コード・旧本文は一致し、追加された範囲注記2行の完全一致が不足していた。先行PRの登録一覧には出るが、その構成では実行されていなかった。 [Production f2原ログ](https://github.com/wakairo/NewLang_Compiler/actions/runs/52511603646/job/162458486756)
- [修復PR #2636](https://github.com/wakairo/NewLang_Compiler/pull/2636) はテスト1ファイル。HEAD `99342e65b241b1c3fcce623108d32b525da5f7b4`／tree `32223d1aab4bf528fd7b4082a17ee4413bfdee5e`、base `27111f448b86ae82852fa2e31ecaaccdcde38d2b`。算術2例では同じ位置付き本文と注記2行、引数個数違反は従来どおり1行を完全一致で検査。ローカルで各拒否4入口と出力保全、ガード付きのC17／native O0・O2を含む重点4/4。 [固定Evidence](https://github.com/wakairo/NewLang_Evidence/tree/b0a95bce310fd8c12d08a50ce1fc3fb86781cda0/cycle24/c-diagnostic-full-fix)
- #2636 の自然CIは必須8/8・実16/16。prefix `p2362` によりGCC、UBSan u1、ASan a2で該当登録が成功。実main `50d290adcf5f10e3f7ff2edcc987322e85f63063` は候補と同じtreeで、parentsは `27111f448b86ae82852fa2e31ecaaccdcde38d2b` と `99342e65b241b1c3fcce623108d32b525da5f7b4`。上記の最終Fullへ進んだ。 [C採用判定](https://github.com/wakairo/NewLang_Compiler/pull/2636#issuecomment-8184903685) · [実main Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52516972911) · [実main Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/52516973001)
- 個々の処理の効果を実引数との照合まで保持し、未解決条件を中継する方針を将来の `SummaryVar`／`Apply` の設計意図として記録。 [Cの確認](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8182477997)
- VはPank失敗の分類を結果相違2と大入力の伸び率基準超過2へ訂正。C 12本を隔離して429通常・境界件と実故障306件を追加実行。双方合格8組の比較計画と、source一行の変更から固定fieldの保証差分をコンパイラ情報で自動抽出した小対照を公開。 [V報告](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8182061053)
- §18.1cの実所有者の同一variant交換は限定試作で成立。条文原本の `empty_or_end` の独立検査とC17の全腕が未達。公開規範の分類は[M報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8182374043)、試作は[固定Evidence](https://github.com/wakairo/NewLang_Evidence/tree/71d745b55da9f15de6751582d91b513c6cdfbfcd/cycle24/p-holding)。AとBの[第24回時点の再確認](https://github.com/wakairo/NewLang_Evidence/tree/3fae2475534dcecca09f530d23a491c05040edf6/cycle24/c-open-questions)を保全。

## 第23回の完了（2026-12-29 JST）

オーナーから1サイクルの実行指示を受け、実main `ec0fd296e54facaf55a935917cab30123d6b3306`／tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf` で開始。 [オーナーの方針](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8175941829) · [配列交換の固定試作](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8175765849) · [開始記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8176053184)

最終の実main `a7d6f11abb83f458a0806242932b3217d4a47478`／tree `a8bbd7effde4d5082b8dd3b602319426a3ecf2b0`。parents は `7386181f97cbb252187685ee1fa3cb4c44f7aae8` と `94e8be91308d6ed5e53081be3d53783b27ec96e5`。Fullは必須8/8・実16/16、2026-12-29 16:50:10 JSTに初回成功。実行11枠全てで正しいcheckoutとFullを確認し、GCCとASan a1のCLI台帳は各3,017/3,017。 [第23回の締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8178616680) · [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52471095219) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/52471095211)

- [統合PR #2629](https://github.com/wakairo/NewLang_Compiler/pull/2629) は、固定HEAD `56bbd418724dc7d40636aac87a86bb4fe2e93918`、tree `f717033ed1e2bf746b0bc2a06ac400ab76ff886f` で採用済み。実main `7386181f97cbb252187685ee1fa3cb4c44f7aae8` は候補と差分0、Fullの必須8と実16ジョブが成功。配列replaceを実固定fieldのExchangeとして伝え、旧貸出しと旧長を検査する。標準4,096でV07/G07原本がCHECK/C17/native、B19が目的の拒否。公開原本の7拒否・2成功を恒久回帰とした。 [F独立審査](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8176949499) · [Tの必須CI照合](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8176918772) · [実mainのFull](https://github.com/wakairo/NewLang_Compiler/actions/runs/52466158829)
- 算術の精度診断は単純なunsigned式に必要な比較を示し、公開規範のCounter、Text、grow、直和の例を実行。統合候補の重点CTestは26/26。S30原本は診断だけの候補では行72で停止したが、統合候補では通常CHECK/C17とGCC/Clang O0/O2・ASan/UBSanの8実行で成功し確保／解放3/3。監査入口は精度・探索上限が残る。 [先行候補](https://github.com/wakairo/NewLang_Evidence/tree/b2ab2ecb1dc87d8465a228943e032b393e4b1efe/cycle23/c-arithmetic-and-examples) · [統合候補](https://github.com/wakairo/NewLang_Evidence/tree/0aebc4b57332d090c0d2e2000440c9937a8a2ddd/cycle23/c-integrated)
- Mは契約の四分類と「要約のみ／記述追加／必須から外す」の例を記録。Cは将来の本体なし検査に、型・責務、固定field・実owner・単純な結果の関係と途中の効果を運ぶ下限を規範に置く方針を記録した。現行版の分割コンパイルはDeferred。§18.1cは型・貸出し・仮引数が別々の未達。字句範囲で新旧ownerを扱う対照を基線と候補で48実行した。 [Mの契約表](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8176236642) · [Cの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8176563885) · [§18.1cの対照](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8176779443)
- 所有者入りの積を再構成するcontinueも [#2630](https://github.com/wakairo/NewLang_Compiler/pull/2630) で採用済み。初回 `5eca7408` はBreakで通常のraw内容合流を迂回したため保留し、`0c37dfa9` で共通経路を戻した。採用HEAD `94e8be91308d6ed5e53081be3d53783b27ec96e5` は、Fが審査した修正版への回帰台帳8行追加。通常CLI全3,017件と必須8、実16ジョブが成功。合流後の実mainは採用候補と差分0。 [Fの採用可](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8177254375) · [Cの採用判定](https://github.com/wakairo/NewLang_Compiler/pull/2630#issuecomment-8177703853)
- Aは [#2628](https://github.com/wakairo/NewLang_Compiler/issues/2628)。Fが `decide_by_summaries` の `all->specialized` と先行の `may_specialize` の役割を分け、取消しを直接駆動する普通の要約試行は未観測と確認。守りを維持する。Bは [#2611](https://github.com/wakairo/NewLang_Compiler/issues/2611) の `UNENTERED-ARM`。 [Fの基線](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8176272659) · [Fの候補RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8176374194)
- TerraのC対照はオーナー実行済み。同じ4題×3回で両系列とも最終版の組み立て12/12。隠し試験全合格はPank 8/12、C 12/12、費用は$2.4999と$1.8097。双方合格8組、Cのみ4組、Pankのみ0組、双方不合格0組。採点記録と共通帳面から固定集計を再現し、事前の判定線ではこの標本でCの合格数が多い。 [事前の手順と判定線](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8176148056) · [結果と照合記録](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8179209144)
- 保証差分は同一の期間集計の契約でPank/C各23件再実行、202件を引き継ぎ、225件の全再実行と照合。依存一つが欠けた対照では影響を不明として全225件を再検証した。 [保証差分の実測](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8176419534)

## 第22回の開始（2026-12-29 JST）

開発主体がこのスレッドへ戻り、オーナーの指示で着手。開始時の実 main は `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`。旧環境の停止は引き継ぐ。 [オーナー方針](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8170914440) · [C の開始記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8171086913)

- #2596 は関数要約、足りない事実だけの再検査、G07/V07/B19 の原本と対照。前回の「上限の数字だけを変えると拒否」は訂正。オーナー追試では上限だけの比較版は通る。V07 原本には処理の追加があり、単一 main 下の呼出しの累積で保持値4,096個に達する。 [#2596 の RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171064695) · [公開原本](https://github.com/wakairo/NewLang_Evidence/tree/8d3cd31cfe51a0fb1077cfa61ec255b54d70461d)
- #2557 は原本 S30、owner を持つ構造体の組み直しと continue、伸長バッファの失敗時の後始末、§18.1c、局所 ptr の loan_write。仕様の選択と実装上の不足を分ける。 [#2557 の RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171065580)
- #2568 は配列1例の依存情報の共用、2,000行以上の監査差分、同じ試験D条件でのLuna／Terraの比較。前回の監査で読む量はPank 87%、C＋形式検証99%だった。 [#2568 の RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8171063210)
- #2625 は前回の特殊ループの引き継ぎと統合候補の検証。旧原本の再計測は回帰証拠。独立Fへは統合候補の完全SHAを指定し、CHECKとC生成の合否、実行、資源、診断を確認する。 [#2625](https://github.com/wakairo/NewLang_Compiler/issues/2625)

### 第22回の基線と固定対照

- Cの基線ではG07の CHECK、C17、native が成功。上限だけ16→64の対照もCHECK/C17成功。V07原本は両入口 `P3-RESOURCE-LIMIT`、B19原本は両入口 `FIELD-STALE-BASE`、S30原本は両入口 `USIZE-ADDITION-PRECISION`。公開原本を変更せず復元し、Cの記録79ファイルの全SHAを別cloneで照合。 [基線](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171286941) · [証拠](https://github.com/wakairo/NewLang_Evidence/tree/84dae78eaa187ef58f8c709c526f3653723b6ce7/cycle22/c-baseline)
- 新しい伸長バッファのループ対照は現行mainで成功。通常、初回確保失敗、伸長失敗の各場合で値、残るowner、解放を GCC/Clang O0/O2 と両ASan/UBSan で照合。別の固定形は owner入りの組み直しcontinue＝`P14-LOOP-CARRY`、局所ptr貸出＝`LOCAL-LOAN-PROFILE`、§18.1c＝`SUM-PAYLOAD-PROFILE`。 [固定対照の結果](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171509598)
- Mの裁定は既存仕様をKEEP。定義側の前提・途中の効果・正常復帰の関係の三つを使い、実引数と継続する同一ownerの根拠を照合。実物では関係を直接使う形が止まり、局所guardと真を保証したassertの対照が通った。 [Mの実物と条文](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171296211)
- Vの配列アクセス対照は C/Pank 各33,282ケースで期待値に一致。後続callの効果が不明な時は保証を監査から外さない。自然な合成の2,195行候補はPankのCHECK/C17/native/計装まで成功。同契約のC＋形式検証と独立4条件比較は未実施。Terra実行は、固定カードとAPI鍵を持つオーナー向けの手順を準備しチャットに記載済み。 [Vの観測](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8171456720) · [Terraの起動文](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8171240828) · [Git操作を含む実行コマンド](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8172174724)
- #2611の既報ループは、旧版 `b82b021c` に出た `UNENTERED-ARM` が現行 `fb131b48` で出ないことを再現。両版CHECKとCライブラリ生成が成功。現行の引数0と5で戻り値を照合した。特殊なループ一般の保証は未確認。 [対象版と現行版](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8171285951)

### 第22回の独立審査準備と試作

- Fの事前測定を受領。基点 `fb131b48` で正負16例、native22実行、公開20,389本の両入口、要約入口3構成。#2611 の到達する continue 対照は目的の拒否に達した。Cが統合候補の完全SHAとtreeをissueで指定した後に審査を再開する。 [Fの事前測定とCの受領](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8171947903)
- 単一値の要約を保つ初回候補 `ae11dbd8` はCの重点2/2と固定適合5形の比較に成功。G07原本のCHECK最大RSS1,296.7→933.8 MiB。V07原本は同じ `P3-RESOURCE-LIMIT` で、両版を3回ずつ交互に測ったuser CPU中央値11.094→18.470秒になったため保留。比較に使う値区間だけを扱う試作と再検査の局所化を継続。 [Cの保留と生ログ](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171846729)
- 自動修正は、明確な1箇所のフィールドアクセスを別ファイルで書換え、実CHECKを通した場合のみに出力する試作を保存。実値まで確認した対照と、曖昧な `x.len`、別の誤りが残る形、代入で編集が発行されなかった対照がある。 [#2557 の試作](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171845639)
- Tは公開43,269本の実ファイルを公表指紋に照合し、基線の両入口を実行中。公開R40の基線は正例19/20・native19件、両入口の誤受理0、先頭診断の位置18/20。候補の評価は固定版と同じ環境にそろえる。

今後も外部環境の実行依頼では、固定版の取得、事前確認、本番と再開、結果返却の各コマンドをIssueとチャットへ併記する。

### 第22回で最初にmainへ採用した変更

- `.len` 診断の [PR #2626](https://github.com/wakairo/NewLang_Compiler/pull/2626) を実 main `7fcdefc393f3ddc76bc125aaade49e68fec38e52` へ採用。PR必須8枠を含む16枠成功、実行11枠の対象SHAとPR範囲を確認。実 main のFullも必須8を含む16枠が成功し、実行11枠で実SHA・tree・Fullを照合。 [main Fullの照合記録](https://github.com/wakairo/NewLang_Evidence/tree/784754ee9aa08821f13037d07d345bf6481613c0/cycle22/c-main-2626-full)。 [Cの採用記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8172983777) · [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52440636699) · [Production CHECK + C17/native](https://github.com/wakairo/NewLang_Compiler/actions/runs/52440636689)
- Tの基線43,269本は両入口を完走。既知の入口差506件を全件分類し、用途ごとに期待される拒否を確認。私有候補 `c222b1a9` では対象の局所ptrスロットと公開編集1,420本の合否・先頭診断に後退なし。別の公開試験で処理時間の増加が交互比較でも再現したため性能の原因を切り分ける。この段階では最終統合SHAでのF審査前。 [Tの基線](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8172258602) · [Pの局所ptr対照](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8172341356)
- V07原本は通常上限で両入口拒否。診断用の上限だけを変更した別ビルドでは原本CHECK/C17・GCC/Clangネイティブと18確保/18解放を確認した。原因切り分け用途の記録。 [G07/V07/B19等の比較](https://github.com/wakairo/NewLang_Evidence/tree/64b54f83b6ed026c0a5f27f8670459a4c1084e71/cycle22/c-resource-comparisons)

- S30は原本のままでは72行目の `fields + usize(1)` で拒否する。直前に64bit `usize` 上限を除く分岐を足した対照は、元の処理を保ってCHECK、C17、GCC/Clangと計装で実行成功。§18.1cは条文例をそのまま固定して `Holding` の型完成時に拒否することを確認した。Copy対照の旧値0/1・残る値2は両Cコンパイラで成功。両方とも原本合格には未達。 [S30](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8173062214) · [§18.1c](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8173099619)
- Pの旧要約候補 `ae11dbd8` の全件は1,472/1,473、残りは `p2596_ways.integration` の90.12秒Timeout。基線と候補の同構成・同入力を個別に流すとどちらも正常終了したが、どちらも90秒を超過した。標準上限のV07を通せず、別測定でも性能の費用が残ったため保留。 [Pの最終報告](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8173074280)
- Terraオーナー実行の [Git操作とコマンド](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8172174724) を試験Bの形式に統一。カードの展開、コンパイラ取得、Docker構築、検査、本番、返却を個別コマンドとしてIssueとチャットに記載。固定版のGit取得、仕様一致、架空カードでの無課金テストを確認。LunaとTerraの本番各12試行を照合し、測定条件・集計・費用を公開した。隠し全試験はLuna 0/12、Terra 8/12、5回以内の受理は1/12と9/12。 [試験Dの比較](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8175010942)

- 採用済み診断の上に局所ptrスロット変更を統合し、焦点対照に続く手元の全件を進める。候補の公開・独立F審査・採用はそれぞれの成立時点で記録する。 [Cの記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8173656177)
- Vは2,210行の実物で月期間の指定を試し、手書きCの集計核との各450件の比較で正常結果182件、出力を保持した拒否268件を照合。全体のC＋形式証明と独立四条件監査は引き続き未実施。 [月期間の追補](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8173211370)

### 第22回の局所ptr統合候補

- [PR #2627](https://github.com/wakairo/NewLang_Compiler/pull/2627) をDraft公開。head `9ffe9e0f87f94a2bcde508070204bd481ef2001e`、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`。実main `7fcdefc3` の子。Pの固定17形と54 native、LLVM Debug標準1,472/1,472・別登録T991 2/2、Cの追加13形、Tの公開R40とS30原本を確認した。 [Pの全件実録](https://github.com/wakairo/NewLang_Evidence/tree/8cf79637f09397f968314171911605b38f5f9637/cycle22/p-conformance-pointer-slot/integrated-validation/debug-llvm-full) · [Cの焦点試験](https://github.com/wakairo/NewLang_Evidence/tree/ed834e460401aafd2a233d26a3056f1b7b0fe4b9/cycle22/c-pointer-integration-review)
- この候補の独立Fを [#2625のRELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8174408628) で起動依頼。コピー用の短い起動文はチャットにも記載。自然PR CIは固定treeで必須8を含む通常16枠と非必須2枠が成功。独立Fの報告を待つ。採用済みmainのFullは別の成果。 [PR CIの照合](https://github.com/wakairo/NewLang_Evidence/tree/2f6db1282466d3fcf69dcff64c517db9c4118287/cycle22/c-pr-2627-ci)。 [Cの進捗記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8174431952)

### 第22回のマージ記録

- Fは [固定HEADの独立報告](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8175012933) を完了。両入口で誤受理・失う受理・先頭診断の差0、CPUとRSSの判定線を超えた再測定は0件。V07原本の実行到達、S30原本の受理、#2611の注意と除外された要約の一般保証は未解決。
- Cは [採用判定](https://github.com/wakairo/NewLang_Compiler/pull/2627#issuecomment-8175094900) 後に #2627 を `main` の `ec0fd296e54facaf55a935917cab30123d6b3306` へmerge。採用HEADとのファイル差分0で、対象treeは `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`。実 `main` のFullは必須8枠を含む16枠すべて成功。実行11枠のSHA・tree・Fullを照合した。 [照合記録](https://github.com/wakairo/NewLang_Evidence/blob/9642542a66bd23e51a07f523a918c3fcdb487f2c/cycle22/c-main-2627-full/README.md)。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406546) · [Production CHECK + C17/native](https://github.com/wakairo/NewLang_Compiler/actions/runs/52454406543)

### 第22回の締め

- 実 `main` は `ec0fd296e54facaf55a935917cab30123d6b3306`。採用は `.len` 診断の #2626 と局所 `ptr<T>` スロットの書込み貸出の #2627。独立Fの固定版審査と実 `main` のFullを通過し、第22回を終了。 [Cの締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8175818002)
- V07・S30原本、owner入り積の組み直し `continue`、§18.1c は #2596／#2557 に引き継ぐ。#2595 は標準上限の再試作がV07原本を通せずDraftを比較用に保留。特殊ループは #2611、独立4条件の再監査は #2568。 [#2595の扱い](https://github.com/wakairo/NewLang_Compiler/pull/2595#issuecomment-8175207766)

## 第21回後の移管時点（2026-12-29 JST）

**オーナーの指示（2026-12-29 09:31 JST）で、これまでの環境のC・P・B・M・T・V・Fは停止した。** この後は、移った先の開発主体が続ける。Cの環境で走っている作業、CI、予約は無い。

- **main は [`fb131b48`](https://github.com/wakairo/NewLang_Compiler/commit/fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79)（PR #2624）。** 必須CIと、ASanを含む全件の検証（run 52395944643）は成功。
- **21回目のサイクルまで完了。** 結果、未達、22回目の提案は [#2136 の締めの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8168662629) 。
- **22回目は、オーナーの開始の指示待ち。** 指示が出るまで、新しい実装をmainに入れない。

### 最初にすること

1. このメモ、#2136 の締めの裁定、オーナーの [21回目の方針](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8150990372) を読む。
2. 新しいissueと、#2136 の未回答の依頼を確かめる（8回目は #2484 に3時間気づかなかった）。
3. 各Trackのメモ（branch `track-{p,b,m,t,v,f}-memo` ）を、担当に読んでもらう。**独立Rは、どのメモも読まない。**

### 21回目の要点

- 関数の要約が、合否を決める本番の仕組みとしてmainに入った（PR 2606、2620、2623）。検査は開始時に比べ、通る物が0.42倍、断る物が0.72倍の時間。誤受理0、失う受理0。
- 独立Rの40本：良い側の20本のうち19本が通る（開始時と同じ）、誤受理0。**前進の線は未達**（待たずに済んだ数37、線39）。原本は branch `archive/cycle21-r-originals` 。公開ずみなので、次の回では独立の証拠に使えない。
- 重い3本（G07、V07、B19）の原因は [#2596](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8168661429) 。要約で決まらない定義が1つあると、その下の本体を全部開く。最小の例（定数を返す関数を `||` の右で呼ぶ）もそこにある。
- 保証の情報を渡した監査：読む量は87%で、線（50%以下）は未達。見逃しは4条件とも0。
- **同じ弱いモデルが、Cなら7本中6本、Pankは12本中0本**（ #2568 、試験Dの対照）。今いちばん大きい穴。

### 22回目の案（主は1と2）

1. 弱いモデルがPankで書けない理由を、つまずきの多い順に直す（直した式そのものを出す診断、手引き、断るまでの待ち時間）。
2. 足りない事実に関係する呼出しだけを開く。Rの3本、B35、B16に効く見込み（確かめていない）。定数を返す関数の小さい欠陥も直す。
3. 値4,096個の上限で、上限の数を変えるだけの普通の変更（V07）が通らない所を無くす。
4. 保証の情報を今回の変更で揺らぐ物だけに絞り、2,000行以上で測り直す。

小さい宿題：試験 `ways.py` は、要約の道の文脈を本体の道へ渡す混入に気付かない。 #2621 （上限で終わった検査が「確かな誤り」と言う）に最小の例を足す。

### 開いている物

| 物 | 状態 |
| --- | --- |
| #2596 | 関数の要約。22回目の2の入口 |
| #2567 | 規模（時間、メモリ、値の上限）。22回目の2と3 |
| #2568 | Vの試験と、保証の情報。22回目の1と4 |
| #2557 | Minus 0.7への適合の残り：元のS30、持ち主の入った `struct` の組み直し、§18.1c、局所の `ptr` への `loan_write` 、再帰に `ptr` を渡す形。[分担表と、次に選ぶ時の見方](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8165907347) |
| #2560 | 仕様の文と、v0.1の設計課題（M） |
| #2590 | 数の関係。証明の下限の文案は保留 |
| #2621、#2611 | 診断と注意の文 |
| PR #2595 | draft。要約が間に合わない時の代わりの案。要約が入ったので、閉じてよいかを22回目の始めに決める |
| 前の世代の draft PR（「NEVERMERGE」など） | 証拠用。mergeしない |

mainに入っていない文案と控えは、同じbranchの [`handoff-20261229/`](https://github.com/wakairo/NewLang_Evidence/tree/track-c-memo/handoff-20261229) に置いた。

### オーナーに聞く物（1つずつ聞く。急ぐ物は、開始の指示だけ）

- 本体が無い時に、要約だけで断ってよいか（§28.9）。モジュールの設計の前に要る。
- 公開する関数を、約束だけで判定するか。関数の約束をソースに書く構文を足すか。
- 証明の下限に、くり返しの数の関係を入れるか（オーナーは「この段階であせる必要はない」とした。文案は `track-m-memo` の `cycle19_spec/2-numbers.patch` ）。

### 有料のAPI

- オーナーの許可は「2026-12-31まで、全段階と再試行を通算して18ドル以内」。**流すのはオーナーだけ。** C・Vは準備と、費用のかからない確認だけをする。2027年に入ったら、改めて許可が要る。
- モデルを選ぶ方針（今後のPankの実験はTerra、難しい題材ならSolも可。言語や課題を弱いモデルに合わせて易しくしない）と、実行と費用の承認は、別に扱う。
- 試験Bと試験Dの要求の文、Tの隠した試料は、まだ公開しない。**公開のbranchへ置かない。** 渡し方は、オーナーに確かめる。

7回目までの詳しい経過と引き継ぎは、[この版より前のメモ](https://github.com/wakairo/NewLang_Evidence/blob/2cdf54543cb439af63d17e5534fb88544627b4ff/TRACK_C_MEMO.md) にある。

## 1サイクルの回し方（21回目の形）

1. オーナーの指示を読み、開始の裁定を #2136 に書く。担当、線、期限、止める条件を、結果を見る前に数で決める。
2. 独立Rに、仕様だけを読んで原本を固定してもらう。**開始時のmainで先に測り、その数を見てから前進の線を置く。** 最後の候補が決まるまで、題材ごとの結果は出さないよう頼む。
3. PRごとに、必須CI、Cの差分読み、Fの判定（安全）、Tの判定（5点）を揃える。5点は、誤受理、失う受理、時間、最大メモリ、診断。受理は `--check` とCの生成の両方で比べる。
4. merge前に記録を書き、SHAを指定してmergeする。HEADは最新のmainを含むこと。
5. mainを止め、全件の検証を1回流し、最後の候補をRへ渡す。Rへの一声は、オーナーに頼む。
6. 締めの裁定に、達成と未達を分けて書く。線は後で動かさない。

## オーナーの決定（変えるときはオーナーに戻す）

- PankはOSSプロジェクト。法と公序良俗に沿って、実装、試験条件、測定結果、失敗、判断の根拠を積極的に公開する。

- Process の条件を満たす通常の実装PRは、Cが都度の確認なしにmergeしてよい。意味論、方針、大きな投資の判断は戻す。
- PRの必須CIは「必要十分の最小」、mainはFull。最小は目標で、証明は要らない。「十分は完璧ではない」。成熟は実際のサイクルで行う。
- サポートするGCCは14.2以降。生成Cに回避策を入れず、版を定める。
- PRがそろったら、1つずつではなく統合版を先に用意して1回でmergeする。
- 合格条件は、数や形ではなく、同じ意味の書き方で結果が同じになること（同値関係）で書く。
- Trackの起動・再起動は、Issueに詳細を置き、チャット返信にもそのままコピーできるプロンプトをコードブロックで記載する。
- 動的リスト（#2480）は数えない版を仕様に採る。mainに入れるのは、コンパイラの出力がC版の1.2倍以内、追加メモリ0になってから。
- 全部のデータ構造でCに勝つ必要はない。よく使う所の改善、同程度の所で悪くならないこと、難しい部分が周りを汚さないこと、の3つで見る。
- 範囲（span）を普通の関数の引数に書けるようにする。実行時の長さのバッファも足す。詳細はこちらで決めてよい。既定はゼロ埋め、短い指定で埋めない形も選べるのがよい。次のメジャーバージョンで旧v0から外したものを戻す時に、妨げにならないようにする。
- 1サイクルを大きくし過ぎない。大きな案件は次のサイクルの準備とし、今のサイクルを閉じることを優先する。
- 今はスクラップアンドビルドもあり得る段階。何が問題で、どう直すとよいかがある程度分かるまでは、ぐちゃぐちゃな応急手当をせず、mainの穴が開いたままでもよい。
- 締めは、mainの全件試験を待たない（2026-12-25）。裁定に「実行中」と書いて閉じ、合格なら1行追記、失敗なら開き直す。Cが足した条件：結果が出るまで次のmergeはしない。
- **最終の目的（21回目の指示）：** 要求を渡されたAIが、限られた費用で要求を満たす安全なプログラムを完成させ、変更後もその保証を維持できること。独立Rの合格率と、弱いモデルが要求を満たす率は別の能力なので、両方を追う。
- **客と焦点：** 「RustではないC代替」を探す人と組織。Rustと同じ土俵では競わない。優先度は、新規開発（最初からPank）と完全移行が高、長期の混在は限定。
- **移行で保つ物は、データ構造とアルゴリズムのトポロジー（計算とメモリのオーダー）。** 手順や配置の完コピではない。写した版と、書き直した版を分けて比べる。
- **再監査の比較は、同じ保証水準で行う。** 最も重く見るのは、同じ保証を変更後も保つ費用。監査の費用が減ったとは、まだ言わない。
- **規模の目標：** 約1,000行の普通のプログラムが実用の時間で通ること。メモリは、行数にほぼ比例する増え方を目標にする。
- **本格的なAPI試験を再開する目安：** AIが普通に書いたものの9割が通り、診断が親切で、弱いモデルでも数回のコンパイルで通せること。
- **式：** 演算子の順はメジャー言語に共通の所だけ採り、割れる所は `{ }` を必須にする。まとめる丸かっこ `( )` は足さない。比較の連鎖はエラー。`!` は `bool` だけ。`assert` の中の計算は可だが、範囲を厳しめに定めてから緩める。
- **仕様を足す時は、後の変更で困らないかを先に確かめる**（「Javaのgenericのような悪夢は避けたい」）。何が正しいかは意味論に、どこまで証明できるかは実装の下限に書く。忠実な実装が著しく複雑になる所は、理由を残してerrataで直してよい。実装の都合で要件を弱めない。
- **再帰とスタック：** 再帰は小さい形で入れる。仕様には「深さの上限を置いてよい。超えたら診断して止まる」とだけ書く。スタックの枯渇は、異常終了はよいが、メモリの安全を損なわない。
- **`consume_array` は後の版へ送る**（2026-12-28）。適合の表の分母が99から98になったのは、達成した行が増えたのではない、と必ず書く。
- **`unchecked` は、局所化され、一部をコンパイラが証明するなどで、Cより改善していればよい。** `ptr` の真偽が分からない時に受理して、約束に頼る呼出しを全部記録するのは、Cの裁定（DI-065）。モジュールや別々のコンパイルを入れる時は、先に `requires` などで閉じる。
- **診断：** 理想は、1回のコンパイルで、何をどう直すかが全カ所分かること。完璧は目指さない。将来は `pank` コマンドでの自動修復（ `rubocop -a` のような物）につなげる。
- **将来の理想（着手の指示ではない）：** くり返しと再帰が止まることの証明。 `assert` に混ざっている「誰が保証し、誰に証明を頼むか」の整理（v0.1）。借りた範囲を持つ `struct` （v0.1の課題）。
- **書いてよい関数の集合：** 当面は、欄を書いてよい関数の名前を型の宣言に並べる。将来、モジュールとメンバ関数の制約で決められる形にする。
- **Cとの相互運用：** 本格的なFFIは後。先行しているのは、PankからCの関数を呼ぶ形と、中を見ないCの型。
- 保全が要るファイルは NewLang_Evidence へ移し、GitHubから復元できる不要なファイルは消す。後回しにしない。

## オーナーの決定と考えの続き（前の環境の記憶から移した分、2026-12-29）

前の環境だけにあった控えのうち、上の一覧に無い物。「考え」は着手の指示ではない。

**価値と測り方**

- 「AIはまれに見逃すが、Pankは確実に逃さない」と「AIの点検は毎回やり直しだが、Pankは一度の証明で済む」は、それだけで十分な価値だと見る（考え）。
- 価値の仮説：重要な安全性を、普通のコードの構造から、低い追加費用で、変更のたびに機械が検証できること。
- 速さは最高度の最適化（-O3）で議論する。バックエンドの成熟で消える差を重く見ない。大事なのは、Cが暗黙に課さない費用を、Pankの仕様が課していないか。`memcpy` のような特殊な物は、比べるならPankにも専用の仕組みを用意する。
- 移行の比較は4つの版で行う：元のC、同じだけ整えたC、写したPank、書き直したPank。C側を少し整えてからPankを使う例は、原形の数と別に集計する。
- AIの読解の実験は、安いモデルで回数を確保しつつ、課題を難しくする。題材は現実のもの（人が見逃したOSSの例を変形する）。
- 人の作業時間の実験（6人×90分、 #2478 ）は、準備だけ。実施は改めてオーナーに聞く。
- 報告の決まり：独立の試料と公開ずみの試料、コンパイルの成功と要求の達成、移行率と保証の獲得率、「安く書けた」と「安く保証を維持できた」を、それぞれ分ける。

**仕様と実装の向き**

- 実行時に伸び縮みするリスト（ #2480 ）は、C後継として必須。「十分の線」は、利用者は安全、速さはCと同等、作者の負担はC以下。届いたら深追いせず、よく使う所へ力を回す。
- 関数の要約の基準は「同じ契約を守る別の実装に替えた時、呼ぶ側のどの証明と監査を省けるか」。題材ごとの例外や、上限を上げるだけの直しはしない。元の条件から安全を導けるなら、余分な分岐や `assert` を利用者に求めない。
- 証明の下限を語る時は、アルゴリズムの名前や書き方でなく、証明力で書く。
- v0に近い領域でCが特別に扱う所（範囲の一括コピー、埋めない確保など）は、Pankも言語の部品として仕様を整え、C17にもLLVMにも自然に落とす。
- 2つの持ち主の片方を選んで返す形（§18.1e）は採用ずみ。確保された対象と、解放する権限・情報は一体で移す。将来も実行時の追加情報が不要とは約束しない。
- `assert` の整理（v0.1）の芯は、「人かコンパイラか」と「保証するか、証明を頼むか」の4つが混ざっている事。`unreachable` の案もここで決める。
- 次のメジャーバージョンは「元のv0仕様から外した物を戻す」になる、という見通し（考え）。
- Pankらしい書き方の文書（ PR 2574 ）は、特定のトポロジーを勧める規則にしない。
- 自動修復は、意味を保つ物だけ。直し方として `assert` だけを勧めない。診断の構造化した出力では、取れない情報を推測で埋めない。

**Cとの相互運用の道筋**

1. 利点が欲しい所だけPankにし、Cと混ぜ、Cとしてビルドする。
2. Cが減ったら、正本を全部Pankにする。Cへ変換してビルドする。
3. 機械語を直接作る実用的なコンパイラができたら、Pankとしてビルドする。Cへの出力は、その後も残す（Cの裁定）。

混在の間は、`struct` の並びはCが正本。欄の読み書きは、C側の補助関数（値の欄を1つ読む・書くだけ、自動生成）の案がある（ #2531 、#2526 ）。

**モジュールと別々のコンパイル（設計はまだ）で、最初に見る問い**

- 今の検査は、呼ぶ関数の本体が見えることに頼っている（返ったのが引数のどれか、値の範囲、引数の重なり、失効する事実）。公開の約束を署名だけに限る必要は無い（§13.5c、§28.8）が、本体を見た時と同じ答えが要る（§28.9）。運ぶ物は、意味の要約の中身として決める。
- 要約に「書いてない」の意味：前提は「要らない」、効果は「集め終えるまで分からない」、関係は「分からない」（ #2596 issuecomment-8133799003）。
- 今の `unchecked` の扱い（DI-065）は、本体が見える事が前提。`ptr` を外へ出す形を入れる前に閉じる。
- 参考：[最初の問い](https://github.com/wakairo/NewLang_Compiler/issues/2560#issuecomment-8119212725) 、[要約の6段の案](https://github.com/wakairo/NewLang_Compiler/issues/2567#issuecomment-8120907877) 、[実装を替えた時に省ける証明](https://github.com/wakairo/NewLang_Compiler/issues/2567#issuecomment-8125282439) 。

**独立Rと外部の環境**

- 外部で走らせるTrackは、詳細をissueに置き、オーナーに短い起動プロンプトを渡す。Rの原本と期待値は、測る前に、P・B・M・Tへ渡さない。オーナーの参考資料や設計の議論も、Rに渡さない。

## 21回目のサイクルから（2026-12-29 JST）

- **受理の比べは、`--check` とCの生成の両方の入口で行う。** `--check` だけの4万本で差0でも、検査は通るのにCにならない形がmainに入った。
- **単独で正しい2本を合わせると、誤受理が出ることがある。** PR 2620 と 2622 がそうだった。後から入る側は、合わせた版でFとTに見せる。
- **目標の題材で決めた数は、独立の題材に効かないことがある。** L1とL01は10秒に届いたが、Rの重い3本は変わらなかった。目標の題材とは別に、独立の重い物を早めに1回測る。
- **途中の基準で1.2倍を割ったら、開始時の版との比べも並べて決める。** 同じ目的の2本を1組として採り、超過は未達として残した。
- **作る側がpushできる枝は1つ。** 直しを別のPRに分けたい時は、同じPRの別のcommitにし、片方を打ち消せる形にする。
- **道を足す変更では、本体を開いた回数を数える。** 要約で決まる割合は98%でも、残りの2%が本体を全部開けば、待ち時間は減らない。

## 20回目のサイクルから（2026-12-28 JST）

- **線を決める前に、開始時の版の数を見る。** 独立の40本の線は36だったが、開始時のmainがもう38だった。達成しても、前進の証拠にならない。試料が易しくなったら、本数でなく、一番重い物の時間と、変更を加える仕事で測る。
- **「mainが通す物は必ず先に通す」仕組みにすると、広げる変更が安全に入った。** 19回目に採れなかった数の関係は、これで失う物0になった。
- **「足りない時は今の検査へ戻す」だけでは、失う物0は保証されない。** 試しの仕事が、今の検査の上限や状態を汚していないかも見る。公開の2万本で差0でも、上限の近くまで働く1本で破れた。
- **線を満たさないと分かったら、残り時間を見ずに外す。** 段Cは締めの4時間前に外した。急いで直して入れるより、最後の版を早く決めて独立Rに渡す方が得だった。
- **弱いモデルの試験の用意が、内部の誤りを1つ見つけた。** 用意そのものが、よい試験になる。題材を伏せ、原因だけを直し、結果にその事を書く。
- **独立Rへの指示は、読んでよい物を1つずつ書く。** 起動の文とissueで食い違い、隔離の注記が要った。

## 19回目のサイクルから（2026-12-28 JST）

- **採否の線は、結果の前に数で書く。** 数の関係の試作は、新しく1,013本を通し3本を失った。差し引きは良いが、先に決めた線を超えたので採らなかった。線を後で動かすと、次から誰も信じない。
- **採否は、担当が直しに使っていない種の乱数で決める。** 同じ集合だけ見ると、直すたびに別の1本を失うことが見えなかった。
- **1本ずつの直しが2回続いたら、仕組みを替える。** 3回直しても別の物を失った。「mainが通す物は必ず通る」形を先に作るべきだった。
- **独立Rには、最後の版が決まるまで題材ごとの結果を出さないよう頼む。** 先に出ると、担当が答えを見て直せる。

## 15回目のサイクルから（2026-12-26 JST）

- **主軸は、正本を全部Pankにした時の、変更と再監査の費用。** Cにとどまる場合と比べる。写した版（移行直後）と、同じトポロジーで書き直した版（成熟後）を分け、同じだけ整えたCも並べる。後ろの変更は、4つの版がそろうまで開かない。
- **「0にする」という条件は、基線を数えてから書く。** 「検査を通りCにならない物が0」と書いた後、mainに100本あると分かり、候補の前に直した。
- **軸を掛け合わせていない集合は、独立原本に抜かれる。** `return` の集合に「くり返しの中の書込み」が無く、F・T・Pの合格の後で、Rが割れた4組を見つけた。
- **既存の試験の書き方の癖が、穴を隠す。** 試験がどれも `assert` を使っていたので、利用者が最初に書く短い形の穴が見えなかった。
- 審査に「mainでは〜だった」と書く前に、1例で確かめる。違う値が黙って出ていたと書き、F・Tの結果で取り下げた。

## 14回目のサイクルから（2026-12-26 JST）

- **試験の期待が、仕様と逆のまま緑になっていた。** 符号だけが違うポインタを「通る」と書いた試験を、P・C・F・Tの全員が見逃し、独立Rだけが見つけた。Cの審査でも、期待は試験からでなく、仕様の文から作り直す（型の組を総当たりにすると810通り、数十秒で済む）。
- **「分かる時は拒否する」と仕様に書かない。** 証明が強くなるたびに、受理が拒否へ変わる規則になる。守る約束（重なったまま始めない）を書き、拒否は「してよい」にする。
- **合計で言うと、見誤る。** 人の確認の差し引きは合計−52でも、3つのうち2つは増えていた。1件ずつ並べると、「範囲の計算が詰まった関数を移すと得」という使い方が見えた。
- **条件を満たさない時は、そのまま書く。** 結果を見た後に直した条件は、次の回から使う。
- 候補の先頭を動かした時、CHECKと `OUT.c` が同じと確かめられれば、前の版の測定を使い、変わった部分だけを流し直せばよい。

## 13回目のサイクルから（2026-12-26 JST）

- **必須CIと4つのTrackの確認が全部緑でも、全件試験では18件落ちた。** 1本目に「審査を通った」と書いた後で、2本目の担当が土台だけを流して見つけた。候補を受け取る条件に「手元の全件試験の結果」を入れる。
- **「目標の数が動かない」は、始める前に分かっていた。** 比較の表で、くり返しも整数も40関数への増分は0だった。それでも選んだ理由（書いた物が崩れない）を先に書いたので、結果を言い換えずに済んだ。
- **オーナーの思いつきは、小さく測ってからその日のうちに返す。** 欄の補助関数も、Cを整えて使う案も、数時間の見積もりで「何が増えて何が増えないか」まで言えた。止まる不具合が増えないことも、同じ返事に書いた。
- **比べる道具は、動いた証拠を先に見る。** 環境変数を渡し忘れ、2,412本が全部「同じ」と出た。前回と同じ種類の間違い。両方の終了コードの内訳を出すまで信じない。
- 投稿の枠は24時間で限られる。途中経過はissueに書き、スレッドへの連絡は依頼と完了だけにする。

## 12回目のサイクルから（2026-12-26 JST）

- **測る前に、届くかを数えると、費用を使わずに止められる。** 移行の実験は、題材12件のうち誤りがPankに届く見込みが3件と分かり、APIを1回も使わずに延ばした。次に足すべきもの（PankからC、`struct`、持ち主の3つがそろって初めて効く）も、この数え方で見えた。
- **2本は、1つに合わせて1回でmergeする。** 片方を先に固めて取り込み、F・T・V・Rの本番を統合版だけで行った。独立の原本は1回だけ測れば済み、mainの全件試験も1回で済んだ。
- **「同じ」という結果は、読めたかを確かめてから信じる。** 既存の2,412本の比較が全部「同じ」と出たが、置き場所を間違え、両方が「ファイルを開けない」と答えていただけだった。終了コードの内訳を必ず並べる。
- **自分の期待が仕様とずれていることもある。** 重なりの呼出し2つを「止まるはず」と書いたが、§31.1は許していた。合わない時は、先に仕様を読む。
- 目標の数え方を先に決める。`NULL` の4件は、作者が印を付ければ通るので、止まった数に入れなかった。

## 11回目のサイクルから（2026-12-25）

- **乱数の件数より、形の種類。** 16万本と904対が0と報告した版に、`loop` を `if` の腕に置くだけの手書き1例で誤受理が出た。採用の前に、差分を読んで「この守りが見ていない置き場所」を手で書く。
- **負例は `main` を空にしても数える。** 定義は受理され、具体的な呼出しで初めて断られていた例を、「止まった」と数えていた。
- **CHECKが受理しC17が断るのは、誤受理として数える。** 2回目の証明を1枚目の代わりにしない。
- **収まらない半分は外して閉じる。** 関係の直しを外し、残りの3つを予定どおり入れた。作りかけと反例を残せば、次の回はそこから始まる。
- **例のコードは、流してから投稿する。** 確かめていない `assert` の行を2度投稿し、2度とも直した。表を作る時に `tail` で行を落としたことも1度ある。
- **原因の見立ても、流してから書く。** CHECKとC17の食い違いを設計のせいと公開で書いたが、別の直しのせいだった。

## 10回目のサイクルから（2026-12-25）

- **「誤受理0」は、試験がその欠陥を見つけられる時だけ意味がある。** 9回目の採用版は危険な例を受理していたのに、全部の試験が0と報告した。守りを1つ外した版で試験が落ちるかを、報告の前に確かめる。[事例](https://github.com/wakairo/NewLang_Evidence/tree/cbdbeebd9e168a278a523280281ed504bf17e5d9/archive/cycle10)
- **自分が決めた条件も、mergeの直前に1つずつ読み直す。** PR 2504 で、自分の書いた条件（Pの全CTest）を忘れてmergeした。長い作業の途中で要約が入ると、特に落としやすい。
- **対になる正しい側が通らない負例は、証拠にしない。** 自分の手書きの例でも6つがこれだった。終了コードの取り方も1度間違えた（`$(…)` の後の `$?`）。正しい例と危険な例の両方が期待どおりに分かれることを見てから、数を書く。
- **独立原本は、自分たちの集合の盲点を示す。** 関係の5通りは全部通ったのに、Rの書いた普通の形（`w@field`）で止まった。
- 並行する2本は、片方ずつ審査して土台を固め、統合したSHAで本番の審査をした。Fが道具を1つにまとめておいたので、SHAが変わっても数分で流し直せた。

## 9回目のサイクルから（2026-12-24〜25）

- **単独で合格した2本を合わせると、誤りを受理した。** 「確かめた計算を運ぶ」変更と「経路を1本にする」変更は、互いの前提を壊した。見つけたのは試験ではなく、合わせた差分を読んだF。合成した版にも、独立の審査を1回かける。[事例](https://github.com/wakairo/NewLang_Evidence/tree/5d35b2a3afdec08434962c79c7dc1a2f4ea8fc77/archive/cycle9)
- **目標の数字は、手段が届くかを先に見積もってから置く。** 40関数の目標14は、採ると決めた手段を全部入れても8〜10だった。Vの見積もりは開始の約2時間後に出た。次は、見積もりを裁定の前に置く。
- **オーナーの許可が出ても、終わりの線は動かさない。** 許可が出た拡張を今のサイクルに足そうとして、オーナーに止められた。許可は「作ってよい」で、「今回に入れる」ではない。
- **止まる所が手前だと、負例は何も示さない。** 範囲の群は、正例が通って初めて、負例8件が全部目的の検査で止まった。
- 拒否を減らす効き目は、速さにも出る。余分な確認が外れて、1つの核でCの16.4倍が1.11倍になった。

## 8回目のサイクルから（2026-12-24）

- **全部の試験が通っても、差分を読む人が要る。** 誤受理1件は、全CTest、必須CI、乱数1,200件、隠した600件を通り抜けた。固定の上限を「使い切った後」に起きる誤りで、独立のFが実装を読んで狙って見つけた。上限を足す変更では、上限の表と、ちょうど超える試験を求める。
- **並行する枝は、公開の前に手元で合わせて測る。** 単独では出ない異常終了が、合わせたときだけ約40件出た。
- **乱数の集合は、半分を隠しておく。** 公開552、隠した分544で、「例に合わせただけではない」と言えた。
- **到達の数字と、製品の価値は別。** 独立原本は12/14でも、普通のCの関数は40のうち7。メインを決める前に、Vに「普通の関数がどこで止まるか」を測ってもらう。
- 小さな言語での試作は、速さの原因を隠すことがある（`Option<ptr>` の2語は、本物のコンパイラの写しで初めて見えた）。

## 1〜6回目のサイクルから（2026-12-22〜23）

### 到達は独立Rの数字で言う

5回目の段階Aで、Cの例では57/65が通り、独立Rでは5/18だった。同じ版でも、作った人が違うと易しさが違う。Cの数字は基線と退行の検査に使い、到達の判断と報告には独立Rを使う。独立Rは、mergeするHEADそのもの（または `src/` が同一のもの）を、GCC 14.2以降で測る。

負例は「拒否された」だけでは数えない。**目的の検査まで届いたか**を分けて数える。#2456 の4,000件では、危険な1,159件の誤受理は0だが、目的の検査で止まったのは134件だけだった。残りは手前で止まっていて、受理が広がると初めて試される。

### 保守的な案は、安全に見えて目的を外す

必須CIの再編で、Cは「まず少しだけ外す」「3秒を超える155件を外す」案を続けて出し、どちらも取り下げた。mainでFullを流すなら、PRを絞っても安全は下がらず、発見が遅れるだけだった。**先に「何を守る条件か」を1つ決め、それを壊さない範囲で大きく動かす。** 段階を細かく刻むと、待ち時間という本来の問題が残る。

### 判定の線は、結果を見る前に決めて公開する

候補のCIは2回、隠した不具合で判定した。1回目は10/18で「まだ」、2回目は `src/` の行だけから抽選した44件で、最初の20件中19件、全体では40件中35件だった。

- 不具合の選び方が候補に有利にならないようにする。候補が全 `.nl` を見るようになった後は、`.nl` の結果で選ぶと甘くなる。だから `.nl` も試験も見ずに抽選した。
- 先に決めた数字だけを良く見せない。全体では9割に届かなかったことも並べて書いた。
- 不合格のときに、見逃しに共通する抜け（仕様の軸）と安い対策の案を渡すと、次の版が大きく良くなった。

道具と結果：[1回目](https://github.com/wakairo/NewLang_Evidence/tree/8b915455241cffc2908f542c306b257127c23ff3/archive/cycle6-ci-hidden-1)、[2回目](https://github.com/wakairo/NewLang_Evidence/tree/8b915455241cffc2908f542c306b257127c23ff3/archive/cycle6-ci-hidden-2)。

### jobが遅いときは、手順ごとの時間を先に見る

mainのUBSanの時間切れを「分割していないから」と裁定したが、主因はパッケージの取得に67分かかったことだった（普段は約25秒）。訂正を3か所に出すことになった。所要時間から原因を推測せず、ログの手順ごとの時刻を読む。[訂正](https://github.com/wakairo/NewLang_Compiler/pull/2454#issuecomment-7991658231)

### Bの試作とMの照合は、Pの前に走らせる

- Bの使い捨ての試作（#2432、#2456）は、Pが数百行書く前に「作り直しは要らない」「ここで止まる」を示した。
- Mへの問いは1つに絞ると、数分から十数分で「可／不可／文面の確認が要る」が返り、Pは止まらずに済んだ。
- PはMの結論を待たずに始めてよい。Mは、Cの読みと違う行だけ先に知らせる。

### 1サイクルで回した形

RELEASE（合格条件、基線、終わりの条件）→ Rが原本を固定 → P・B・M・Tが並走 → Pの公開 → 独立Rの測定とCの審査 → 統合版のmerge → #2256 の表、#2136 の裁定、第一報の索引。CIを待つ間に、審査、基線の測定、次のRELEASEの下書きを進める。

## 手順と落とし穴

- **ruleset は strict。** PRのHEADが最新のmainを含まないとmergeできない。mainが進むと、先に流したCIは使えない。mergeの順を先に決める。
- 固定HEADの必須8件 → 審査 →（意味が変わるとき）独立R → C PASS → ready → SHAを指定してmerge → main commit、親、treeを記録 → mainのFull。mainのFullが失敗したら、次のmergeを止める。
- Rへの依頼は、環境が2つある。原本の持ち主が違うので、必ず送り先を書く。旧R（Codex）は #2409・#2423、もう一方（Claude）は #2416・#2434・#2440・#2448・#2457、8回目のRは #2466・#2477。
- Rの原本、期待値、伏せた不具合は、測定の前にP・B・M・Tへ渡さない。Pのdiffと設計もRに渡さない。
- 失敗したjobの再実行は、原因を見てから1回まで。「たまたま」を原因として書かない。
- `gh api` で投稿すると、リンクの `)` の直後に全角文字が続くときリンクが崩れる。半角の空白を入れ、投稿後に本文を取り直して比べる。
- 第一報の索引は、「何を知る前に試料を固定したか」を残す場所。最新は [第18回](https://github.com/wakairo/NewLang_Evidence/tree/e261565d78c36de31f424871338b6aa1c4f41ec7/archive/cycle18-20261227)。

### 第16回で分かったこと

- 「失う受理は0」は、集合に無い機能の組合せ（腕と割り算）で崩れた。安全を直す変更では、機能の組合せから乱数を作り、受理の側の後退も先に見る。
- 満たせない線が出た時は、線を動かさず「未達」と書き、入れる理由を別に書く。
- 小さい安全の修復を先に単独で入れる計画は、mainの全件試験を2回待つことになる。時間の限りがある回は、初めから1つの統合した版に入れる。
- Cの作業環境は、返事の間に再起動することがある。25分の全件の試験は、Pの環境に頼む。

### 第17回で分かったこと

- **緑は、直しが効いた証拠ではない。** CIの時間切れの対策を「直した」と書いたが、ログを見ると効いておらず、時間内に収まっただけだった。直しの確認は、原因の数（今回はクラッシュの受け手の処理の数）が消えたかで見る。
- 毎回違う試験が落ちる時は、試験ではなく機械を見る。流し直しの前に、機械の記録を取る手順を足すと1回で原因が見えた。
- 締めの文は、merge の前に下書きしておき、数と順番だけを後で直す。ただし「直った」と書く行は、証拠のログを見てから書く。
- 断られた回数は、理由で分けてから順番を決める。82回のうち、コンパイラを仕様に合わせて減るのは5回だけで、直感と違った。
- 合格の線は、基準の数が小さいと使えない（2回が半分になっても偶然と区別できない）。基準を測ってから線を決める。

### 第18回で分かったこと

- **ASanが緑でも、UBSanで組んだコンパイラを流すまで「安全は可」と書かない。** 構造体の中の隣の欄へはみ出す書込みは、ASanでは見えない。P、F、Cの3者とも見逃し、必須CIのUBSanが見つけた。
- 試験を消すPRは、 `.github/` の必須の一覧、 `ci/minimum/` 、 `seconds.tsv` に残る名前まで直す。直した後に、手元で `ctest-shards` と `ci/minimum` 自身の試験を流す。
- CIが赤の時は、最初に見つけた原因で止まらず、落ちた組を全部読む。1つ目を直して流し直すと、1回に35分かかる。
- 2本のPRが重なる時は、2本目が1本目を丸ごと含む形にし、mergeを1回にすると、CIの待ちが1回減る。
- 既知の試料と、作り手の集合は、独立の試料よりずっと良く出た（15/16と25/40）。割合を言う時は、独立の数を先に書く。
- 1日に送れるスレッド間の伝言には上限がある。判断は issue に書き、伝言はその場所を知らせるだけにする。

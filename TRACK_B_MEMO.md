# Track B メモ

設計の監査と使い捨ての試作で得た教訓。製品への採否はCが決める。**独立Rは、このメモを読まない。**


## 2026-12-28（第20回）入口の `assert` を呼ぶ所で照合する試作（#2596 issuecomment-8136176018）

- Cが案アを採用（試作まで。issuecomment-8135876347）。道具は `b2596_uses/stops.py`、乱数は `gen_stops.py`。
- 乱数1,000本、入替え13,969回で外れ0。普通のプログラム76本では、入口の前提が2個しか無く、効く所がほとんど無い。製品化は急がないと提案した。
- 落とし穴：替えた実装が途中の関数の安全の証明を壊すと、問いの前に断られ、外れに見える。問いを抜いた版も聞いて分ける。
- 次：段Aの要約が来たら段B。`swap.py --with rewrites/…` を製品の答えで流す。

## 2026-12-28（第20回）前提を呼ぶ所で照合する部品の比較（#2596 issuecomment-8135865154）

- 公開の12か所のうち10か所は、呼ぶ側がCなので消えない。消えるのは25と36だけ。呼ぶ側もPankなら11か所を示せる。
- 「棚の札」の `assert` 24個のうち、人が読む物は11個に減る。
- 提案は案ア（入口の `assert` を照合して知らせる。構文なし）。要約の「前提」には入れず、別の欄「止まらない条件」にする。段Bの記録も、安全の分と分ける。
- 道具は Evidence の `b2596_premise/`。Cの採否待ち。

## 2026-12-28（続き）AIが書き直した実装での入替え（#2596 issuecomment-8135677924）

- 決まりで選んだ58個：届く証明167件、やり直し5件、外れ0。5件は、持ち主を返す関数を道具が弱められないための、要らないやり直し。事実を使う所を狙った14通りも、外れ0。
- 見つけた物：結果を `return` で返すと「結果 <= 引数」が呼ぶ側へ届かない（`rewrites/minimum.py`）。直接の呼ぶ側は通るのに、さらに外の関数から呼ぶと断られる物が2通り（`book` の `least`、`days_in_month`）。後の方の正確な場所は未確認。
- 使い方：`swap.py --with rewrites/<組>`。段Aの要約が来たら、同じ組を製品で流す。

## 2026-12-28（第20回の先行）呼ぶ側が使った事実の記録（#2596）

- 投稿は #2596 issuecomment-8135340450。道具と結果は branch `claude/project-thread-5wjbzu` の `b2596_uses/`（`55be57d8`）。
- 求め方：証明の途中で印を付けない。一番弱い約束で検査し直し、通れば何も使っていない。通らない時だけ、事実を戻して1つずつ外す。
- 記録の単位は「関数と、同じ場所を指す引数の組」。関数だけにすると、`w(t, t)` の形で外れが出る。
- 34,154回の入替えで外れ0（製品の要約ではなく、Pankのソースで作った弱い約束での数）。
- 次：段Aの要約ができたら、事実を選んで外せる口を使い、`swap.py` の答えの部分を製品に替えて流し直す。
- 落とし穴：外れの自動の仕分けに記録そのものを使うと、記録と同じ欠陥で外れを隠す。わざと落とす版で確かめる。

## 2026-12-28（第19回）約束を守る別の実装に替えた時に、呼ぶ側で省ける物の表（#2567）

- 投稿は #2567 issuecomment-8125282439。道具と結果は branch `claude/project-thread-5wjbzu` の `b2567_swap/`（`b61eb180a`）。
- 1つの関数だけ本体を残し、ほかを署名しか守らない実装にする測り方で、482個のうち478個が通る（配列を入れ替えない時）。残り4個が要ったのは、結果の上限だけ。
- 次：要約の実装の後に `alone.py` を流し直し、検査し直した関数の数を測る。使った事実の記録は、まだ無い。
- 落とし穴：1つずつ替える測り方だけだと、2つの呼ぶ先のどちらかの事実で足りる所（`web` の `decode`）と、作業の上限で断られた物（`book` の `account_of`）を取り違える。
## 第18回 #2584 診断をJSONでも出す着手点（2026-12-27）

- 版: compiler の `claude/project-thread-5wjbzu` の `21d542b9`（土台は `5c4acd41`）。mainには入れていない。結果と次の判断は #2584 issuecomment-8121622578。
- 作り: `src/report.c` が1つのデータから文とJSONを書く。欄は `docs/diagnostic-json.md`。渡せない情報は `null`。
- 次: 証明済みの事実。`INTEGER-ARITHMETIC-PRECISION` を出す所で `nl_integer_expression_range` を聞くのが入口。
- 教訓: 見せる直しは、機械で当てて検査し直すまで信じない。変数で割った結果は、2か所に書くと検査器が同じ値と見ない。名前を付ける。

## 第18回の準備 #2584 1回の検査で誤りをまとめて出す（2026-12-27）

- 版: compiler の `claude/project-thread-5wjbzu` の `5ae06d51`。PRは第18回の開始の後。結果は #2584 issuecomment-8119728434。
- 作り: 合否を決めた後、子プロセスでソースの写しを直しながら検査し直す。検査器は変えない。9秒で alarm が止める。
- 数: 合否の違い0（22,378本）、試験A 16／16、Tの公開 56／60、消した確かめ 827／827。
- 残り: 並べる順番と、同じ原因をまとめること。`a + b << s` の先の検査。
- 道具: `claude/project-thread-5wjbzu` の `b2584/`。
- 落とし穴: 検査の間でだけ時間を見ても、1回の検査が18秒かかると止まらない。プロセスを分けて止める。

## 第17回 #2576 生のバイトの操作の実装（2026-12-27）
- PR 2578。表は #2576 issuecomment-8111615958。道具はEvidenceの branch claude/project-thread-5wjbzu の `b2576/`。
- 意味の核（ `nl_raw_apply` ）は定数の範囲だけなら前からあった。足したのは、ソースの入口、変数の offset、合流、C。
- 事実は「バイトごとの Defined」と「この値の offset は書いた」の2つで足りた。§34.1の下限はこれで届く。
- 届かないのは、くり返しで全部書いた後の読み。「iより前は全部書いた」が要る。
- 表に書いた `into_slot` と `erase_slot` の行を1つ誤り、実装して気づいて直した。値を作らない限り、バイトは残る。
- 故障の注入で、試験の弱さが見つかった。`work(定数)` を呼ぶと、呼出しの時の再検査が誤りを拾い、定義の検査の穴を隠す。
- 1回目のmergeの統合版（PR 2579）とは2か所、PR 2577 とは1か所重なる。どれも両方の行を残せば済み、合わせた構造体の大きさは `NLRawRegionEntry` 200、`NLSemanticContext` 216。

## 第17回 #2567（イ）検査のメモリの原因（2026-12-27）
- 結果は #2567 issuecomment-8111503424。道具と表はEvidenceの branch claude/project-thread-5wjbzu の `b2567/`（4b9b7ded）。直すのはP2。答えの使い回しの比較は、Cの裁定で途中で終えた。
- Cにする時の約3.6倍は、公開関数の証拠を最後まで全部持つこと（約半分）と、1つの世界に足しながら検査して写しが大きくなること（約半分）。
- 封印の78%は、関数の表と構文木。写さない「もしも」の版で、`web` のCHECKは1,979 MBから993 MB。
- `book` の12 GBは、`report` の定義の検査で、呼び先の証拠を全部残すこと。封印は0.1%。値の表の99%以上が同じ中身の重複。
- 133行の例は、再検査ではなく64腕の上限で止まる。
- 使い回しの試作Aは `calls-2x8` に効き、`calls-3x5` と `book` に効かない。経路の1つが通っただけで「検査ずみ」にすると、診断が変わる。
- 次に聞かれそうなこと: P2の直しの後に、同じ道具で内わけを取り直す。

## 第16回 #2559 C1に上流の後の8件を当てた（2026-12-26）

- 8件とも初稿で通過、直し直し0。メモリの誤りの修正は8件に無く、その効果は判定保留。
- **変更は、前の契約を静かに壊す。** 変更2で「どこで切って渡しても同じ」が成り立たなくなった。点検役へ渡す契約は、変更ごとに直す。
- **固定した試験器も、変更で力を失う。** `four.c` は、変更前のヘッダを読む、100 KBの線に届かない、LFだけの改行が多く早く断られる、の3つ。変更ごとに、境目の誤りを入れて見つかるかを見る。

[結果](https://github.com/wakairo/NewLang_Compiler/issues/2559#issuecomment-8097254663) · [差分と道具](https://github.com/wakairo/NewLang_Evidence/tree/68f94c41ba5f760b064a7fb563004bf0139b91e9/b2559_c1_changes)

## 第16回 #2558 持ち主を運ぶ直和の検査の時間、#2559 整理したC（2026-12-26）

- **「3倍遅い」の原因は持ち主ではなく、`main` の呼出しの数。** 呼出しごとに中身を検査し直し、そのたびに世界の全部を写して封印する。時間は「検査した中身1つあたり」（約0.6ミリ秒）で追う。効くのは、封印で関数の中身を1度だけ写すこと（最大44%減、急がない）。
- C1（整理した picohttpparser）は、`NULL` と `*ret` を1つの返す値に、改行を読む5か所を1か所に、chunked の `goto` をなくした形。C0 との差は0件。
- **上流の試験は、見出しの数の上限の確認を消しても通る。** 合格の印には差の試験（`differ.c`）を使う。
- 比べる相手のCを遅く書くと、Pankが得に見える。初稿は長い要求で2.3倍遅く、文字の判定を1回の比較にして1.2倍まで戻した。残りは8回の展開の分。
- 小さい塊の復号は、コードの配置だけで1.4倍動く。1つの組み立ての差で結論を出さない。

[#2558 の結果](https://github.com/wakairo/NewLang_Compiler/issues/2558#issuecomment-8096066694) · [C1](https://github.com/wakairo/NewLang_Compiler/issues/2559#issuecomment-8096273064) · [道具](https://github.com/wakairo/NewLang_Evidence/tree/9a098e81247822ec9447d09f2491daf1b7db1285/b2559_c1)

## 引き継ぎ（2026-12-26、#2545 証明の答えを覚える直しへの助言、第15回）

- 結果は [#2545 のコメント](https://github.com/wakairo/NewLang_Compiler/issues/2545#issuecomment-8092974185) 、道具は `claude/project-thread-5wjbzu` の `b2545/`（ `0dfd02dd` ）。実装はTrack P（PR 2552）。
- `linear_facts.c` の3つの入口で覚えれば、答えは渡された物（入口、問い、事実の並び、型の最大値）だけで決まる。上の段で覚えるのは勧めない。
- 1つの問いの中だけだと合計は約2%減、検査の全体なら約2割減（記憶は2 MBの上限で足りる）。関数の中までは効かない。
- **教訓：** 公開の集合15,535本でも、鍵から型の最大値、入口の種類、順番を抜いた誤りは見つからない。乱数の並びで、入口を直接比べる試験が要る。
- **教訓：** 上限に当たった `agreed` は「はい」に倒れる。小さい上限で先に試す時は、当たったら未決とする。mainの20,000にも同じ形がある（Cが #2538 に置いた）。

## 引き継ぎ（2026-12-26、#2534 検査が遅くなる原因）

- 結果は [#2534 のコメント](https://github.com/wakairo/NewLang_Compiler/issues/2534#issuecomment-8087922442) 、道具は `claude/project-thread-5wjbzu` の `b2534/`（ `0883c71d` ）。基点は main `926f45df`。
- 重いのは `linear_facts.c` の探索。最長の例の入口は、くり返しの関係ではなく腕の合流で、約11秒の例は受理。拒否の最長は封印の写しが原因。
- 状態の72%は同じ問いのやり直し、99.86%は失敗する探索。証明が見つかった探索は935状態以内（上限20,000）。
- 勧めは「同じ問いの答えを覚える」だけ。上限を下げる案は勧めない。CIの長さは `rollback` の試験が主で、検査の速さではない。
- 持ち主を運ぶ直和（PR 2541 の `50f36df8` ）も測った。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2534#issuecomment-8088139633) 。16個までほぼ2乗、32個で2乗を少し超える。前からある `Option` と同じ伸びで、原因は探索ではなく写し（封印と世界）。止める理由は無い。
- 1つの関数の分かれ道は32個まで（ `save_arm` の64腕）。前からある上限で、速さより先に利用者に当たる。
- **教訓：** 「どの集合の、受理か拒否か」を先に確かめる。約11秒の例は、拒否と伝わっていたが受理だった。CIの前後比較は、作業ごとの実行機の差（0.67〜1.45倍）をならしてから見る。

## 引き継ぎ（2026-12-26、#2531 structの欄を補助関数で読み書きする費用）

- 結果は [#2531 のコメント](https://github.com/wakairo/NewLang_Compiler/issues/2531#issuecomment-8082972585) 、道具は `claude/project-thread-5wjbzu` の `b2531_fields/`。試作は `a3e7f9f0`。
- 今の2ファイルの形は、くり返しの中で欄を触るとCの約2.5〜3倍（GCC）。Cも補助関数を別ファイルに置けば同じ。くり返しの外なら0。生成した2つのCをつなげば、中でも0。
- **教訓：** 本体に書いた `assert` は、既定の `check` だと、まとめて計算する命令を妨げて約2倍になる。補助関数の費用と混ぜず、`assume` の版でも測る。

## 引き継ぎ（2026-12-26、#2529 1文字ずつCから呼ぶ形の費用）

- 結果は [#2529 のコメント](https://github.com/wakairo/NewLang_Compiler/issues/2529#issuecomment-8082491656) 、道具は `claude/project-thread-5wjbzu` の `b2529/`。基点は main `fb4fdf46`。
- `wc -Lmw` の余分は、3分の2がくり返される境目の検査（重なりがいちばん高い）、3分の1が別ファイルに分かれたこと。生成Cの出し方は0。`fold` は、別ファイルに分かれたことがいちばん大きい。
- 同じ翻訳単位に入れても検査は消えない。範囲で渡せば、今の仕様のままで `wc` 1.04倍、`fold` は同じ形のCと同じ。
- 仕様は変えないことを勧めた。採否はCが決める。範囲の形の `fold` では、不具合のあった処理がCに残る。
- **教訓：** 時間は1割ほど揺れる。原因を1つずつ外した版を作り、命令数で分けると、足し算が合う。

## 引き継ぎ（2026-12-25、#2520 の3：C相当まで削れるか）

- **添字と計算は `assert` と `--contracts=assume` で、確認の無いCと同じ速さになる。** 足りないのは、約束を場所ごとに選ぶ書き方と、埋めない確保。 [報告](https://github.com/wakairo/NewLang_Compiler/issues/2520#issuecomment-8067275075) · [例と道具](https://github.com/wakairo/NewLang_Evidence/tree/2469e8a4875c972f442d984c1a602cdd537ed6f0/b2520)
- 確認を残した `loop` は、ベクトル化が止まって9〜30倍遅い例がある。逆に、確認を消すとClangで遅くなる例もある（Cでも同じ）。
- 生成Cは32ビットの割り算を64ビットで行う（GCCで約1.67倍）。仕様ではなく出力の問題。
- 教訓：確保の比較では、C版も `malloc` を `volatile` の関数ポインタで呼ぶ。直接呼ぶとコンパイラが確保ごと消し、差が数百倍に見えた。小さな個数の1〜3割の差は、同じ組み方のCを足して切り分ける。

## 引き継ぎ（2026-12-24、#2480 動的に伸び縮みするリスト）

- **`loop` の検査は「この値は、この集合の生きたノードを指す」だけで済んだ。** 小さな検査器でVのS1〜S4と変更3種が全件一致。 [報告](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023258944) · [試作](https://github.com/wakairo/NewLang_Evidence/tree/c89eee13100adf50b5b29fcec7a6948d4524358a/b2480)
- **静的に止まる誤りは基本17件中8件（線は10）。** 切離しの誤り4件は解放を断る形、漏れ4件は終わりの残り数に回る。`loop` の規則の改良では動かない。
- 費用は、数えると追加・削除が約4割増、100万個の走査が約45%増。数えなければC版との差は1割前後。
- **解放したら全部の事実を消し、残すものを並べる書き方にする。** Fの反例1、6、7は、特別な文なしで拒否された。
- **本物のコンパイラの写し（+1,194行、mainには入れない）でも、S1〜S3と変更3種が全件一致した。** 既存の2,401件は無変化。 [報告](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8031173850) · [差分と道具](https://github.com/wakairo/NewLang_Evidence/tree/9883d2e117e6cdaf4f090548b4e0ee9ed0db1a0c/b2480/compiler)
- **速さを決めるのは規則ではなく `Option<ptr<T>>` の大きさ。** 今の2語だと「外して解放＋足す」がC版の約2.5倍。1語に書き直したCなら1.09 [0.99-1.17] で線の中。1語にする作業は、独立の課題 #2486（第9回の前半）になった。#2480 のBの担当はここで一区切り。
- **規則の表に足りない行が1つ：** 誰も来ない腕の値は、合流で数えない。無いと、`None` で始めて `loop` で運ぶ `best` が使えない。MとFの確認待ち。
- 教訓：速さの表が不自然なら、先に測る道具を疑う。全解放の「約3.5倍」は、別の関数を測っていただけだった。名前の並び順で関数を対応させず、中身で確かめる。
- 教訓：受理させたい検査器自身で例を直しながら作ると、受理される乱数の例が数件から数千件に増えた。それでも、壊した検査器10種のうち2種は乱数で見つからない。**壊した検査器ごとに、手書きの例を1つ持つ。**

## 引き継ぎ（2026-12-24、第8回 #2474）

- **担当分は終わり、Cが採用した（#2474 は完了）。** 残る原因の1と2は #2475 に入り、次の測定用の集合はTの担当になった。 早報はCが採用し、本線 #2475 の順序になった（先に候補の集合で合流、次に世界を分ける）。 [早報](https://github.com/wakairo/NewLang_Compiler/issues/2474#issuecomment-8021420271) · [分類表と上位3つ](https://github.com/wakairo/NewLang_Compiler/issues/2474#issuecomment-8021775164) · [試作と道具](https://github.com/wakairo/NewLang_Evidence/tree/acdd4ad20b5bed92e585cdf34cfff5690e45e55a/b2474)
- 固定4,000行の正例2,638件は、無変更805、24行の試作2,399、さらに「異なるDomainの候補を持つ」と「選んだ `ptr` からリンクを読む」を足すと2,638。危険な1,199件の受理はどれも0。全CTestとASanは流していない。
- **固定4,000行は、次の順序を決める物差しとしては使い切った。** 関数、`loop`、選んだ `ptr` を通す書込み、条件の相関を1件も含まない。次は、これらを含む集合が要る。
- `loop` で残る形は2つ。リストの走査（`P3-UNKNOWN-PROVENANCE`）と、`ptr` の持ち回り（`P14-LOOP-CARRY`）。
- 終わったノードが合流で「不明」になる件（危険645件）は、診断だけの問題。3つに分ける案（下の #2456）の2番目が答えになるが、試作していない。

### 第8回の教訓

- **無変更のコンパイラだけで、合流の損失を切り分けられる。** IFを片方の腕に固定した版を全部作って検査する。全部の経路で通るのに元の形で止まるなら、失われたのは合流の事実。
- **原因は、前にある1か所だけを変えて、同じ停止が消えるかで確かめる。** 最初の停止を直すと、次の停止が見える。無変更で「同じDomainの選択」に見えた1,642件のうち81件は、後ろに別の原因があった。
- **残りが数件になったら縮小する。** 最後の6件は言語や設計の問題ではなく、試作の誤りだった。
- **「候補の集合」と「世界を分ける」は代わりにならない。** 条件付き挿入は後者が要る。「同じブロックの残りだけ」を分けると、貸出や関数の中に置いただけで止まる。

## 第7回の引き継ぎ（2026-12-24 UTC）

- **#2465 の基線と段階B照合は報告済み。** 再構築4,000行のうち、ソースあり3,837行には正例2,638と拒否期待1,199があり、上限超過163行はソースなし。基線 `103c058d` と段階Bの固定版は全20列・4,000行が一致した。旧集計の拒否期待1,159と目的診断134に対し、再構築基線は1,199と137。差の照合には旧台帳・集計条件が必要。 [B の基線](https://github.com/wakairo/NewLang_Evidence/tree/82866f5257be505ab76801de422431f0ab9525e6/archive/cycle7/b-join-baseline) · [段階Bの再測定](https://github.com/wakairo/NewLang_Evidence/tree/199333f667439bc52f6c4f46d79d174b97971c24/archive/cycle7/b-stage-b-replay)
- **提案した段階Cの最初の単位は #2471 で採用済み。** 同じ Domain 内の有限な read-only IF／値 MATCH の合流が対象。C・P が同じ再構築4,000行を照合し、native は670→805、目的診断は137→187、誤受理は0/1,199。統合候補 `9a483d43` の結果は先行段階Cと全列一致。入力と期待値を再利用するときはこの固定版を使う。 [固定入力・台帳](https://github.com/wakairo/NewLang_Evidence/tree/664c808a9d84656e5e6293020bce83608b7eb42a/archive/cycle7/b-frozen-inputs) · [採用と観測](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8015160670)
- **旧 C17 経路の撤去は保留。** 抑止比較で全1,710登録のうち30件に差があり、19件は C17 生成、11件は生成形式・observer で停止した。追跡35件で生成が止まり、生成が変わって成功した12件の実行216対は一致。35件の一般経路への移行と実値・解放・observer の照合が C の撤去条件。 [C の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2469#issuecomment-8014912737) · [P の比較資料](https://github.com/wakairo/NewLang_Evidence/tree/19a3ee6b483dc8a8eab214eb1181a1d433ed9f9d/cycle7/track-p/fallback-comparison)
- この測定の採用先は `8b52bf68`。現行 main `3205cd0e` には #2472 の E1b／E4b 追補も入った。書込み、loop・関数をまたぐリンク、候補上限の費用に関する欄は今後の調査候補。新しい調査範囲は C の依頼で固定する。 [追補の採用](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8019063600)

## 段階Cの提案時点（2026-12-23）

- 担当分は全部終わり、Cが受理した：#2424、#2431、#2432、#2441、#2456。
- 段階Cの最初の単位は決まっている：**IFとMATCHの合流で、腕の中のリンクの行き先を3つに分け、全候補を調べてから読む。** 読取りだけ。試験を除いて400〜600行と見るが、推定。 [提案](https://github.com/wakairo/NewLang_Compiler/issues/2456#issuecomment-7987662700) · [patchと入力](https://github.com/wakairo/NewLang_Evidence/tree/a928db39fdfbd81a696ef63e5a6fb6175ccdae4b/b2456)
- 「`None` と分かっているリンクの `Some` の腕」は、Mが「可」と答え、段階B（#2458）で入った。
- まだ示していないこと：候補が複数の `ptr` を通す書込み、loopでの持ち回り、関数を経るリンクの更新、責務をsumに入れて片腕だけで解放する形、候補の上限（16個）が検査時間に与える影響。

## #2465 固定 main の実装経路（第7回）

基点 `103c058dc362e74732f79d1f86017387973bcdb5`。公開縮小の正例とコンパイラのソースを照合した。 [B の報告](https://github.com/wakairo/NewLang_Compiler/issues/2465#issuecomment-8009211117) · [M の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8008901267)

- **R1。** 式の CHECK は確保結果を直接 consuming MATCH に限定する。発行器は実 success 世界だけで対応する Allocation と全範囲の Storage を束ねる。通常の affine 値使用は元の束縛を消費して同じ package を移せる。再利用には、確保時の実結果・元の発行 site と、後続の consuming MATCH を、束縛・全体 move を越えて対応させる必要がある。現在の所有検証と C17 の確保は直接 MATCH に結び付いている。 [CHECK の入口](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L6121-L6125) · [値使用](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L814-L890) · [確保結果の発行](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/allocated_node.c#L240-L303) · [所有検証](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/h_origin_internal.c#L1283-L1335) · [C17](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/c17_copy_call_internal.h#L3781-L3827)
- **R4。** source 宣言は Domain 型を解決した後、sum の Copy 専用 payload layout 判定で止まる。完結処理は Copy／Discardable を現在は固定している。C17 の Domain 値には既存の `uint8_t` 表現がある。構築側は実 payload の value ID を所有し、consuming arm は実 payload を束縛に受ける。直接 call については exact formal と戻り値の照合を再利用する候補があり、現行の引数・signature・C17 admission は個別に照合が要る。 [layout と型の完結](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic.c#L1484-L1578) · [構築](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L8393-L8442) · [consuming arm](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L13305-L13362) · [C17 の Domain carrier](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/c17_copy_call_internal.h#L2944-L2970)
- **段階C単位1。** 通常の Copy 合流は、現在は全辺で一致する共通 world の link target だけを保持する。IF と MATCH はこの合流を共有する。現在の CHECK と C17 admission は checked 再貸出を単一の実 target に結び付ける。拡張する場合は、正規の parent／arm／world が発行した候補と、使用時点の各 Some 候補の元・read access・Domain stability を対応させる。C17 側の実値は実行した辺の carrier を引き継ぐ。 [Copy 合流](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L8933-L9026) · [IF](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L10475-L10499) · [MATCH](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L14368-L14436) · [CHECK の再貸出](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L17555-L17659) · [C17 admission](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/c17_copy_call_internal.h#L2631-L2655)

## #2456／#2441 合流したリンク（2026-12-22〜23）

### リンクを持つ条件と、たどる条件は別

コピーは参照先の生死に関係なく可。たどるのは、`Some` になり得る**全部の候補**が、使う時点で生きていて、Domainが同じで、権限もあるときだけ。`None` の候補は影響せず、「不明」が1つでもあれば拒否する。番地の一致は生存の根拠にならない。 [条件の表](https://github.com/wakairo/NewLang_Compiler/issues/2441#issuecomment-7970801603)

合流では、腕の中のリンクの行き先を次の3つに分けた。

1. 分岐の前からあるノード：確保元、世代、権限を候補に残す。生死は写さず、たどる時に調べる。
2. 腕の中で生まれて終わったノード：番号を捨て、「終了済み」とだけ残す。
3. それ以外：「不明」。

### 最も危険なのは、別のノードに同じ番号が付くこと

別々の腕で作ったノードに、検査器が同じ番号を付ける。番号をそのまま合流の外へ持ち出すと、解放済みのノードをたどるコードを受理する。

**負例がそろって通っても、この誤りは見つからないことがある。** わざと間違えた版を作って比べると、名前付きの負例19件のうち、見つけたのは3件（2種）だけだった。乱数5,000件では、正しい試作の誤受理は0、間違えた版は22。段階Cの合格条件には、番号が一致する2種の入力と、この変異を検出することを入れる。

危険な1,626件のうち646件は手前の診断で止まった。これは証拠に数えない。

### 試作の出力器も疑う

試作のC17で、腕の中の一時変数が外の結果の変数を隠し、間違った値を出した。乱数の比較で見つけた。#2432 のpatchにも同じ書き方が残っているので、そのまま使わない。

## #2432／#2424 自己参照型の監査と試作（2026-12-22）

- **障害は名前ではなく、個数だった。** フィールド名への依存は2か所だけで、確保の個数、Domainの数、操作の回数への依存が大きかった。普通のCopy積も3個目の確保で止まっていたので、自己参照型だけの問題ではなかった。
- **専用経路を広げず、通常のCopy積の経路へ移す。** 段階AとBはこの助言に沿って進み、形ごとの実装なしで通った。
- **既存の専用経路は、当面残す。** 新しい経路へ強制すると、nativeだった211件のうちnativeになったのは2件だった。消せるかは、段階Cの後に、無効にした版と全件で比べて決める。
- リンクのC17の表現は、実アドレスを整数（`uintptr_t`）で持つ形を勧めた。
- 難所は出力ではなく、分岐の後の合流の検査だった。**一番不確かな段を先に試作すると、投資の順序が変わる。**

[監査](https://github.com/wakairo/NewLang_Compiler/issues/2424#issuecomment-7936750876) · [試作](https://github.com/wakairo/NewLang_Compiler/issues/2432#issuecomment-7945337587)

## #2431 停止原因と、証明済みの事実（2026-12-22）

- **件数の多い診断名は、原因ではない。** IF→MATCHの351件のうち233件は、値の範囲ではなく「条件が成り立った」という事実が、IFの合流、関数の戻り、MATCHの腕で消えていた。3か所は直列なので、1か所だけ直しても件数は動かない。
- **`{ let c = 条件; c }` で包むだけの変更は、事実を何も失わない。** それでも止まれば、原因は書き方の形にある。107件がこれで分かれた。
- **既存の試験が緑でも、普通の書き方が通るとは限らない。** loopの75件は、特別な形だから通っていた。
- **優先順位は件数だけで決めない。** 回避策があるかと、書く頻度で並べた。件数は条件の事実のほうが多かったが、普通のloopを先に勧め、4回目の本線になった。
- 停止の原因は、写しで関門を1つだけ外して比べると切り分けられる。健全性は確かめていないので、修正案ではない。
- 解放まで済んだかの判定が、5か所で別々に作られている。資源を次に扱うときは、証明を足す前にまとめられるかを見る。行番号は当時の main `e39871c6` のもの。

[前半の台帳](https://github.com/wakairo/NewLang_Compiler/issues/2431#issuecomment-7945114132) · [分類と助言](https://github.com/wakairo/NewLang_Compiler/issues/2431#issuecomment-7945430674) · [入力と生成器](https://github.com/wakairo/NewLang_Evidence/tree/555e4b68736e835e5af45f1b8ec312662f2f36e2/b2431)

## #2465 再構築集合の固定 main 基線（第7回）

公開生成器の blob と seed 70000〜73999 の順序、原本のある3,837行のサイズと SHA-256 を照合した。固定 main `103c058d` の通常 CLI では、正例2,638件中670が C17・GCC 14.2 O0・native に到達し、1,968が CHECK の精度診断で停止。拒否期待1,199件は CHECK で137が目的診断、1,062が手前の診断。oracle 上限163行は原本なし。元の B 記録と段階別に差分0。 [台帳・行別結果](https://github.com/wakairo/NewLang_Evidence/tree/82866f5257be505ab76801de422431f0ab9525e6/archive/cycle7/b-join-baseline)

以前の C 記録と拒否期待の分母に40件の差があり、旧 C の行別分類は未照合。段階C #2469 の測定は、固定した行順・原本・期待診断で現 main と候補を比較する。 [C が受理した範囲](https://github.com/wakairo/NewLang_Compiler/issues/2465#issuecomment-8009759199)

固定の段階B `f96893d29f792e4d2ddd8089e0e8b0a0f0b9ca0a` でも、現存集合で再実行した4,000行全20列は現 main と一致した。旧報告の拒否期待40件差、目的診断3件差は、同じ現存入力を使ったコンパイラ頭の差では説明できない。旧行別台帳か集計条件の確認が残る。 [段階Bの再測定](https://github.com/wakairo/NewLang_Evidence/tree/199333f667439bc52f6c4f46d79d174b97971c24/archive/cycle7/b-stage-b-replay)

## 仕事の進め方

- 試作は NewLang_Evidence にpatchと入力だけを置き、Compilerにはpushしない。途中で止まった場所も結果になる。
- 正例は1操作だけ違う負例と対にし、負例は目的の診断まで届いたかを分けて書く。
- 全CTestを流していない、推定である、手前で止まっている、を結果の中で分けて書く。
- 乱数の判定器を並列で動かすときは、変数を共有しない。偽の「誤受理」が一度出た。

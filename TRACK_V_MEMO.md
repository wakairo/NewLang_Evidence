# Track V メモ

実在するOSSのCとPankを比べ、製品の価値がどこにあるかを確かめた記録。**独立Rは、このメモを読まない。**

## 引き継ぎ（2026-12-28 UTC、第21回）

- **7（保証を利用した再監査の4条件）は済み：** [結果](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8162411833) 、証拠は branch `claude/project-thread-k5upkk` の `v2568/audit21/`。固定した線では「読む量を小さくしたとは言えない」（Pank 87%、C 99%、線は50%）。見逃しは全条件0で、天井に着いている。
  - 確かめる事の数は半分ほどに減った。差が大きいのは、保証を保つ費用。
  - 3の正常なPankの版は、測る側の正解が誤り（時間の要求）。同じ題材を使い回さない。題材はまだ伏せる。
  - 形式検証の判定は、1本ずつ単独で流す。並べると、同じコードでも時間切れで残る。
  - 次は、1枚を絞ってから、2,000行以上と難しい欠陥で。Terra／Solの手順と見積もりは同じ場所の `API-PLAN.md`。流すのはオーナー。
- **弱いモデルのCの対照：** [7本中6本が動いた](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8157052665) 。Pankの側に差がある、という線に届いた。

## 引き継ぎ（2026-12-28 UTC、第20回）

- **第20回は済み：** 欠陥を仕込んだ変更8組の再監査を、水準1（安全だけ）をそろえて比べた。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8138379844) 、[Cの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8138396894) 、証拠は branch `claude/project-thread-k5upkk` の `v2568/audit20/`。
  - 6人とも全部見つけたので、検出の力の差は測れなかった。差が出たのは、保証を保つ費用と根拠。**読んで判断した事の数は減っていない。** ここが一番の宿題。
  - 答えは公開した。同じ32本を、正解を知らない監査役に使い回さない。
  - 「4/4を断った」は率として書かない。Pankの保証は `contracts=check` での話と必ず書く。
  - Cの証明が「全部 ok」でも、道具の分担の間に穴がありうる。約束の強さは、何もしない実装に替えても通るかで確かめる。
- **第21回の候補（案、未着手）：** [安全の判断のために読む量を、機械で数える](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8138415633) 。始めるのは、採用が決まってから。Cの出発点の証明が一番重いので、先に始める。
- **第19回：** [同じ保証水準の比較](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8128275469) 、証拠は同じ branch の `v2568/same/`。Cの証明は、答え3（メモリ不足）の条件を含まない（注記済み）。
- **第18回：** [残る壁の表](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8120969651) 、道具は同じ branch の `v2585/`。
- 第12回から第17回の分は、このメモに書いていない。各回の issue と報告を見る。

## 引き継ぎ（2026-12-25 UTC、第11回）

- **第11回：候補待ち。** z32（`inflateGetDictionary`）と z39（`bi_flush`）の[契約、数える条件、誤り17個](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8057899605) は、候補の前に固定した（Evidence `fc7dfcd1`、`v2496/cycle11/CONTRACT.md`）。
  - 候補が出たら：`target/ok.nl` を変えずに native まで通す。`compare.py NEWLANGC C_DIR target` で答えと速さ。`target/` の誤りを流す。40関数と核18件を流し直す。行数は写しを含めた数も並べる。
  - [先回りの測定と40関数の件数](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8058020663) ：1つずつ写す `loop` は `gcc-14 -O2` で `memcpy` の14〜74倍。**z32 は書けても「得失あり」の見込み。** `restrict` は、重なる範囲が許されるので採れない。範囲から範囲へ写す操作を第12回の候補として提案中。
  - 数え下げ0、位置を覚えて読む形1（z42）、`return` と `break` の混在0。40関数の壁ではない。
- **第10回（[#2496](https://github.com/wakairo/NewLang_Compiler/issues/2496) ）は締めた：** main `077e340f` に入った PR #2505（最後に測ったのは `646175cd`、[記録](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8055717430) ）で、原形8/40、15/18、2/18、`adler32` は得失あり、「改善」0。残るのは、オーナーが始める読解の予備だけ。
  - **第11回の見積もり（[投稿](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8056378049) 、未測定）：** バッファの最小形で8→10（z32、z39）。「改善」に一番近いのは z32。**候補が出る前に、写す関数を行数に含めるかと、入れる誤りの一覧を固定する。**
  - 教訓：「この書き方はできない」と書く前に、確認を足した形も試す。`adler32` で、できないと書いて訂正した。
  - 統合版 `cd2a31ab` でも[変わった行は0](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8055502361) 。「繰り返す1行を関数に出せない」は誤りと訂正した。関数の中で確かめ直せば通る（`step.nl`、84行、多くは1.05〜1.25倍）。
  - [`adler32` の契約](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8053113996) と[数え方](https://github.com/wakairo/NewLang_Evidence/blob/2676cbece3bc4b67777c4761e711704a6933425d/v2496/cycle10/adler32/CONTRACT.md) は固定済み。`adler32.nl` を変えずに全部の長さで通れば8/40、一部だけなら7のまま。`compare.sh` でzlibと比べ、`neg/` の8つが断られることも見る。
  - [40関数の表](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8053161704) ：提言の12と15は、照合すると10と11。バッファの次は `struct` の中の配列が一番増える（12）。候補が出たら `cycle10/table/` の `caps.txt` と `fns.txt` を作り直す。
  - [読解の予備](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8055258744) ：準備済み、**未実行。オーナーが自分のPC（WSL）で始める。** Maxに付くAPIクレジットを使い、Batches APIへ直接出す（[計画の変更](https://github.com/wakairo/NewLang_Evidence/blob/46af7f42f5672dbbedb16dd8c9e757fcd05f09f6/v2496/reading/PLAN3.md) 、[手順](https://github.com/wakairo/NewLang_Evidence/blob/46af7f42f5672dbbedb16dd8c9e757fcd05f09f6/v2496/reading/pilot/README.md) ）。予備の6題材は調整だけに使い、本番は `items_main.py`。結果のファイルが来たら `runs/` をEvidenceに置き、20%の線で判定し、`cost3.py` を実際のトークン数で計算し直す。
  - `claude -p` 版は消した（commit `2676cbec` にある）。結果を混ぜない。
  - 2つ目のモデル（OpenAI `gpt-6.2-sol`）の[予備の計画](https://github.com/wakairo/NewLang_Evidence/blob/0c4c82d6ad4e251a9ccccf44a730585d30320c90/v2496/reading/PLAN_OPENAI.md) と `run_openai.py`：準備だけ。オーナーは未決定。結果を見てもClaude側は変えない。
- **第9回（[#2496](https://github.com/wakairo/NewLang_Compiler/issues/2496) ）：** 仕事1〜3は投稿済み。AIの読解は、オーナーの了承待ち。
  - [候補 PR #2500（`bffee6af`）の測り直し](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8048287954) 、[証拠](https://github.com/wakairo/NewLang_Evidence/blob/7a90dfe131cbb2c7ece5c62da4d6d07055f1a2be/v2496/candidate/RESULTS.md) ：**原形は7/40のまま（目標14に未達）、正しい別の書き方の拒否は6→2/18、「改善」の行は0、経済価値は未測定。**
  - 数nsの核の速さの判定はCPUで入れ替わる。次は、生成Cが前と同じかを先に比べ、256要素以上でも測る。2017-9502 の核は、余分な確認があると `-O3` でCの16.4倍、無いと1.11倍だった。
  - 残る拒否：loop が終わる枝の中の loop で範囲の関係が消える、loop で数える `found + 1`、要素数339〜4,084の上限（`P3-RESOURCE-LIMIT`）。
  - [7関数の見積もり](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8038983340) ：第1段だけで7、拡張2つで7〜9、持ち主を `struct` に入れて8〜11。実行時長の確保は7関数に直接は要らない。
  - [AIの読解の比較の計画](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8039078737) は固定済み、未実行。走らせるにはオーナーの了承とAPIの鍵が要る。先にCだけの予備で難しさを確かめる。[一式](https://github.com/wakairo/NewLang_Evidence/blob/1666d67594a1ac336e4ea6a627ff5736154a2cac/v2496/README.md)
- **統合版（main `35c23a28`）で測り直した（いちばん新しい結果）：** [投稿](https://github.com/wakairo/NewLang_Compiler/issues/2478#issuecomment-8034125594) 、[結果](https://github.com/wakairo/NewLang_Evidence/blob/a0f2da0ecc691a81af757678246573b3c2e858e9/v2478/recheck/RESULTS.md) 。下の「#2478 の要点」のうち「関数版だけ書けない」はもう古い。
  - 変更2の関数版は書ける。安全性の誤り9/9を拒否、正しい別の書き方2/2を受理。
  - **原形で書ける関数は40のうち7。「改善」と言える行は0。** 書けない33のうち17がバッファ。
  - 不具合の核18件：Pankは15件を止める。範囲と計算では8/10で、Cは解析を足しても3/10。寿命は、1ファイルのCなら解析が全部見つけるので差が無い。
  - 核の悪い点の多くは、確認済みの和や差（`off + i`）を断ることから来る。CVE-2017-9502 の核の遅さは、第9回の測定では余分な確認が主な原因と見られる（機械語は未確認）。
  - 次のmainでは `caps/`、`fns/`、`cores/` を流し直し、増えた分を数える。予測を先にcommitする。
- **人の作業時間の実験：準備だけ済み、実施はしない（オーナー、2026-12-24）。** [報告](https://github.com/wakairo/NewLang_Compiler/issues/2478#issuecomment-8035043350) 、[一式](https://github.com/wakairo/NewLang_Evidence/blob/840e5ad1bbe105ecbbf05683c1bfec9e663ae4c9/v2478/experiment/README.md) 。今の題材（リスト）では、誤り9件がCの道具でも全部見えるので、残った誤りは同点になりやすい。範囲が書けたら題材を替えることを提案中。
- **比較は2回になった：** #2417（初回）と [#2478](https://github.com/wakairo/NewLang_Compiler/issues/2478) （同じ仕様変更を加えた比較、main `3205cd0e`）。[結果](https://github.com/wakairo/NewLang_Evidence/blob/0257f61dd233e0ba88b42f1ae8ff14741d6c0dae/v2478/RESULTS.md) · [契約と予測](https://github.com/wakairo/NewLang_Evidence/blob/0257f61dd233e0ba88b42f1ae8ff14741d6c0dae/v2478/CONTRACT.md)
- **#2478 の要点**
  - 「登録し直す」変更は、C・Pankとも直接版・関数版でnativeまで通った。
  - **「切離しが解放まで行う」変更は、Pankの関数版だけ書けない。** 共有したDomainを受け取って返す関数が `P8-SIGNATURE-PRECISION`、`struct` に `LifetimeDomain` を置くと `PRODUCT-MEMBER-TYPE`。独立した2つの停止。
  - 安全性の誤り16件は、GCC `-fanalyzer` が本文を全部見れば16/16。Pankは測れた範囲で全件（関数版7/7、直接版16/16）。**検出数では今回も差が付かない。**
  - 別翻訳単位のCは4/16。ただしLTOと組み合わせると16/16に戻る。
- **実行時に伸び縮みするリスト（[#2480](https://github.com/wakairo/NewLang_Compiler/issues/2480) ）の物差しを固定した：** [CONTRACT.md](https://github.com/wakairo/NewLang_Evidence/blob/37b97c8dfb9b8ddb7f163184c2f7c8bbf71853bb/v2480/CONTRACT.md) 。C版の線は、利用者の条件11、作者の条件17、読み直す関数は変更1〜3で2・1・4、静的に止まる誤り10/17。Pank版ができたら、**誤りの入れ方と条件の数はVが決めて測る。** 参考の列として、[中身を隠したC版](https://github.com/wakairo/NewLang_Evidence/blob/038c9e8a16450507ddcff69784adc6a0f6ba2cd3/v2480/HIDDEN.md) は利用者9、作者20、静的13/17。**Cの静的な検出は書き方で変わるので、「Cより多く見つける」と言えるのは14件から。**
- **#2480 の試作（小さな検査器。Pankのコンパイラではない）を測った：** [PROTOTYPE.md](https://github.com/wakairo/NewLang_Evidence/blob/e197cc9b837501013e65e6b98f4b019c2ec4ed3e/v2480/PROTOTYPE.md) 、[投稿](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023427819) 。静的は9/17で、線の10に1件届かない。解放後の使用と二重解放は全部止まる。つなぎ忘れと解放忘れは実行時に数で気付く。費用は1ノード32→48バイト、リンク操作の時間は約1.2〜2.3倍。
  - **次は、実物のコンパイラの写しができたら同じ道具で測り直す。** 誤りの入れ方の規則は `pank/faults_official.py` の先頭にある。**規則は結果を見る前にcommitする**（今回はX2の例外を結果の後に決め、そう書いた）。
  - 正しい版から同じ比較だけを外しても拒否されるなら、その拒否は誤りを見つけたことにならない。精度不足として数えない。
- **#2480 の土台は「数えない版」に決まり（オーナー、2026-12-24）、2つの形を測った：** [UNCOUNTED.md](https://github.com/wakairo/NewLang_Evidence/blob/a4be63984c54faf19ef8b699572713c454656c81/v2480/UNCOUNTED.md) 、[投稿](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023966712) 。これも小さな検査器の結果。
  - 作者の条件は直接書く形3、`join` 2、利用者0、変更3は3と0、静的7/17（未達）。
  - `join` は移す操作が100万個で約2.7倍。Cの `join` も同じなので書き方の費用。直接書く形は「外して解放＋足す」の100万個だけ1.38〜1.70で、**原因不明**。写しができたら、この列を先に測る。
  - S1〜S4は、誤りが `join` の外なら断られ、中ならUB。Debugは、前提が破れた例を全部止めた。
  - 「十分の線」（C版の1.2倍以内など）は [オーナーの決定](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023782984) 。比の95%の幅が1.2をまたげば「決まらない」と書く。
- **頻度と被害を数えた（重み付けの小さな回）：** [結果](https://github.com/wakairo/NewLang_Compiler/issues/2478#issuecomment-8024243516) 、[証拠](https://github.com/wakairo/NewLang_Evidence/blob/4c1c7074001f1caa2a626a7b1396ff19eb6609ff/v2478/weights/RESULTS.md) 。
  - 範囲と長さの計算（B＋N）は関数の43%、curlの不具合の61%。借りたポインタの寿命（L）は関数の8%だが不具合15件、うち11件が2026年。確保と後始末（A）は21%と10件。つなぐ構造（K）は4%と1件。
  - 事前の見立て（上位はBとA）は、Aが外れた。**「不明」6件のうち5件は量の上限が無い不具合で、今の行に置き場所が無い。**
  - 頻度と被害は掛けない。両方の重みで同じ向きのときだけ「前進」と言う。
  - 直すなら：Tは「ロック無しで触る大域の変数」を数えるかを定義に書く（Fとのκが0.54）。curlの修正の中身は、curl.se の配布版どうしの差分で読める。
- Product GO #624 は PAUSED、H1 #268 は HOLD。基準は [Value Strategy §1.1](https://github.com/wakairo/NewLang_Compiler/blob/3205cd0e5c180273a7614c861b1bb5b40b6b82e8/docs/NewLang_Product_Value_Strategy.md#11-ub-prevention-audit-locality-value-hypothesis) 。

## 第6回時点の観測（2026-12-23）

- 測定は1回（[#2417](https://github.com/wakairo/NewLang_Compiler/issues/2417#issuecomment-7932712320)、2026-12-22）。Cが受理して閉じた。結果から「自己参照型の一般化」がPの仕事になり、5〜6回目の本線（#2429）になった。
- その後の到達（Cの測定、main `0702ea79`）：muslの `insque`／`remque` は、**直接書いた形ならnativeまで通る。関数にした原形は `P8-SIGNATURE-PRECISION` で止まる。** 原本は関数なので、原形の達成とはまだ数えない。 [6段階の表](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7993781091)
- 次に測る価値があるのは、関数の原形が通った後の「関数分割後の保証」と「保守の再監査」。どちらも未測定。
- Product GO #624 は PAUSED、H1 #268 は HOLD のまま。

## AIの読解の実験（2026-12-25）

- 小さな題材は易し過ぎた。重大度1の見逃しは `gpt-6.2-sol` で0/30、安い `gpt-6-luna` でも0/54。**安いモデルにしても、課題が易しければ情報は増えない。**
- 今は、上端（本物のcurl約1万行、考えない設定）から下へ探す。計画は [`PLAN_TOP.md`](https://github.com/wakairo/NewLang_Evidence/blob/ddd524e9f845e3b48ee1d03e7a8f4e51311214b8/v2496/reading/PLAN_TOP.md)。オーナーの実行待ち。その後、同じ難しさで節約（費用）の実験を作り直す。
- 難しい課題を作る時は、実際に動かして再現し、直した版も同じ回数読ませて、偶然の当たりを測る。

## #2417 で分かったこと

| 対象（musl） | 当時の結果 |
| --- | --- |
| `pthread_attr_setstacksize` | 式を `let` に分けるとnativeまで通った |
| `insque`／`remque` | 自己参照リンクが2本の型を宣言できず、構文で停止 |

- **検出数では差が付かなかった。** 縮小版の漏れ、二重解放、解放後参照など5件を、PankのCHECKもGCCの `-fanalyzer` も全部見つけた。「見つけた数」をPankの売りにしない。
- **差が出うるのは「何も言われなかったとき」の意味。** Pankの受理には、解放と参照の確認が含まれる。GCCの沈黙は証明ではなく、関数の本文が別の翻訳単位にあると漏れを1件見逃した。ただし当時のPankの根拠は縮小版のCHECKまで。
- **両方とも見つけない誤りがある。** 「失敗したら対象を変えない」に違反した例は、どちらも通した。
- 限界：2組の関数とGCC 1版だけ。人の作業時間、利用者の需要、他の解析ツールは測っていない。

## 比べるときの注意

- **契約、予測、ソースを、測定の前にcommitする。** 契約を削った縮小版は別の行にし、同等とは数えない。最初の停止を見てから作った縮小版は、そう書く。
- **C側を不利な条件で測らない。** `-fanalyzer` は `main` の終わりの漏れを報告しない。利用者のコードは `main` 以外の関数に置く。最初の測定はこれで間違え、測り直して両方を残した。
- **値の確認（assert）で止まるCを静的解析にかけると、Cに不利になる。** 解析器が「確認が通った経路」だけを見て、誤りを見逃す（#2478 で3件）。確認に失敗しても続ける版でも解析する。
- **同じ確認を両方の言語で同じ読み方にする。** 片方だけがリンク先を読むと、検出数が変わる。
- **C側の漏れの検出は、最適化の設定で変わる。** `-O0`〜`-O2` の和で数える。別翻訳単位はLTO付きの `-fanalyzer` も試す。
- **上流のビルド設定を先に確かめる。** `void*` を読み替えるコードを利用者と同じ翻訳単位に入れると、型の別名規則で `-O2` の動作が変わる。musl は `-fno-strict-aliasing` を指定しているので、上流の不具合ではない。
- Pankだけ引数が1つ増える（`remque(e, s)`）。「契約を保つ」と数えるかを、表に明示する。
- 当時の環境では、他のOSSのGitHubリポジトリは読めず、配布元（musl-libc.org、kernel.org、sqlite.org、curl.se、zlib.net）からは取得できた。

証拠：[RESULTS.md](https://github.com/wakairo/NewLang_Evidence/blob/288391f281fcb652e9f3cf9bbb40ad6b6624cb73/v2417/RESULTS.md)（契約と予測の固定は [`dab54bc`](https://github.com/wakairo/NewLang_Evidence/tree/dab54bc9d115d93fec0663bf4a03b83ec0af67f1/v2417)）

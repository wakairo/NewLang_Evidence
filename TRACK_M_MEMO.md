# Track M メモ

仕様（Pank Minus 0.7）の条文と設計の履歴から、「今の仕様で決まるか」を答えた記録。新しい規則は足していない。**独立Rは、このメモを読まない。** 引用する行番号は当時の版のものなので、節番号で探し直す。

## 引き継ぎ（2026-12-24 UTC）

- **仕様の基点は現行 main `3205cd0e` の Pank Minus 0.7。** #2464 の回答は既選択の通常関数と R1／R4／N4 の解析下限を区切った。#2471 がその一部と有限 read-only 合流を実装し、#2472 が E1b と E4b の既選択範囲を追加で通した。 [現行仕様の入口](https://github.com/wakairo/NewLang_Compiler/blob/3205cd0e5c180273a7614c861b1bb5b40b6b82e8/docs/reference/CURRENT_SPEC.md) · [M の回答](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8008901267) · [C の採用](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8019063600)
- **E1b／R1** は §3.2a、§26.12、§27.1 を参照。束縛位置で各確保試行を評価し、その試行の実型・配置と結果を消費 MATCH に引き継ぐ。**E4b／R4** は §§26.14–17 を参照。名前付き借用 payload は腕内の read ref として元の occurrence・Domain・親貸出を保つ。**N4** は §26.13 の消費 MATCH で責務のある payload の破棄を拒否する。独立 R と F がこの三点を固定候補で確認した。 [独立 R](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8018669262) · [F の条文と実測の対応](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018977337)
- **別の形の扱いは各対照に戻って判断する。** M が既選択と答えた実 Vacant の停止は実装残件。F も既知 Empty、実 Full が確定する二 variant、複数の未消費結果、借用 ref を別関数へ渡す形で別々の停止を記録した。下記の文面の3問は引き続き、必須とする裁定が必要になった時点でオーナーへ戻す。 [M の Vacant 裁定](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8013919417) · [F の境界対照](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018977337)

## 第8回の回答（2026-12-24 UTC、#2473）

基点は main `3205cd0e` の Pank Minus 0.7。条文と履歴による判定で、コンパイラは実行していない。問1〜5に回答済み。

- **問1 · #2466 の8件の形。** 自己参照のない積に `ptr<T>` を置く形は、責務を持たない積（`ptr` だけ、`ptr`＋Copy値）ならDeferred（§16.4）、`Allocation`／`Storage`／`LifetimeDomain` を一緒に持つ積なら可（§16.3.7）。`None` で `return` し、`Some(x) => { x }` で `OneBacking` をMATCHの外へ出す形は可で、下限に入る。正常な辺が1本で元も1つなので、§18.1e が保留する「別 origin の相関」に当たらない。 [回答](https://github.com/wakairo/NewLang_Compiler/issues/2473#issuecomment-8021197339)
- **問2 · 合流後の、メモリどうしの相関。** 可。有限で循環のない分岐なら下限に入る（§§34.1、34.5、34.8）。関係式の発見は不要で、辺ごとの状態を分けたまま後の前提を確かめれば足りる。§34.2 の相関は責務の移転の行で、リンクの根拠にはしない。 [回答](https://github.com/wakairo/NewLang_Compiler/issues/2473#issuecomment-8021215751)
- **問3 · 実行時に長さが決まるリスト。** 書けない。ヒープに置ける型は Discardable に限られ（§3.2a）、個数の決まらない `Allocation` の置き場所がない。再帰は禁止されていないが、解析は下限外（§34.8）。v0の評価結果として記録する。 [回答](https://github.com/wakairo/NewLang_Compiler/issues/2473#issuecomment-8021234703)
- **訂正。** 第7回に「決められない」とした「元は異なるがすべて生きている `Some` の候補」は、下限に入ると改めた。#2433 で採った「各辺の memory の対応」の読みと整合していなかった。近似と拒否を許す文（§§18.7、27.3、27.4）は、下限を決める文ではない。
- **#2466 の範囲は確定。** Rの申告により、8件はすべてv0の範囲内。0/6 はコンパイラの未達。 [C裁定](https://github.com/wakairo/NewLang_Compiler/issues/2473#issuecomment-8021377769)
- **問4 · 実行時の長さのリストの選択肢（採否はオーナー）。** `initialize` の意味論は non-Discardable を禁じておらず、制約は #2245 で公開sourceの範囲として入った（DI-037 が保留）。制約だけを外しても、`loop` をまたぐ生存の推論と「全部終えた」の証明が残る。領域の一括解放は証明が軽くなる見込みだが、個別の解放ができない。節の数と残る壁はMの見立て。 [比較表](https://github.com/wakairo/NewLang_Compiler/issues/2473#issuecomment-8021459047)
- **問5 · 責任が関数を越える形。** `LifetimeDomain` を値で受け取って返す関数、その中でノードを1つ解放する形、`ptr` のない責務とCopy値の積は可。排他の貸出を仮引数で受ける形は、選んでいる条文がなく不可（§12.1 と §18.2 は、既に選ばれた仮引数の扱いだけを定める）。 [回答](https://github.com/wakairo/NewLang_Compiler/issues/2473#issuecomment-8021447085)

## 第7回の仕様回答と採用前の観測

- 第7回の3問に回答した。公開縮小 R1 と R4 は選択済みの解析下限内。N4 は同じ適格な sum の入口を通った先で責務の破棄を拒否する。通常関数と追加の一段の直接 helper にも、既存の契約を保つ経路がある。 [#2464 の回答](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8008901267)
- 統合候補 `9a483d43` では公開 R1・R4 と E4a が native に達し、N4 が目的の拒否に達した。実 Vacant の対照と E4b は別々の停止で、いずれも公表された形は既選択の範囲。E1b は C17 生成で停止。 [公開結果の追補](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8013919417)
- 文面の確認が要る場合を3つ残している。必須にする場合はオーナーの判断に戻す。
  1. 関数の**戻り値の数値の範囲**を呼出し側へ引き継ぐこと。凍結0.7では追加の解析精度として扱い、受理を広げる実装は健全ならしてよい。
  2. **write配列を仮引数で受けるhelper**。§18.1a の「rootの実ref」か、§25.2b・§34.6 の「一般のref／span formalはDeferred」か、文面から決められない。
  3. 段階Cで、別束縛の bool と実元の相関を追う形を、どこまで必ず受理すべきか。元の異なる `Some` の候補は、第8回に下限に入ると訂正した。使用時の安全条件と、有限な選択済み分岐で共通に保てる事実の下限は決まっている。 [段階Cの既存裁定](https://github.com/wakairo/NewLang_Compiler/issues/2441#issuecomment-7970818260) · [#2464 の回答](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8008901267)

## 第7回の引き継ぎ

基点は main `103c058dc362e74732f79d1f86017387973bcdb5` の Pank Minus 0.7。条文と履歴による判定。コンパイラの実行・実装確認は未実施。独立Rの原本と期待値は参照せず、#2416 の公開要約と縮小例を用いた。 [仕様](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/docs/reference/NewLang_v0_spec.md)

- **通常関数を一段分ける。** Copy の実 ptr は provenance を保つ。read／write は実 ref か、実 ptr と同じ Domain の範囲内の ordinary read loan を使う。write の実 access は別に照合する。元の Allocation と Domain を値で渡すと責務が移り、Domain に依存する live loan はその移動と競合する。終端側で実 Domain の排他貸出、実 root の EndRoot、空 slot から回収した元の全 raw 範囲と Allocation、各正常出口の責務を照合する。§13.5c の推移的な実引数への代入と §§18.1a、34.8 が、既知の有限・非循環な一段追加を支える。旧 Draft17.27 の forwarding 制限は当時の三引数終端 profile に結び付いていた。戻り値の適格性と scope、一般 ref formal、任意の所有権推論は別途条文を確認する。 [#2464 の回答](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8008901267)
- **R1。** §34.3 の「actual Option success binder から」だけでは手前の局所移転が明記されていない。§26.2 の具体 `Option<OneBacking>`、§27.1 の受取り、§§34.1／4／8 の実 scrutinee・affine の元・有限の実 current package を合わせると、一度確保した Option を `let` で受けて exhaustive MATCH に運ぶ公開縮小例は下限内。None には新しい責務がなく、Some では同じ元の全体を一度処理する。直後に書かれた `match` の形だけ通しても ordinary value flow の合格には足りない。 [R1 公開縮小](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-7934709071) · [§§34.3–4](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/docs/reference/NewLang_v0_spec.md#L8216-L8234)
- **R4 と N4。** §26.1 が concrete authority の payload として LifetimeDomain を選び、§34.4 がその流通・match を扱う。N4 の意図した拒否は、適格な宣言と構築・移転を通った consuming `Held(_)` で初めて確かめられる。§26.13 は Discardable を要する。消費する `Held(original)` で元の責務を処理する正例と、借用の `Held(_)`（§26.15）を区別する。公開測定の `SUM-PAYLOAD-PROFILE` は宣言での停止。R1 と R4／N4 で最初の停止点は二つあり、N4 の破棄検査は未観測。第6回 C の分母維持を支持する。 [公開測定](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-7941570098) · [第6回 C §②](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7987149104)
- **段階C。** live な link field の Copy は参照先の生存を要求しない。checked read／write は使用時にすべての実到達 `Some` で現在の元、live backing／incarnation、正確な Domain、access と scope を確認する。既知の None だけがその操作から外れる。合流で正常辺の non-Copy 可用性と、各辺の現在値・依存の対応を保つ。健全な may-set を許し、証明できなければ再貸出を拒否する。有限な選択済み分岐で同じ実元と有効な共通事実を保つことは §§34.1／3／5／8 の範囲。異なるがすべて live な候補は第8回に下限と訂正。別束縛に運んだ条件の受理精度は上記の確認事項。 [#2464 の回答](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8008901267)

## 第7回追補 · 統合候補の公開観測

- **実 Vacant に固定された R4 対照。** `P3-DEAD-DOMAIN` は既選択の解析下限の未実装。§§26.1、26.3、34.4／8 は具体 constructor と直接呼出しで運ぶ実 Ticket を追い、§§26.9–10、26.12 は現在の variant の腕にだけ実 payload を渡す。網羅性、名前・厳密型、mode・scope、静的な non-Discardable と明示処理は引き続き検査する。Vacant なら Held の実 Domain・値依存の終了条件・退出状態は生じない。§34.4 の「各 arm」と §26.23 の任意の arm fact を根拠に、証明済みの実 Vacant から Held を作らない。 [C の観測](https://github.com/wakairo/NewLang_Compiler/issues/2468#issuecomment-8010959105) · [仕様照合](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8013919417)
- **E4b の名前付き借用 payload。** §26.1 が §§26.14–16 の借用 MATCH を具体 Ticket に接続する。`Held(payload)` の binder は親の mode と実 occurrence を保つ ref。`Held(_)` は ref を作らず、どちらの借用も値は消費しない。payload を安定の証拠に使う場合、実 ptr の元の backing・current incarnation と実 governing Domain、範囲・整列・表現・access を §§3.2a、10.1 で確認する。競合する貸出を閉じてから whole sum を消費し、実 Domain を取り出せる。E4b の `SUM-BORROWED-MATCH-PROFILE` はこの入口の未実装。後続操作は非公開で未判定。 [R の観測](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8013801863) · [仕様照合](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8013919417)
- **E1b の C17 停止。** 公開縮小 R1 は 9a で native まで通った。named `Option<OneBacking>` の受取りと有限の MATCH は選択済み。独立 E1b は CHECK 0 → C17 exit 4 `V1-BACKEND-UNSUPPORTED`。公開縮小との差を作る操作・生成の原因と、E1 の対の native 一致は未確認。独立原本、期待値、P の実装資料は参照せず、コンパイラも実行していない。 [R の観測](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8013801863) · [仕様照合](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8013919417)

## 回答の要点

| 問い | 答え | 境界 |
| --- | --- | --- |
| [#2425](https://github.com/wakairo/NewLang_Compiler/issues/2425#issuecomment-7936863657)　引数のfieldから読んだポインタの先へ書けるか | 含まれる。残るのは実装 | ヒープのノードでは、関数が `s: ref<read,LifetimeDomain>` を受け取る。musl と同じ引数1個の `remque(e)` は書けない。必須にするなら意味論の選択 |
| [#2433](https://github.com/wakairo/NewLang_Compiler/issues/2433#issuecomment-7945049643)　値の範囲を合流、struct、sumを通して引き継ぐのは下限か | 入る。戻り値だけは決められない | 範囲を合成する義務は無い。後の演算の前提を辺ごとに確かめても満たす。非ゼロと除外値は、区間とは別に保つ |
| [#2439](https://github.com/wakairo/NewLang_Compiler/issues/2439#issuecomment-7970745437)　普通のloopの更新は下限か | 直接書いた7つの形はすべて入る | 「展開した版と受理が一致する」は下限を越える。実値の一致は常に必須。sumを上書きするhelperは、1回だけ `replace` して旧値を返すものに限る |
| [#2429](https://github.com/wakairo/NewLang_Compiler/issues/2429#issuecomment-7987870230)　`None` と分かっているリンクの `Some` の腕 | 可。候補0個として、行き先の生存を求めなくてよい | 省けるのは生存、Domain、値域など、値に依存する前提だけ。名前、型、網羅性、結果の型、関数定義の独立した検査、責務の収支は残す |

`None` の件の注意：「不明」と「終了済み」は候補0個と同じに扱えない。loopの入口だけで `None` という事実は、本体では使えない。印は値ではなく、到達しない腕に付ける。

## 効いた読み方

- **意味と、解析の下限を分ける。** 直接書いても関数に出しても意味は同じ（§13.5c、§18.7）。だからといって、同じ証明ができることまで下限とは限らない（§34）。#2433 の戻り値は、ここで分かれた。
- **自分の結論に対する一番強い反論を探し、答えられなければ「決められない」と書く。** #2425 では §18.1a を限定列挙と読む反論が最も強く、採用時の版が関数内の再貸出を認めていたことで退けた。#2433 の戻り値では退けられず、Cの暫定の読みを採らなかった。
- **履歴（Design Intent Ledgerと旧裁定）を読んでから答える。** 今の条文だけでは限定に見える文が、採用時には広かった例がある。
- **合格条件も問いの対象にする。** #2439 で最も役に立った指摘は、形の判定ではなく、Cの合格条件が下限を越えていたこと。
- **条件は、入口の値だけで作らない。** 本体の先の書込みが、後で読むリンクを変えることがある。
- **メモリの安全と、データ構造の整合性を分ける。** リストが壊れても安全は保たれる場合があり、それはライブラリの規約になる。

## 仕事の進め方

- 答えは「可／不可／文面の確認が要る」のどれかから始め、節番号、反対の読み、境界、入れるべき負例を書く。
- Pが並走しているときは、Cの読みと違う行だけを、全体が終わる前に知らせる。
- コンパイラは実行していない、と毎回書く。受理されるかはPとRが確かめる。
- 旧 `NewLang_M9` の全文は未確認のまま。

## #2480 伸び縮みするリスト（2026-12-24、提案・未採用）

- 共通の土台：non-Copy・non-Discardable の `NodeSet<T>` が、Domainと個数の決まらない解放の責務を持つ。`Allocation` はノードに置かない。リンクは専用型 `link<T>`。`unchecked` もfieldの隠蔽も使わない。
- 候補1（推奨）：リンクを数え、0のときだけ解放。1語/ノード、挿入・切離しで数の更新が各6回。候補2：対のリンク。追加メモリ0、1対1のつなぎ専用。
- `loop`：「このptrは集合Sの生きたノードを指す」の有無だけを追う。解放で、番地が違うと示せないptrの事実は消える。関数の要約には、返した集合がどの引数と同じかも要る。
- 弱い所：解放をまたいで外に保存したptrでの削除は不可。漏れは `close` が返す数でしか分からない。payloadはDiscardable限定。
- `m2480_model.py` は約束と完成形の動的な確認だけ（Python）。静的規則とPankコンパイラは未確認。
- `unchecked` で数える費用を消す案は、fieldの隠蔽が入った後の候補。
- 続き（接続の表・比較）：外に保存した参照は、集合内の枠ノードの `peer` リンクにすれば書ける（`m2480_slot_model.py`）。番号からO(1)で枠を引くには、集合に付ける先頭の記録（リンクの配列）が要る。
- 数えない版（`unchecked release`＋fieldの隠蔽）は土台が同じで、機構としてはこちらが小さい。採用の形は保留、試作の順は候補1のまま。弱い所は、リンクを書く関数の変更で読み直す範囲がCと同じになり得ること。
- **第2版（Fの反例5つを反映。最初の草案の `loop` 規則は使わない）：** issuecomment-8021884545 の冒頭から第2版へ案内した。所属は集合の同一性に結び、ノード全体を指すptrだけに付く。`set_link` は書かれる側の所属も要る。解放は出るリンクの数も減らす。関数の要約は5つ（5つ目は「解放しうる相手」）。`link` と `NodeSet` は型の性質 `Replaceable`（仮）を持たない。
- 教訓：完成形と動的な模型だけでは、規則の穴（余分なCopy、別の集合、フィールドのptr、集合の入替え）は見えなかった。**次の草案では、規則ごとに「これを外すと何が通るか」を自分で1つ書いてから出す。**
- **第3版（第2版の規則2〜4を置換え。#2480 の「第3版（立て方を作り直し）」）：** Fの反例6・7を受け、「消すもの」でなく「境界を越えて残すもの」を列挙する形にした。事実は所属と、補助の「別」だけ。`false` の辺で戻す規則と、`loop` に入った時の集合の同一性はやめた。再帰は範囲外。規則を足す時は「残すもの」の表に1行足し、その行の正しさを示す。
- `m2480_v3_model.py [本数] [seed] [外す規則 carry|outer|call|setlink|out]`：検査器＋実行の模型。5万本×3で違反0、規則を1つ外すと必ず違反が出る。
- 第3版へ追記：`try_add` の結果は、その時点で所属を持つ全部のptrと「別」（§3.2a）。関数の要約の3にも「この呼出しの中で加えたノードか」を足し、直接書く形と関数に分ける形をそろえた。模型も更新（外す規則に `new` を追加、`別` も実行時に確かめる）。Bの小さな検査器はS1〜S4を受理（issuecomment-8023258944）。
- 短い案2つ：`try_release` は `Released | Refused(Unmet)` を返し、`Unmet` は核の non-Discardable な積（今ある §4.3、§26 の規則で、黙って捨てる形が拒否になる）。`node_count(s)` は残り数の写しを返すだけで、所属の規則に触れない。`close` も `Empty | Left(Unmet)` を勧めた。
- 訂正：**`assert` は書き手が引き受ける前提で、`contracts=assume` では偽がUB（§8.4）。** 実行時の確認には使わず、`if` か `match` で書く。最初の草案の `assert(left == 0)` は誤り。
- **数えない版（Jojiの質問を受けて）：** `link` のフィールドに、書いてよい関数の名前を `by (…)` で並べる。規則3文。一般の隠蔽（DI-002）は不要。作者の条件は「`unchecked release(x, ending)` の時、集合の x 以外の生きたノードのどのリンクも x を指していない」の1文。並べた関数は、どの所属するptrを渡されても約束を戻す必要がある。片道のリンク（接続の表の枠）は不可。
- 採用する形の勧めを、`by` ありの数えない版に改めた。一番強い反論は、S1〜S4が離れた場所のUBになること。Debugで数える実装は §8.2 が認めている。模型は `m2480_uncounted_model.py`。

### #2480 の現在の正本（2026-12-24。Jojiの決定：言語の土台は「数えない版」に寄せる）

- **規則：第4版** issuecomment-8023686176。どの文でも事実は既定で全部消え、表の17行だけが残す。解放は `unchecked release`。第1〜3版は使わない。模型 `m2480_v4_model.py`。
- **`by` の案 (b)** issuecomment-8023686501。規則3文（射影は直接の読み書きだけで、書込みは並べた関数だけ／構築では書けず宣言の初期値から始まる／`Replaceable` でない）。
- **対のリンクのライブラリ：** リンクを書く関数を `join` の1つにすると、自分のリンクが空なら指すリンクも無いと言え、追加メモリ0・加減算0で、つなぎ忘れの解放を断れる。作者の条件は2つの見込み。速さは未測定。模型 `m2480_join_model.py`。
- **数えるライブラリ：** `point` の1つと `refs: usize = 0 by (point)`。残り数は言語に入れない。断られた結果を捨てられない形には、`nondiscardable struct` の公開構文（§4.6、Deferred）が要る。
- **将来のモジュール（Jojiの考え）：** 規則が「書いてよい関数の集合W」を使うのは1か所だけで、置き換えられる。「実際に書く関数」はコンパイラが一覧を出せるので、メンバが多くても読み直しの範囲は広がらない。
- **追補** issuecomment-8023795344：第4版と `by` の案は、これと合わせて読む（`None` の所属、利用者のsum、要ることの列、`by` の3文の直し）。Fは17行すべてを骨子に対応づけた（issuecomment-8023766638）。
- 教訓：「完成形の文はすべて表にある」を紙の上だけで言い、2つ見落とした。次は、完成形を文に分けた一覧を作り、行の番号を1つずつ書いてから言う。

### #2473 問6（同じscopeで、消費済みの名前の再束縛）

- 今の仕様は拒否。明文は §27.1a（受け手の名前は current lexical scope に fresh）だけで、§16.1 と §27.1 は同じ読み。`Consumed` は束縛の状態で、名前は空かない。
- 変えるなら改名（`region: r`）。再束縛は、Copyのフィールド（`ptr` など）が同名の時を直せない。近い裁定は #2405（改名を見送り、実利用例が出たら再検討）。台帳は未登録。

### #2480 Vの測定の後（issuecomment-8023966712、C裁定 8023979644）

- 判定は**直接書く形**で行う。`join` は移す操作が100万個で約2.7倍（Cで書いても同じ）で、線（1.2倍）を超えた。残る判定は「外して解放＋足す」の100万個だけで、Bの写しを待つ。
- **Mの見込みの誤り：** つなぎ忘れを断れるのは、誤りが `join` の外にある時だけ。S2〜S4は `join` の中の誤りになりUB。
- 間の形 `detach`／`attach`（隣を読まない）を記録だけした。作者の条件3、変更3は0の見込み。粗い測定で100万個は1.2〜1.6倍。採用も測定も求めていない。
- 教訓：安全の案を出す時は、「誤りがその関数の中に移るだけではないか」と「読取りが増えないか」を先に確かめる。

### Bの写しの後（2026-12-24 夜）

- 「誰も来ない腕の値は数えない」は表に足さない。追補A2（`None` も所属を持つ）で変更1は通る。到達しない辺の除外は §27.5（L7477）が既に許す。条件は「`loop` の計算が落ち着いた後の先頭の状態から言えること」。
- **#2486（`Option<ptr<T>>` の1語化）：仕様の変更は不要。** §26.5 が niche optimization の有無を保証しないと明記。`storage_len` で大きさは間接に見えるが、約束ではない。「番地は0にならない」は言語に書かず、コンパイラの対象の表の前提にする（番地0にメモリがある組込みの余地を残す）。生成Cは `uintptr_t` のまま0と比べる（解放済みのポインタの比較を避ける）。最初の範囲は `Option<ptr<T>>` だけ、入れ子の外側は札を残す。
- 訂正（F、issuecomment-8031424039）：来ない辺の除外は安全だが、A2の代わりにならない（`if (c) { None } else { Some(p) }` から始まる `loop` が拒否される）。本線ではA2を先に入れる。「落ち着いた状態H」の定義は issuecomment-8031383226 に追記した。

### #2491（第9回：有効な範囲を値と一緒に運ぶ。2026-12-24〜25）

- **問1** issuecomment-8038943295：16要素の上限、実行時長の `subspan`、上下限だけで足りる和と差、`>>`、固定長Arrayの確保は、仕様どおりで実装の不足。関係が要る `off + i` は下限の外だが禁止ではない。不可は、実行時長の確保、span仮引数、`struct` の中のArray、`uN` のビット演算（規定が無い）。
- **問2**：事実は「値」にだけ付け、場所に付けない（読み直したら別の値）。#2480 と違い、数の事実は後から嘘にならないので、消す表は要らない。注意は合流、`loop` の先頭、書き換わる局所だけ。容量＝初期化済み、読み書きの範囲＝span、論理長＝`subspan` の長さ。CVE-2025-9086 の形は、論理長で切った範囲を使う所だけ型で防ぎ、他は防がないと明記。
- **問3** issuecomment-8039124775：(2) span仮引数（と `Option<span>`）を先に単独で採る。(1) `Buffer<T>` は型1つと操作3つ、確保の時に全部埋める、長さは変わらない。安全の柱は「`Buffer` を含む型は参照越しに置き換えられない」。証拠の引数は0。採用はオーナーが決める。
- 件数の見込み（Vの厳しい数え方）：今7、(2)だけで8、(1)も足して10。14には届かない。投資の理由は件数でなく保証。
- 粗い測定：確保の時に埋める費用は、すぐ全部 `memcpy` する使い方で4KBが1.4倍、64KB以上で約2倍。1バイトずつ処理するなら差なし。
- 模型 `m2491_range_model.py [本数] [seed] [外す規則]`：4,000本×3で違反0。外すと必ず違反が出る。弱いのは `loopset`（本体で書き換わる局所の見落とし、17/2,000）。
- 問2の本文は issuecomment-8039126459。**#2489 の文案**（`field_name: binding_name`。`match` には及ばない、`OneBacking` には使える、`_` は入れない）を #2489 に投稿。採用はオーナー決定済みで、文案の裁定待ち。
- 次にすること：#2491 はFの反例（特に `Buffer` を含むsumの借用の `match`）とオーナーの採否を待つ。
- **案(2)の直し（Fの反例の後）：** #2491 の「案(2)の直し」が正本で、§25.11 の文案は前のものを置き換える。要素は数、`bool`、`byte` と、それだけの積・固定Arrayに限る（直和の中身が終わる反例が消える）。範囲の束縛は貸し出せない。外側が直和の形は §26.18 と要約で止める見込みで、Fの確認待ち。問2の表は3、4、5、8行目を直した。
- 案(1)の一番重い代償：`State` の中のバッファを後から確保する形（zlib `inflate.c` の窓）が書けない。
- 教訓：「持ち主は貸出中だから安全」と言う時は、直和の中身（payloadの出現）が終わる形を必ず別に確かめる。束縛そのものの `loan_write` も毎回見る。
- **旧仕様との関係（Jojiの問い、2026-12-25）** issuecomment-8048459406：実行時長の確保は Draft 17.4〜17.49 に意味だけあり（§3.2 `allocate(size, align)`、§3.3 分割、§15 動的な持ち主、§25.10 `unchecked loan_span`）、書く形は未決だった。外したのはMinusの前の17.50（2026-12-14、#2238、PR #2241、DI-035）で、理由は縮約。案(1)は旧§15・§25.10 の「全要素が常に生きている」場合。件数と順番は変わらない。非規範の `NewLang_v0_surface_Draft1(_1).md` はリポジトリに無く、未読。
- 教訓：機能の拡張案を出す時は、`git show spec-v0-draft17.49:` の同じ節を必ず先に読み、旧規則との対応を案に書く。
- **実行時長のバッファの文案（第10回の準備、2026-12-25）** issuecomment-8048882938 が正本。前の案(1) `Buffer` を置き換える。既定ゼロ埋めの `HeapArray`、埋めずに書いた所まで読める `HeapPrefix`、空の時だけ入れる `put_if_none`。Jojiは追加を許可済み、詳細はこちらで決めてよい。ただし第9回を閉じるのが先。
  - 模型 `m2491_heap_array_model.py`（6万本で違反0、規則を外すと違反が出る。緩和版の呼出し側の照合は検出力が弱い）、費用 `m2491_heap_array_cost/`。
  - 残り：CとFの確認（第10回）、`realloc` 相当の `resize`（伸ばす形は1.3〜2.8倍）、名前。
- 教訓：速さの比較は、同じ版を2回入れて測り（again）、順番を交互にする。最初の測り方では同じ版どうしで1.45倍の差が出た。
- **バッファの文案への追加（第10回の準備、2026-12-25）** issuecomment-8049495360：`capacity`、`write_at`、`unchecked read_at`、`unchecked set_filled`、`resize`。`unchecked` が引き受けるのは「もう書いた」だけで、範囲は検査し続ける。飛び飛びの読み書きはCと同等。伸ばす形は `unchecked` では速くならず、`resize` で0.8〜1.3倍。前の「1.3〜2.8倍」は小さすぎた（写し直しは1MBで約13倍）。
- 教訓：確保の速さは、直前に走らせた版の確保の状態で変わる。比べる2つだけを交互に測る（`bench_grow.c`）。
- **`realloc` の内訳** issuecomment-8049516773：後ろが空いていればその場で拡張（ふさがっていれば写しと同じ）、大きい領域は `mremap` でページの付け替え（写しの約半分の時間）。`resize` は持ち主を値で受けるので `unchecked` なしで足せる。
- **第10回（2026-12-25）**：#2491 に3つ置いた。(1) §25.11 の最終文はpatch `m2491_span_param/spec.patch`（issuecomment-8053030643、台帳は DI-049）。(2) バッファの最小形は issuecomment-8053104261 が正本：`HeapArray`、`try_heap_array`、`release_heap` と、fieldの `HeapArray` への `replace`。`put_if_none` と `push` は落とした（実際のCで、空の時だけ確保9、入れ替え・伸ばす12）。(3) Cとの接続の調査は `m2491_c_boundary/`。CからPankの入口が先。入口の関数は呼出し元が無いので、本体1回の検査だけで安全と言える性質を保つ必要がある。
- 教訓：新しい操作を足す前に、実際のCで要る場面を数え、今ある操作の条件を緩めて済まないかを先に見る。
- **第11回（2026-12-25）**：最小の `HeapArray` から `replace` を除いた仕様と台帳（DI-050）のpatchは `m2491_heap_array_spec/spec.patch`。分解と移動の責務は §16.1・§4 で足りた。新しく書いたのは、field・ref仮引数・fieldの貸出に使える型の追加と、参照越しの置換の禁止だけ。`HeapArray` を持つ積の `Option` は最初の版から外した。
- 次に `replace` を足す時の注意：呼出し後に残る「長さの事実」は、仮引数の型でなく、呼ばれた関数が実際に置き換えるかで消す。型で消すと、今書けるプログラムが壊れる。
- **第12回（2026-12-25）**：CからPankを呼ぶ入口 `export(c) fn` の文は `m2491_c_entry/spec.patch`（§31.1、DI-051）、R向けは `ENTRY_FOR_R.md`。印は `nonnull` と `cstr` の2つ。`Option<V>`（Vは数）は `const V *` を入口で1回読む形にして、内部の `Option<ref>` を増やさずに済ませた。
- 教訓：ヘッダに `[static N]` や `nonnull` を書くと、CコンパイラがNULLの確認を消す。引数の重なりは番地で比べられるので、型が違っても確かめられる（前の案は誤り）。
- 移行像の文書（`docs/NewLang_C_Migration.md`）は `m2491_c_entry/migration.patch`。写す操作は `m2491_copy_elements/spec.patch`（§25.6a、DI-052）：長さは等しいことを求め、重なりは許す。残りは (4) 埋めない確保の案の直し（急がない）。
- **#2520（2026-12-25、オーナーの追加の依頼）**：一括コピーの点検、棚卸し（`m2520_c_special/`）、埋めない確保 `HeapPrefix` の文（`m2520_heap_prefix/spec.patch`、§3.2d、DI-053。Fの反例待ち）。`put_if_none` は入れず、`fill_next` を足した。
- 教訓：ref越しの `push` のくり返しはCの3〜28倍（確認と個数の更新が残り、ベクトル化しない）。範囲を先に1回だけ確かめる形ならCと同じ。`unchecked` で確認を消すより、確認を1回にまとめる方が効く。
- 訂正：前の案の「約束を破っても範囲外は起きない」は言い過ぎ。未初期化の値は、読むたびに違う値として扱われうるので、後の確認も当てにならない。
- **Fの審査の後（#2520、2026-12-25）**：patchを当てる順は `m2491_c_entry/spec`、`m2491_c_entry/migration`、`m2491_copy_elements/spec`、`m2520_heap_prefix/spec`、`m2520_guards/spec`、`m2520_unchecked_assert/spec`（main 4be6b586）。`HeapPrefix` は伸ばさない形だけにし（DI-053）、`resize` と飛び飛びの書込みは `LATER_STAGES.md` に分けた。`m2520_guards` は「今から守ること」6つ（DI-054）。`m2520_unchecked_assert` は、1か所だけ確認を省く `unchecked assert(P)`（§8.4a、DI-055）。
- 教訓：本体を持つ操作は「何回動くものとして検査するか」を必ず書く。「inlineのブロック」とだけ書くと、ちょうど1回と読まれ、本体での解放と、1回目だけ正しい事実が通る。
- 模型 `m2520_heap_prefix/model.py`：`fill_next`、`loop` の持ち回り、`resize` を含む。4万本で違反0、`--stage 1` でも0。`f(w, w)` の事実は偶然では当たらず、`model_alias.py` で狙って確かめた。
- **第12回の結果**：`HeapPrefix` 第1段と `unchecked assert` は確定（#2520 issuecomment-8067751842、実装は第13回の候補。仕様書への反映は実装のPRと一緒）。
- **第13回の準備**：整数の3つは `m2520_integers/spec.patch`（上の6つの後に当てる。§§5.3、5.5a、5.6、DI-056、確定。実装は第13回の候補で、Fの `f2520/ints.py` 23組を必ず流す）。普通の関数で約束にできない条件の数は `m2520_requires/`：40関数中15、24題材中12以上。呼ぶ側だけの条件は11で、どれも入口で1回確かめれば済む。残りは、構造体に入れた値の約束と、呼び先の結果の範囲。
- 訂正の記録：「`u16` を15桁左へ送ると `int` をあふれる」と書きかけたが誤り（2147450880 で収まる）。Cの桁あふれの注意は、動かしてから書く。
- **第13回（#2526 の2、Cとの往復の設計表）**：材料は `m2526_roundtrip/`。芯の案は「Cの型を、名前だけで宣言する」1つで、借りる、fieldを名前で読む、持ち主として受ける、の3つがその上に乗る。並びはPankに写さず、段階1・2ではCコンパイラとヘッダに任せる。件数はVの条件の型を待つ。題材は開かない。
  - 後半（件数）：入る／止まる見込みは、今3/3、`call`＋`type` 6/5、`own` 8/6、以後 `field`・`fptr`・`slot` は1つに入る+1、止まる+0（12件、Vの1人の読み）。返ってくる番地を分けると、`call`＋`type` は5/4。土台は「持ち主を運ぶ直和とOption」で、§26.1 は `Allocation` を運ぶ直和を挙げるが、main fb4fdf46 は断る。既定は「渡したら、失敗しても渡ったまま」（書き忘れが二重解放でなく解放漏れになる側）。
- **第13回（#2531、PankからCを呼ぶ最小案の点検）**：`m2531_extern_c/`。§31.2 の下書きと反例。採用はJojiの判断の後。芯は、入口の約束を「この関数から呼ばれうるCの関数の一覧」に対して書くことと、「`ref` で渡した物の寿命を終えない、番地を覚えない」を今から厳しくしておくこと（後の持ち主の機能と衝突しない）。
  - 直し（C審査 8081493960）：同じ番地は先頭1バイトの範囲として止める。`extern(c, 綴り)`。書くだけの範囲は `HeapPrefix` から持ち主を除いた `Prefix<T>`＋結果で個数を知らせる `counts`（`fill.patch`、HeapPrefix第1段が前提、Fの再審査が要る）。
- **第13回（#2531、structの欄の補助関数）**：`m2531_fields/`。言語に足さず道具で済む。値の欄の読み書きと、固定配列の全体の写しだけ。ポインタの欄、`->`、添字つきの読取りは作らない。道具が作った関数は、6つの約束を形だけで守る。
- **第14回（#2531、§31.2 の確定文）**：`m2531_final/spec.patch`（main 926f45df）。台帳は DI-057（053〜056は文だけ確定、未実装の分に取ってある）。
- **第14回（#2533、持ち主を運ぶ直和）**：`m2533_owner_sum/`。§26.26a、DI-058。新しい規則は無く、使える型と位置を広げるだけ。`Allocation` などは元の領域との対応の検査が別なので分けた。

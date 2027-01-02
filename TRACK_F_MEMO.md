# Track F メモ

Track F は、Track C が指定した固定の候補を、実装の担当と独立に審査する。根拠は仕様、公開の対照、自分の測定。**2027-01-01 JST、オーナーの指示で、開発主体が元のプロジェクトへ戻った（第33回から）。** 新しい回を上に置く。「審査の決まりと、手順」「繰り返した失敗」は今も使う。「履歴」から下は古い回の記録（中の「現在地」「次」「待ち」は、その時の物）。

[C の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136) · [Development Process](https://github.com/wakairo/NewLang_Compiler/blob/main/docs/NewLang_Project_Development_Process.md)

## 第36回の先行着手（#2596、2027-01-02 JST、途中）

- 範囲と線は C の #2596 issuecomment-8302554167。mainへは第36回の開始の指示まで入れない。行8-2と持ち主の軸の例は `cand35.py`、`cand36.py`、`own36.py`、`ownrand36.py`、`ownhole36.py`（`f2665/`）。
- **mainの誤受理（#2697、PR 2695の段3で入った。Fの見落とし）**：1つの関数の中で、替えた後に同じ `ptr` をもう一度たどると、要約が書込みや前提を言い落とす。直しの PR 2699 `84e94279` は[可](https://github.com/wakairo/NewLang_Compiler/pull/2699#issuecomment-8304340079)、mainに入った。道具は `chase36.py`（乱数）、`chasetab36.py`（`LOOPS=1` も）、`aliastab36.py`、`runtab36.py`。**段3を広げる版には必ず流す。**
- **P本線 `02ab526a`**：[安全の線は可](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8304536789)。2つの変種が持ち主を運ぶ直和をくり返しで替えると内部エラーが残る（Pに依頼）。道具 `reborn2_36.py`（`ONE=1` も）、`sumown36.py`。PR 2699 の後のmainに載せた版は流し直す。設計の第2版は欄24に書き足しを頼んだ。
- **保証の記録 `4a515df2`（#2677）**：[不可](https://github.com/wakairo/NewLang_Compiler/issues/2677#issuecomment-8304585442)。作る関数へ渡す数だけを替えた時を見落とす。道具 `f2677/meaning36.py`、直しの案 `meaning36.patch`。次の版を見直す。
- 次：行8-2の候補（P要約）、Bの直した版、P本線の載せ直し。
- **教訓**：段や語を広げる版の審査は、「どこで替えるか × 何を替えるか × どの道でまた着くか × 先の状態（読むだけ、終わっている、別のDomain）」の表から始める。乱数4万本で3本の誤りが、表では1,015本出た。
- **教訓**：「値を入れる関数」のような拾い方は、それを呼ぶ側（数を渡すだけの関数）が替わる例で試す。

## 第35回（方針 #2136 issuecomment-8297713164、2027-01-02 JST、途中）

- 基点は main `755ffe8b`。段1と段2は PR 2690 でmainに入った（`4d43f5f0`。審査した版と `src` は同じ）。独立Rの #2664、#2679、#2686 は見ない。
- **要約の前提（#2596）**：段0b、段1、段2の直した版は全部可。段2の再帰の関数も32,000本で漏れ0。道具は `f2665/stage35.py`（集合 `heap`、`nest`、`fin`、`rec`、`own`、`end`、`loop`、`shared`）。**段3の線**：新しく通る物は、1本ずつ「書換えが本体の検査で通る」か「動かして正しい、対の誤りが断られる」を付ける。付かなければ本体を開く。道具は `line35.py`、`deadarm35.py`、`deadrun35.py`。段3の版は未着。
- **持ち主の中の情報の一覧（#2687）**：[処理 × 欄の表](https://github.com/wakairo/NewLang_Compiler/issues/2687#issuecomment-8297956319)、道具 `fields35.py`、`twoheap35.py`。残り2行：初期化ずみのbyteの合流、`HeapArray` の `swap`（仕様ではplaceに使えず、`replace` だけ）。
- **終える権利の仮引数（#2557、`d332cef1`）**：[可](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8298678273)。`ending35.py`（関数の形と置き換えた形の比べ）、`endhand35.py`。`take` を関数に分ける形は `P3-ROOT-PAYLOAD-UNSUPPORTED` で断る（次の候補）。
- **保証の記録（#2677）**：Evidence `4abe879a` に穴1つ（入口への約束の文だけが変わる時）。直した `d594f51ec` は[可](https://github.com/wakairo/NewLang_Compiler/issues/2677#issuecomment-8299444252)。道具 `f2677/reach35.py`。約束の文は「1回の呼出しごとに成り立つ事だけ」を書く決まり（C）。
- **mainの誤受理（#2693、PR 2683で入った）**：自分のDomainを持つ積が、くり返しの `continue` を1度通った後に外へ出ると、隣の数が入口の値のままだと信じる。[渡り道27種の表](https://github.com/wakairo/NewLang_Compiler/issues/2687#issuecomment-8299110672)、道具 `carry35.py`。0.7と0.7.1は影響なし。直しは PR 2692 の中。
- **守りの棚卸し**：[26個の結果](https://github.com/wakairo/NewLang_Compiler/issues/2687#issuecomment-8299444038)。`guards.py`（`f100a747`）を入れれば23個に試験が気付く。L14は呼ぶ所の照合が見る。L7、L8は分からない。道具 `guards35.py`、`guardtest35.py`。
- **本線 PR 2692 `2dfec788`（`HeapArray` のくり返し）**：[可](https://github.com/wakairo/NewLang_Compiler/issues/2692#issuecomment-8299721362)。長さの範囲の守りに試験が無いので、足すよう求めた（`lenshift35.py`）。道具は `heaploop35.py`、`delay35.py`、`outer35.py`、`nestkey35.py`、`mutheap35.py`。
- 次：段3の審査、一覧の残り2行、`guards.py` と `tests/p2688` に足した例が本当に落ちるか、の確かめ。
- **教訓1**：「処理 × 欄」の表に「どこで読むか」（同じ腕、次の周、出口の後、関数の外）の軸が無く、#2693 を見落とした。軸を足す。
- **教訓2**：守りを外す調べ方は、守りが**無い**所を見つけない。表と両方要る。
- **教訓3**：くり返しの仮定を壊す例は、何周も遅れて外れる形（送り列）で作る。入替えと乱数だけでは、長さの守りを外しても気付かなかった。
- **教訓4**：新しい例は、良い方が通るかを先に見る。全部が同じ理由で断られたら、試験になっていない。
- **教訓5**：「失う受理」が出たら、変える値を大きい数に替えてmainで動かす。mainが誤りで通していた物かが分かる。

## 第34回（#2678、2027-01-01 21:33 JST〜、途中）

- 基点は main `5b1a13b0`。独立Rの #2679 と #2664 は見ない。
- #2670 が入った版：[長さは `73012644`、数・真偽・大小は `8d58c902`](https://github.com/wakairo/NewLang_Compiler/issues/2670#issuecomment-8281481259)。例と二分の道具は `f2670/`。
- §18.1eの3形：[重大な反例なし、文を2か所足す](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8281571437)。負例は `f2665/neg34.py`（`REMAKE=1` も）、`govern34.py`。本線の候補ごとに流し直し、「まだ扱わない」で断った数を別に出す。
- 仕様の PR 2680 `5dae1f99`：[可](https://github.com/wakairo/NewLang_Compiler/pull/2680#issuecomment-8281712987)。
- 保証の記録（#2677、Evidence `bb4f2eae`）：[コンパイラの差分は可、外の道具は直してから](https://github.com/wakairo/NewLang_Compiler/issues/2677#issuecomment-8281712788)。例は `f2677/break34.py`（0で合格）。**入口が2つ以上あるプログラムは、Cを通って状態がつながる。** 呼ぶ側をたどるだけでは足りない。
- 保証の記録の直した版（Evidence `3c91d4e7`）：[可](https://github.com/wakairo/NewLang_Compiler/issues/2677#issuecomment-8282582435)。例は `f2677/break34b.py` を足した。
- 要約（#2596）：「不明」と出す直しは[可](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8281892217)。番号と長さ、byte（`9b54f33de`）は[可](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8282691858)。持ち主を終える要約の試作2は誤受理3種類でPが取り下げた。**型が決めるのは効果だけで、部品の組、配置、link先の生存は決まらない。** 道具は `f2596c34/`。
- 型と診断（#2676）に保証の記録を載せた `74e6717f`：[可](https://github.com/wakairo/NewLang_Compiler/issues/2676#issuecomment-8283023162)。道具は `f2676/`。
- **本線 PR 2683 `084493ed`（中身は `aa4d6516`）**：[安全の線は可](https://github.com/wakairo/NewLang_Compiler/pull/2683#issuecomment-8284201313)。[訂正と、小さい直し `parts-4b816c07.patch` の判定（可）](https://github.com/wakairo/NewLang_Compiler/pull/2683#issuecomment-8284363492)。**失う受理が1つの形である**：空と分かる直和の、来ない腕で別の持ち主を終え忘れる形（`f2665/dead-arm34.nl`）。Cの裁定：断る方が正しいので例外として認め、そのまま入れる。
- 本線の道具（全部 `f2665/`）：`loop34.py`（`continue` で取り替える）、`shared34.py`（外のDomainを共有。`FN=1` は仮引数、`FN=2` は部品を別々の仮引数）、`whole34.py`、`lhand34.py`、`lostonly34.py`（失う受理だけを速く数える）、欠陥 `mutloop34.py`（14個のうち4個に気付く。残りは理由を確かめていない）。
- 途中の候補 `7af13199` は、くり返しの `break` でコンパイラが落ちるか止まらなくなった（`f2665/break-crash34.nl`）。`f31cdd06` で直った。**受理を広げる候補は、sanitizer つきで組んだコンパイラでも流す。**
- **落とし穴**：Domain の取違えは、動かしても見えない。作る側で本当の Domain を覚えて印を付ける。印は多めに付くので、受理された物は読んで決める。
- **落とし穴**：「失う受理0」は、受理だけを比べる速い道具で数万本を見てから書く。1,200本で0でも、27,000本では1本あった。
- 次：独立Rの結果の後に頼まれた物。mainに入った版が審査した物と違えば流し直す（SHAが変われば `neg34.py`、`govern34.py`、`lhand34.py`、`shared34.py` の3つの形、`lostonly34.py`、`runboth.py` を流す）。

## 第33回（#2665、2027-01-01 JST、完了）

- 基点は main `a674fc06`。線は #2665。独立Rの #2664 は見ない。
- **候補の前に負例を固定した：** [壊れうる所の表と、固定のSHA](https://github.com/wakairo/NewLang_Compiler/issues/2665#issuecomment-8270198591)。道具は branch `claude/project-thread-rtu8lt` の `f2665/`（`run.py newlangc` で全部流れる）。mainは誤受理0。
- 次：本線（#2657）の候補が来たら、`run.py`、わざと入れた欠陥、公開の2万本との比べ（`f2620/runboth.py`、`f2596w/bothways.py`）、合わせた版。締切は 1月2日 18:00 JST。
- **要約の三分類に反例2つ：** [表と例](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8270399196)。「使っている所に当たる」は本体を開く。リンクを持つ持ち主は、印だけでは足りない。足した負例は `f2665/told33.py`（負例43、対照37、commit `85882b6b`）。候補には `run.py` と両方流す。
- 本線の候補 `4935b13b` の下見（判定ではない）：誤受理0、[Cを作れない形が1つ](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8270961862)。最後の版で、`run.py`、`told33.py`、`lift33.py`、欠陥、`runboth.py`、時間とメモリ、3つの組み立てを流す。
- §18.1eの線を外す問い（次の回）：[反例なし、return・match・break は未確認](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8270962017)。道具は `f2665/lift33.py` と `lift.patch`。
- mainの不具合：[受理したのに組めないC](https://github.com/wakairo/NewLang_Compiler/issues/2665#issuecomment-8270962182)。直すかはCの判断待ち。
- PR 2668（#2596の理由の名前、`01e8092b`）：[可](https://github.com/wakairo/NewLang_Compiler/pull/2668)。前の版は `-DNEWLANG_SUMMARY_RETURN=always` の監査だけが落ちた。**監査や `decide_definition` を変える候補は、この組み立てでも流す**（`f2665/audit_same.py`）。
- PR 2667（#2663、`9bee9464`）：[安全の線は可](https://github.com/wakairo/NewLang_Compiler/pull/2667#issuecomment-8270442294)。SHAが変わったら流し直す。
- **mainの穴（#2670）**：[原因と表](https://github.com/wakairo/NewLang_Compiler/issues/2670#issuecomment-8273273218)。くり返しの本体が同じ値を書き戻すと「中身は同じ」という仮定を確かめ直さず、長さ、大小、boolの古い事実が残る。直しは PR 2673。
- PR 2672 `c093db16`：[安全の線は可](https://github.com/wakairo/NewLang_Compiler/issues/2672#issuecomment-8273273361)。**PR 2673 `a44759d1`（2672を含む）：[可](https://github.com/wakairo/NewLang_Compiler/issues/2673#issuecomment-8273268363)**。誤りも通していた形の正しい4本は、失う受理に数えない。
- **本線 PR 2669 `564d4f6f`（src は `23cb470d` と同じ）**：[誤受理0、mainが通して断る51本](https://github.com/wakairo/NewLang_Compiler/issues/2669#issuecomment-8273505344)。[Cの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8273515518)：くり返しで運ぶ直和をそのまま返す形（25本）は直してから入れる。定数の `if` の4本は例外、2人から選ぶ22本はDeferred。
- **PR 2669 の最後の版 `8fbee0a3`：安全の線は可**（同PRの最後の「Track: F」の投稿）。途中の `effd4774` は、検査は通るのにCが作れない形を見落として一度「可」と書き、すぐ直した。足した表は `giveback69.py`、`inplace69.py`、`givenknown69.py`、`emptysum69.py`（値も比べる）。残り：確保の `match` だけを関数に切り出すと断る。
- **繰り返さない失敗**：乱数で出た「食い違い」は、**全部を縮めてから**判定を書く。3本だけ縮めて「来ない腕だけ」と決めたのが誤りだった。
- **`choose` の要約（PR 2673 の上の2つの差分、Evidence `ebbccc31`）**：安全の線は可（#2596 の最後の「Track: F」の投稿）。PR になって差分かmainが変わったら流し直す。
- 道具（全部 `f2665/`）：くり返し＝`late*.py`、`lenid.py`、`nest73.py`、欠陥 `mut72.py`。持ち主＝`wide69.py`（乱数と、関数への切り出しの対）、`loop69.py`、`lost69.py`、`parts69.py`、縮める `shrink69.py`、欠陥 `mut69.py`（次の版で置換元を合わせ直す）。要約＝`origin.py`、`origin_call.py`、`origsum.py`、欠陥 `mutch.py`。
- PR 2669 に使った組：`loop69.py`、`lost69.py`、`wide69.py`、`parts69.py`、`run.py`、`told33.py`、公開の全部（`../f2620/runboth.py A B 0 1`）、`total.py`、欠陥、PR 2673 と合わせた版。組み立ては `needed`、`always`、`never`。
- **落とし穴**：表を間引く時、間隔が表の次元（3、5、7）の倍数だと、同じ腕だけを見る。4 や 11 を使う。
- mainの不具合（第34回でP型と診断が直す）：持ち主があると分かっている直和の、来ない `Vacant` の腕で確保すると `P3-INTERNAL`。
- 引き継ぎの道具 `handover/f/setup.sh` は、このmainでも動いた。

## 第32回 #2661 新HEADの独立F再審査

**通常処理列の末尾で実producerを直接返す明示Returnに限り採用可。** 固定HEAD `ab00de0b032039528d1f328e5fe7a4d7cab9d055`／tree `1573e71bc32818179faaa1e5fb592e97a06e9938`、仮合成 `d36dc3e8df409de69887ae85be9e82dca1ad9472` も同tree。#2660採用後の新基点 `e1cfa1601f5236eb8a11ca0c98b0ef37f94c6fff` と旧審査差分でstable patch-id `cd59388516d5bc015d10e3ad718b5e8d3c8ed79f` が一致。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8249630089) · [#2657のF判定](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8268714024)

独立F CloudのGCC 14.2 Release frontend-onlyで固定15本を比較し、対象の明示Returnだけが両入口で拒否から成功へ。Cライブラリと通常C17実行ファイルの各16経路で、確保成否、値、終了順をGCC・Clang・GCC ASan+UBSanで照合した。旧formal残留、腕内別元e3、派生6本の拒否と出力保全を維持。公開114本はCHECK受理104・C生成受理103で一致。指定CIは同一HEADの16/16成功。実行11枠のジョブログで仮合成の完全SHA、Full、接頭辞指定なしを照合。 [固定証跡](https://github.com/wakairo/NewLang_Evidence/tree/1fa6df986b614959d834b94c04bc3cfe2ee373a8)

## 第32回 #2661 通常の明示Returnの独立F審査

**指定範囲で採用可。** 固定HEAD `153e374e3817baf7fd973155c5ed95f81e603bf3`／tree `0bee9c65e8e351f95386f3d0c9a66a3dceb85c17`、基点は #2659 の `433eedfc28f57312f1c04fab7fe5f99aa011eb0f`。唯一の正本退出の型・値・post-stateを通常列末尾の明示Returnに結び、登録済みの実producerのBODY結果を対応させる。旧formal全終了と、新root・世代・Domain・元Allocationの照合は既存条件を通る。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8249182089) · [#2657のF判定](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8249339531)

独立F CloudのGCC 14.2 Release frontend-onlyで比較。固定15本で元の明示Returnの1本だけが両入口 `CUSTODY-RETURN-ORIGIN` からrc 0になった。Cライブラリと通常C17実行ファイルで、入力1・7×確保3回の全成否を厳格GCC、Clang、GCC ASan+UBSanとも各16/16。旧formal残留、腕内別元e3、追加6派生の拒否と出力保全が一致。公開固定114本もCHECK・C生成・診断・保全に差なし。束縛を挟む明示Return、複数退出等への一般化、#2660との組合せ、main向け必須CIは判定範囲外。異なるDomain派生はscope診断が先行した。 [固定原ログ・復元手順](https://github.com/wakairo/NewLang_Evidence/tree/a6e257ade8e7dc98f0495143f0681377d0de1392)

## 第32回 #2657 事前審査と固定部分候補

事前審査では、到達辺と結果place、実root・世代・Domain・Allocation・依存と他方の終端を同じ事実で保持する条件を固定した。通常producer e7、明文Deferredの腕内新規e3、後退辺、要約のactual置換と失効、C17が消費するIF腕/BODY/退出射影を確認。 [事前報告](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8248969042)

**#2659の通常producerは局所適用可。#2660は記載の端末消費範囲で通過。** 部分HEAD `433eedfc28f57312f1c04fab7fe5f99aa011eb0f`／tree `549a852f09fcd6c4023b6f6477e75f0c3042746f`、Draft HEAD `b51abef678038a5425225b9af8ea62fb36c1c83d`／tree `33abc30c753c5aaab17644d3661d3fcbcdf530e0`、base `5ecfdb879a070ce7799e14fcbf82bf260c344960`。Draft仮合成 `45dd267dc1bec5c8a0235fdccebe792030af6fc1` は同tree。独立F CloudのGCC14.2・CMake3.31.10 Release frontend-onlyで3版をビルド。公開114本は部分5改善・109同一、Draft32改善・82同一。 [候補報告](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8248982418)

旧formalを全終了した後の同じ通常列のproducerと実結果、root・世代・region・Domain・Allocationの真正な関係をコードで照合し、3独立正常tailは各16経路、GCC/Clang/ASan＋UBSan各48/48。Draftでは実腕を端末に一度渡して消費後にCopy結果をjoin。独立15本6受理・9拒否、各68/68。早期Return・Continueと短絡の公開114実行、名前24実行、d1/d2と独立runtime5選択756実行が期待どおり。旧公開104本・3055下限も一致し、関連GCC CTest 4/4、Clang ASan holdingとASanコンパイラで出口・重点18入口を確認した。

本線のd4は両入口P13、s5はCHECK0・C17P13。新producerの明示ReturnもCUSTODY-RETURN-ORIGINが残る。Domain違いのF派生はP5責務診断が先行し、Domain目的診断の証拠には含めない。一般のcallee正常出口をscope/loan終了後のcaller結果placeへ結びつける保証が次の境界。今回の有限集合で新たな誤受理は再現せず、非公開R・全CTest・LLVMは実測範囲外。証跡の別取得で独立対照と公開nativeを再現した。 [固定原ログ・復元手順](https://github.com/wakairo/NewLang_Evidence/tree/a73a85171ac9dd129ae2497482441fd9887a3741)

## 第31回 #2656 最終HEADの独立F審査

**指定F範囲で採用可。** `70a2ebe68041662039d129723578845e6eb7a626`／tree `1eddf197ccd5606e2e5b7d301abcba629b2b5a85`、自然仮合成 `218b06da80230b9f51f5f8fd534b83c480508e6c` と同tree。直親 `5526400711aba422fbb3b2fbe3ca6f7d421cc391` との差分は `tests/p2557/after_calls.py` のみ。既知falseを入れるswapは両入口0／`UNENTERED-ARM` で実呼出しも結果0、未知Boolは両入口 `SPAN-ELEMENT-BOUNDS` と既存・未作成出力の保全。従来の独立F CloudのGCC Release／Clang ASanで `after_calls` 各79/79。自然Production f2も740/740。 [#2557のF判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243809599) · [自然Production f2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52896693218/job/163761458520)

**#2655の公開M・P原本は旧C17拒否から両入口0・厳格実行各8/8へ。** Vacant・Denied・Sealedを分け、3確保の全成否で値0/1/5/6と解放順が一致。右項到達時の一時確保は1回。選択前後のpayload、root、incarnation、Allocation region、Domainは各腕で一致。旧2原本と有限タグ2本の2案は公開Cとバイト一致。計装専用の同タグ別処理でC17 4と出力保全を確認。#2653・#2654、Cライブラリ・実験u8の判定を維持し、34対照の実行はGCC/Clang/ASan＋UBSan各99/99。前回公開104本と通常CLI下限3055本に差なし。別取得の証跡から再現した。 [原ログ・復元手順](https://github.com/wakairo/NewLang_Evidence/tree/c3e1413d852f7269b3cb1c28c7b7fc55aca5777a)

## 第31回 #2656 固定HEADの独立F審査

**#2653・#2654は指定範囲で採用可。#2655は版内C17未達を維持。** HEAD `4375d52ab04bcd88f852394fa8805aa05f64c6b1`／tree `4714ca3b5564bbac2d34ec1eaa50e566d021f841`、実base `9f28497f0b37a52d7af1ddf74085bb57521ac3e1`。指定仮合成 `b9028c7f5df96c13418441f3426b62c6907328f9` とPR表示の `43207cb097b6566903beed1ce83a61e562c04bd3` も同tree。既知Copy条件で選んだ長さ13/4の直接フィールドを両入口で確認し、未知Bool派生は基線でも6経路通過。短絡右項が必要な場合だけ一時領域を確保・終了し、両実ownerを一回ずつ終了。相手の終了漏れ、別条件・境界の誤り、未到達のbool添字を拒否し、出力を保全した。 [#2557のF判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243238023)

右項に到達するAND/ORの認証済み2案が公開Cとバイト一致。#2655はM・P両原本でCHECK 0・名前付きC17 4で、後続のVacant腕の有無が異なる。既存・未作成出力を保全。Cライブラリ・実験u8の所有例は目的診断で公開を拒否し、Copy例を外部Cから実行。20対照11公開・9拒否、厳格GCC/Clang/ASan＋UBSan各57/57。前回公開104本、共通3054本が一致し追加1本を受理。GCC CTest 4/4、Clang holdingの通常とASan、ASan計装したコンパイラの重点12入口を確認。別取得で対照・一時C17案を再現した。 [固定証跡](https://github.com/wakairo/NewLang_Evidence/tree/cf09a253bd24e0c21e63ca614ee5cd1ecae06dcb)

## 第31回 #2652 修正版の独立F審査

**指定F範囲で採用可。** 固定HEAD `79541b5cbd96fc00486ea168d9438142c9bd06c9`／tree `f2c2673a3668f1a3439213428634b4323179c8fb`、自然PR仮合成 `5423ab0e51cc399dcfa726f8e82c604b9d3fcf37` と同tree。差分はC17解放出力のみ。 `taken-conditional-trial` は生成Cから未使用の `nl_release_one` が消え、厳格Clang 19と同ASanで成功。解放のある3対照ではブロック内宣言と呼出しの数が一致し、成功・確保失敗の実行は各12/12。完全なClang holdingもASanあり・なしで通過。自然PRのClang 23 ASan a1はholdingを含め93/93。 [#2557のF判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8242367380) · [自然PRのASan a1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52888869683/job/163735707007)

公開104本と固定F 35本は旧HEADの測定と一致。版内74/74は両入口と厳格GCC native、公開規範負例17/17は目的拒否と出力保全。固定対照の実行31本はGCC・Clang・ASan＋UBSan各100/100。e01の実owner Returnと非所有Break、e03の同じptr ownerの運搬、既存下限3054本を再確認した。派生右項の `P13-JOIN-PRECISION` は継続。全CTest・LLVMはFのローカル実測範囲外。 [固定証跡と復元手順](https://github.com/wakairo/NewLang_Evidence/tree/fd78a85630c624886cafbe94974224bb0528a5a8)

## 第31回 #2652 固定HEADの独立審査

**要修正。** `9406b6d07eab8873f231646c1707148bc6c278eb`／tree `a45188cd374591c1715a809cbcefd188af9dd550`、基線 `677dd17f97d34cbd6e2dc51e4d7571594906e103`／tree `0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2`。自然PR仮合成 `7ac5d7ccd1af31748a9da19ecc8b85e6c4a31ac2` と同tree。既存 `taken-conditional-trial` は両版のCHECK・名前付きC17が0。候補の未使用 `nl_release_one` により厳格Clang 19.1.7はASanあり・なしで基線0、候補1。最初の実装差分 `e7541ef8943a39575336622c92dbd4cafadfa837` でも再現し、自然PR ASan a1はClang 23.1.3で同じ失敗。 [#2557報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8242219493) · [ASan a1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52887448777/job/163731008534)

公開104本の版内は候補74/74で両入口・厳格GCC nativeを通過（基線の両入口61/74）。F対照で左・右の元と解放順、短絡、MATCHの保持と終端、e01のその周回のReturnと全失敗のVacant Break、e03の同一元ptr運搬を照合。Fの到達31本の通常・確保失敗はGCC・Clang・ASan＋UBSan各100/100。公開規範負例17/17とFの3負例は目的拒否と出力保全。既存下限3054本は完全一致した。右項の確保結果でptr ownerを選ぶ派生は両版 `P13-JOIN-PRECISION`。DeferredとE2構文外、全CTest・LLVM・非公開Rを版内成功集計から分けた。別F CloudのGCC 14.2／CMake 3.31.10 Release frontend-onlyで測定し、証跡の別取得からClangの回帰とF対照を再現した。 [原ログ・復元手順](https://github.com/wakairo/NewLang_Evidence/tree/f27f58167eafe85805a4d685bd2348f88dbed885)

## 第30回 #2651 最終HEADの独立審査

**指定F範囲で採用可。** 固定HEAD `3d4d65f584ccf6b8ac544f544421ad39faf4fd3b`／tree `0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2`、基線 `e165edcdaee105632f821ff88d74baec78dddc5b`／tree `4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c`。自然PR仮合成 `1926b15c68530afe8ccb77da2563173af6a28889` と同tree。h07/m3/m4/h09/A2/B4/a10、単一owner終端とCopy直和、入れ子MATCHの3退出を確認。A2/B4の8負例とFのsubspan境界は `SPAN-ELEMENT-BOUNDS`、3退出で元ownerを残した対照は `P5-SCOPE-OBLIGATION`。公開台帳と派生42本は両入口28受理・14拒否。GCC O0/O2・Clang O2・ASan＋UBSan O2は各49/49、退出派生はGCC/Clangで18/18。既存 `taken-conditional-trial` は厳格Clangで確保0回、既存下限3047本と追加7本の測定も一致した。 [#2557判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8220091751)

**#2270の整理は同じ最終HEADで採用可。** 整理コミット `6d2cc095a58e553cf76ab0ad4968c2a878b5c7a6` を祖先に保持。記録を検査済みIFのIDに限定し、実結果・各退出・BODY・C17の検査を維持。通常と読取り版の24入力×2入口は一致し、存在登録114件、二重集約省略224件、実結果照合・BODY登録48件ずつ、world入場26件を観測。固定16本は10受理・6拒否、拒否時の出力保全、生成Cと通常・ASan＋UBSanの各58/58が基線と一致。先行3行と旧 #2201 の履歴12件 `NOT_RUN` を保持した。 [#2270判定](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8220096010)

別F CloudのGCC 14.2／CMake 3.31.10 Release frontend-only、厳格C17はGCCとClang 19.1.7。両Issueの本文を照合し、証跡を別取得して公開・固定対照、退出、Clang holdingと読取り観測を再現した。全CTest・LLVM・非公開R入力はFの未実測範囲。自然PRのvalidation・ProductionはCの採用条件。 [固定原ログ・復元手順](https://github.com/wakairo/NewLang_Evidence/tree/cfb9f2339ab5a757f65e6dad5353f20b33c347c3)

## 第30回 #2270 合流後の結果の公開前判断

**固定実mainの判定は整理。** `e165edcdaee105632f821ff88d74baec78dddc5b`／tree `4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c`。選択記録の224回の参照は存在だけで腕番号・再実行BODYの読出し0回。省略と反対腕の対照は各8入力×2入口で受理と生成Cが一致。省略時は一般出口走査に延べ340件到達した。実腕のframe、移転元の消費、各退出の責務、実結果、BODY commit、C17 world入場は独立に検査する。正常結果の代表7/2に対して早期Returnの実結果3/1がBODYに登録された。同じ数値IDを持つ別腕と別履歴の交差照合を拒否した。 [依頼](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8219039105) · [#2270報告](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8219377623)

固定16本は両入口で10受理・6拒否で、名前付きC17の既存・未作成出力を保全。別F CloudのGCC 14.2・CMake 3.31.10 Release frontend-onlyで厳格C17 O0/O2の通常native、ASan＋UBSanは各58/58。公開p2199所有者viewの8入力とholdingは成功。追加の公開派生3本は両入口で受理。このうち2本で専用frameの検査失敗と、その経路のBODY登録なしを観測。前回3行、競合拒否、旧 #2201 の12件の履歴 `NOT_RUN` を保持。派生対照のnative、LLVM、全CTestは未測定。 [初回判断](https://github.com/wakairo/NewLang_Evidence/commit/8e957072a7c1a57f0ad1da6996d639bbba0c7620) · [原ログと復元手順](https://github.com/wakairo/NewLang_Evidence/tree/d3b48b3b4f41bc6f559e79f12178be3ddb2876de)

この節は候補固定前の実mainの判断。固定候補の採否は直前の節に記録した。

## 第29回 #2650 最終HEADと #2270 追試

**#2650 最終HEADは指定範囲で採用可。** `17039ebb6c7d59b8919886713a9f2e3962786353`／tree `4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c`。指定実main `4b8cfdd8`／tree `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2` と先行 #2649 `cb54bc2e`／tree `fde760d7d71591ac353a386f694ff3231fcb562c` は祖先。#2649の採用可と先行対照の結果を維持。公開 `h06`・`h17` はMATCH腕のReturn・Breakからそれぞれ実退出に進み、成功・初回／途中OOMで元の解放順が一致。二ownerを終えた後の `Closed` Copy積を早期／通常の出口で確認し、元ownerを残す負例は `P5-SCOPE-OBLIGATION`。32対照は基線32拒否、先行4受理、最終12受理・20拒否で両入口一致。最終通常native・ASan＋UBSan各104/104、3版のholdingも成功。 [#2557の判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8216460301) · [証跡](https://github.com/wakairo/NewLang_Evidence/tree/a6631fadcd690bbb0c79d87e34859a65f9c2921b)

**#2270 は最終HEADで合流後の実許可を再確認し、公開前認証の4行目は保留。** 既報の通常・world付き結果を再現。 `h06`・`h17` と所有腕の早期退出を含む4例は射影記録省略でC17が4/4 `V1-BACKEND-UNSUPPORTED`。消えたplaceの証拠を外すと両入口で4/4 `CUSTODY-MATCH-CONTINUATION`。元の代表7/2と許可された3/1の区別を再確認した。合流後の選択記録省略8例・反対腕4例は両入口の受理と生成Cが同一。固定実mainの先行観測40行・試験対照48行・許可表は最終HEADでも一致。旧 #2201 固定12件は履歴 `NOT_RUN`。 [#2270報告](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8216527210) · [証跡](https://github.com/wakairo/NewLang_Evidence/tree/b75383a1e87685b9a0b3ad5bcb92357528bd5d83)

別F CloudでGCC 14.2／CMake 3.31.10、Release frontend-only。両証跡を別取得して再現した。LLVM、全CTest、非公開R原本、他の台帳未達は審査範囲外。

## 第29回 #2557 二つの独立owner引数と #2270 の残る二条件

**#2649 は指定範囲で採用可。** `cb54bc2e02079c27c7b7181a78669ef9b1dd9b04`／tree `fde760d7d71591ac353a386f694ff3231fcb562c`、実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb`／tree `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2`。公開m1・p4は両入口の `P8-SIGNATURE-PRECISION` から両入口0。二つの異なる実値・元領域、Copy引数、両確保成否、早期Returnと通常出口を再現。型違い、同じ旧ownerの二重使用、各出口の責務残しを拒否。19対照は基線0受理・19拒否、候補4受理・15拒否。候補で通常nativeとASan＋UBSan各36/36。公開9例のうちm1以外は診断維持。 [#2557報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8216061702) · [固定原ログ](https://github.com/wakairo/NewLang_Evidence/tree/3ee0f91e7b595ff5dc3c5c37ad4be85450bbf4b5)

**#2270 は上記実mainで合流後の実許可を固定経路まで確認。公開前認証の4行目は保留。** 真正な左右が同じpackage 3/backing 1に見える対照で両腕のframeと選択を確認。混在Returnでは正常結果の代表7/2と実許可3/1を区別でき、 `binding_use` から `owner_entry` のroot 12/incarnation 15/backing 1まで追跡。通常側は7/2から14/17/2。別腕・独立別履歴の持込みは拒否。通常BODY commit省略は両入口 `P3-INTERNAL`、実world付きentry seal省略はC17 7/7 `V0-C-EVIDENCE`、実Return射影の記録省略はC17 4/4 `V1-BACKEND-UNSUPPORTED`。合流後は記録省略8例・反対腕使用4例で両入口と生成Cが同一で、公開前検出は未確認。 `conflicting_loan` の既報と旧 #2201 固定12件の履歴 `NOT_RUN` を維持。 [#2270報告](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8216185969) · [固定原ログと復元](https://github.com/wakairo/NewLang_Evidence/tree/397c4b2eaedf741ea6aaf4284a57af7ef7ae7bec)

実装と別CloudでGCC 14.2／CMake 3.31.10、Release frontend-only。両証跡を別取得して再現した。LLVM、全CTest、非公開R原本は審査範囲外。

## 第28回 #2557 既知の非到達owner腕と #2270 通常carrier

**#2648 は旧§18.1cの指定範囲で採用可。** `a7dc21b74e6f49f0b452017469c533a5fdce7d38`／tree `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2`、比較実main `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d`／tree `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4`。公開ptr u1/u2の通常helper呼出しは `P3-INTERNAL` からCHECK/C17とも0。直分解・HeapArray・実確保と終了を維持し、誤型・責務残し・二重消費・別Domainを拒否。公開custodyの読取りでは、仮の腕と呼出しが親の結果に混ざらず、外側の値73と実ownerを保全した。非到達の書込みによる除算負例は `INTEGER-DIVISOR-ZERO`。候補11受理・6拒否、厳格C17とASan＋UBSan各32/32。 [#2557報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8214269666) · [固定証拠・原ログ](https://github.com/wakairo/NewLang_Evidence/tree/0c52d01ee26068ef5356887f1ebc8be57a586bf8)

**#2270 は上記実mainで競合拒否時の移転元まで独立確認。** localとrelayの両入口で、拒否直前・直後のAvailable、元place・package・root/incarnation・Allocation/Domain・live loanが同一。loan終了後の成功で元bindingがConsumedになり、同じ実権限が継続。合流後の `forward(selected)` と別腕／別履歴拒否は確認したが、許可決定点への根拠追跡は保留。公開前は各128件中15件でworld付きsealの要求条件に到達。試験専用コピーでgrant-resultのentry sealを省くと、CHECKは7/7終了0、C17は7/7 `V0-C-EVIDENCE`。全公開経路の省略検出は保留。旧 #2201 の履歴12件は `NOT_RUN`。 [#2270報告](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8214380457) · [固定証拠・原ログ](https://github.com/wakairo/NewLang_Evidence/tree/8823e93d2e009ce5c4a4df50ecb07847d7b874ae)

実装と別CloudでGCC 14.2／CMake 3.31.10、Release frontend-only。両証跡を別取得して再現した。LLVM、全CTest、非公開R原本は審査範囲外。

## 第27回 #2557 片腕Returnと後続統合 #2647

**直接差分と後続統合は指定範囲で採用可。** #2646で保留した直接MATCHの片腕ReturnはM裁定の固定原本と独立の両向き対照で解消。比較親は `557e84431a1cc651b0e451183433fa53c7e5d4ed`（tree `cc0c3b4e005eeb038b06fd8568468a34dadd1831`）。前回の固定18組と#2646の報告は参照先に保持した。 [今回のF報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8211661738) · [原ログ・固定入力・再現手順](https://github.com/wakairo/NewLang_Evidence/tree/610740ced789758ede4f2c1e3fb7e341726df0cb)

- `3e45dffa958d2db893b1f6a4554e1435d24bbeea`／tree `1f50753562bac78b773376bbb3839d562b670976`。Full ReturnとEmpty Return、入れ子Returnと通常腕、外側のwriteと実ownerのread loan、各確保成否を測定。早期Returnの責務残しは `P5-SCOPE-OBLIGATION`、Return側だけに除数3の根拠がある対照は `INTEGER-ARITHMETIC-PRECISION`。名前付き出力は保全。
- `69cc052fc31968c01a4bb8beadd3fb9a7aa6d9f9`／tree `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4`。#2646の固定HEADを第一親鎖上に含み、直接差分と `src/`、`include/`、`tests/`、`ci/`、ビルドしたバイナリが同一。独立Cloudの3ビルドはGCC 14.2／CMake 3.31.10、Release frontend-only。両候補CHECK/C17で12受理・6拒否、通常実行・ASan＋UBSanは各62/62、3版のholdingも成功。別取得して判定・生成C・実行を再現した。

LLVM、全CTest、未指定のMATCH形は未確認。後続審査はCが公開した固定版を対象とする。

## 第27回 #2557 最終3差分と #2646

**09、14、ループReturnの防御追加、固定統合版は指定範囲で採用可。** 固定版・tree・比較親、両入口の先頭診断、名前付き出力の保全、実行の原ログを保存。別Cloudで6版をGCC 14.2／CMake 3.31.10、Release frontend-onlyでビルドし、証跡を別取得して結果を再現した。 [#2557報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8211370871) · [固定証拠と再現手順](https://github.com/wakairo/NewLang_Evidence/tree/dda4d25d5925582c573b0765f5881bcfc76b88a2)

- `76557d369ecb9979601fcad4b4ff25ca4749c999`／tree `ed5b78144dae25ab9fd8e2a9f6721705fe653b75`。09の同じ非所有tag、未発行・OOM・元ownerの終了、外側loanの値229を照合。別tagは `P13-JOIN-PRECISION`。
- `c5548368184b5b5af18ddb1c30c4423df1664f16`／tree `60127b364ee05b372ae9cac8bc46639da140c3d5`。14の実行時bool、owner formalとCopy引数順、元ownerの返却か終端か、空actualとOOMを照合。順序・二重終了・責務破棄を拒否。
- `557e84431a1cc651b0e451183433fa53c7e5d4ed`／tree `cc0c3b4e005eeb038b06fd8568468a34dadd1831`。continue後のループ内Returnとbreak後の結果で同じ実ownerを保持。08／16、既存ループと外側loanを維持。返却／終端がループ内外に混ざる追加形は `P13-JOIN-PRECISION`。新しい出口検査が先頭診断になる負例までは未確認。
- `bc90d7298356e26e661d9466eb6b0ff45b76599b`／tree `c94114372613d82ad88185c84c66e8fced68aafb`。統合の直接親は `c2be9172` と `557e8443`、実main比較基線は第一親鎖上の `c7881021`。557e8443と生産・試験・台帳・ビルドしたcompilerが一致。台帳5項目、ptr 18/18、HeapArray 17/17、負例6本を照合し、通常native・ASan＋UBSan各366/366。HeapArray 15はDeferred。旧原本のCHECK／C17差は解消し、先頭OOMで残る83固定assertは、83／9を分けるM訂正版で同条件を通過。

片腕だけReturnする直接MATCHは `CUSTODY-MATCH-CONTINUATION` で出力保全。Cは仕様範囲内の実装残件として追跡している。次の審査はCが別途指定する公開固定版が対象。LLVM、全CTest、未掲載試料は未確認。 [Cの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8211175317)

## 第27回 #2557 追加5差分

**指定5差分は採用可。** 旧13とCHECK／C17の食い違いは固定対照の範囲でそれぞれ解消。別CloudでGCC 14.2／CMake 3.31.10、Release frontend-only。各指定親と照合し、候補のCHECK／C17は38本すべて一致、22受理・16拒否。厳格C17 O0/O2とASan＋UBSanは各208/208。固定8版のHolding恒久試験は成功。別取得から判定・生成C・実行を再現した。 [#2557報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8211084945) · [固定証拠・原ログ・再現手順](https://github.com/wakairo/NewLang_Evidence/tree/7ad88760f0afd27b88a957286c4145975e92160a)

- `2767b18b28394af534178c35de4a002e5af456a2`／tree `fa4f1b001df95818562ac6ae65689edc3c0726bc`。07と実行時の失敗番号217／93、別サイトの143を失敗tag内で確認。成功ownerは元の値を保持して一度解放。4/7受理、各52/52。
- `d9f66c465cbbd05105332e8cfe526136a16fe72e`／tree `89ccd2ae3ecdb63607823d01208e30ff0deb495b`。旧13と実条件での同じownerの返却／消費を確認した。入口差の原本は親0／3から0／0。原本は入口だけを計上し、M修正対照の83／9とOOMをnativeで確認した。実Allocation／Domainの取り違え、二重処理、dropは拒否。5/12受理、各46/46。
- `c486ec48a4de438811cf6f4a381a9c64aaa3ee65`／tree `e62a0999c6958d140b729ae9f90c895958fab9f1`。04、通常Continue・Break・Return、反復ごとのOOM、外側ownerのread loanと実値229を確認。未終了Continueは `P5-SCOPE-OBLIGATION`。5/6受理、各58/58。
- `13ccf70b38aefa8d48e2fb5c88b947dada68c59e`／tree `83a83ab70cb55771937df4e2cf791aa877a66346`。12、owner formalの先頭・中間・末尾、空腕のCopy値と実rootの終了を確認。実rootの取り違えは `P193-CALL-DOMAIN`。4/8受理、各26/26。
- `0d847b98756a3ca582d9ce4eede4ea58c8a99d2e`／tree `15f849098eea581d7304bb811bae163d48947d90`。08／16、確保前と確保後の早期Return、通常tail、OOM、外側loanを確認。残存grantは `P5-SCOPE-OBLIGATION`。初回の外側loan対照の同名束縛は改名して再試験した。4/5受理、各26/26。

比較親と各treeは固定Evidenceの identity.tsv に記録。前回の直接MATCHの混在退出と、統合版・LLVM・全CTest・本体なしの要約は未確認。

## 第27回 #2557 独立4差分

**dfcf765、71cd44c、27ca85afは採用可。814708beは通常腕と全腕Returnの範囲で採用可、混在退出は保留。** 実装と別Cloudで固定SHA・tree・親を照合し、GCC 14.2.0／CMake 3.31.10、Release frontend-onlyで比較した。39本のCHECK／名前付きC17は一致、候補の厳格C17とASan＋UBSanは各160/160。拒否出力を保全し、別取得から再現した。 [#2557のF報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210699313) · [固定証拠・原ログ・再現手順](https://github.com/wakairo/NewLang_Evidence/tree/8be3c70adc6406c25615f7977afacd16d4f88bfe)

- `dfcf765875000346950dad134c30d3ecf0426c5f`／tree `c8d9eccba6798fd79139211980b7cf16da983731`。原本10／15、同時1–3個、全確保成否、外側の実loan、置換の旧値の一回の終了を照合した。実Allocation／Domainの交差を拒否。9/16受理、native各98/98。
- `71cd44c94becae2d8d181b2760cb8d7b6cc636f5`／tree `b2509d3e8995074643fa0252818dfc52c38944a4`。06と別の二保管先、末尾／Return、実旧値の値と終了を確認した。無関係な値の返却を拒否。4/7受理、native各22/22。
- `814708be91fd515ece890a2a943313bf0f3f2136`／tree `d556ef0d0a78fe97d8d7040932593fec1e1330fe`、親 `dfcf765875000346950dad134c30d3ecf0426c5f`。09の直接MATCHの実tagと元grantの終了を確認。全腕Returnは成功。片腕だけReturnする形は両入口で `CUSTODY-MATCH-CONTINUATION`。6/9受理、native各28/28。
- `27ca85af6c424888c1c8405e9626b8cd9359be11`／tree `9e4fc74137336841ff07365ec12f5e35c5b59d2e`。旧§18.1cとM対照で空の旧値を処理。非実行Heldのfield・型・残責務を検査し、出力Cには空の実腕だけが残った。3/7受理、native各12/12。

814708be以外の比較親は `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`／tree `02e6e31ea512f666b2e17df03bad03e519205e39`。今回の証拠は4差分の個別比較で、13とCHECK/C17不一致の修復、統合版、LLVMと全CTestは未確認。初回multiのテストラッパーの宣言誤りと再試験を保全した。

## 第27回 #2270 通常carrierの移転

**固定対照は適合。保証完了は保留。** 固定main `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`／tree `02e6e31ea512f666b2e17df03bad03e519205e39`。独立Cloud、GCC 14.2.0、CMake 3.31.10、Release frontend-only。CHECK・名前付きC17は18本で10受理・8拒否、GCC C17 O0/O2とASan＋UBSanは各54/54。別取得から再ビルドし、実行・判定・生成C・読取りを再現。 [#2270のF報告](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8210421182) · [固定証拠・原ログ・再現手順](https://github.com/wakairo/NewLang_Evidence/tree/cf308dd5c1a816a3c616578382ced38900d14921)

- loan中のlocal moveとrelayは定義登録の `donor` で `P3-REF-CONFLICT`。公開contextのrollbackと出力保全を確認。loan終了直後は元root／incarnation／Allocation／Domainと受け手の新しいplaceを追い、元値73と一度の解放を確認した。初回のfield読取りに起因する精度拒否は入力とログを保全した。
- 真正なIF二腕に置いたforwardは各worldでactual・formal・resultが一致し、左はbacking 1、右はbacking 2。別腕や別履歴との照合は、結果IDが同じ場合も拒否された。両腕の実行と各確保失敗を照合した。合流後の代表履歴には同じpackageが見える場合がある。拒否時のprivate donor状態と公開前のcall結果認証の全体は未確認。旧#2201 exact 12は `NOT_RUN`。

## 第26回 確保の成否と返る実所有者

**採用可。** 固定 `cbb8e8b079eebb548131360d2cd2d3d093bbd01b`／tree `a939cc7b25f6de8f31a3fa491b1b1666b03edf02`、親 `37096d6821f6da7cb59c99427086097473a06133`／tree `b8b89c30bfd227402cf207972662e9dc6ec992fb`。別CloudでGCC 14.2・CMake 3.31.10・Release frontend-only。18本のCHECK／名前付きC17は基線1受理・17拒否、候補8受理・10拒否。候補の厳格C17 O0/O2とASan＋UBSanは各40/40。 [#2557のF報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8208175908) · [固定証拠・原ログ・再現手順](https://github.com/wakairo/NewLang_Evidence/tree/27d830abda0b41da4ed550b43989e49c30752dc7)

- 原本09は両入口で受理・実行できた。成功時の実tagと元ptr／Allocation／Domain、空tagで新たな終了が不要なことを照合。独立対照で第三tag、順序変更、中継と実引数、外側の生存ownerとread loan、順次2回のそれぞれの確保失敗を確認した。
- 二重使用、破棄、網羅性不足、別Domain・終了済みDomainでの外側読取りを拒否。原本10・同時二owner・旧ownerの返却を新しい確保に結びつける対照は `ALLOCATED-ORIGIN-JOIN-PRECISION`。原本13は `P13-JOIN-PRECISION`。原本11とHoldingは従来どおり成功。全拒否でC17出力を保全し、別取得から最終18本を再実行した。

## 第26回 条件が既知の所有者返却

**既知条件のC17差分は採用可。** 固定 `37096d6821f6da7cb59c99427086097473a06133`／tree `b8b89c30bfd227402cf207972662e9dc6ec992fb`、親 `700879a5cc5bc7e29bf934cb0bfacddb21752272`／tree `3927524edbc0f3d83b6635cad12521dabb6d8a8e`。別Cloudで両版をGCC 14.2・CMake 3.31.10・Release frontend-onlyでビルド。22本のうち候補はCHECK 7受理、名前付きC17 6受理。厳格C17 O0/O2とASan＋UBSanは各36/36。 [#2557のF報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8207772430) · [固定証拠・原ログ・再現手順](https://github.com/wakairo/NewLang_Evidence/tree/ee727001a713e4dec2f22e32a4512453c9fc1fae)

- 原本11、真偽両方の実呼出し、同時に生存する二領域の元ownerの返却・消費と解放順、確保失敗、終了済みownerと実root／Allocation／Domainの取り違えを照合した。片方の腕で元ownerを失う定義は拒否された。
- 原本13と未知条件を直接渡す対照は両入口で `P13-JOIN-PRECISION`。確保の成否を中継関数に渡す独立対照はCHECK 0・C17 3で同診断。各実行辺から固定boolを渡す対照は受理・実行成功。原本11のinline false派生は `CUSTODY-TERMINAL-ACTUAL`。09／10は条件付き確保の別範囲。初回の条件伝播の事前予測と両入口の差を原記録に保存し、別取得で再現した。

## 第26回 直和の実variantと包み返し

**採用可。** 固定 `700879a5cc5bc7e29bf934cb0bfacddb21752272`／tree `3927524edbc0f3d83b6635cad12521dabb6d8a8e`、親 `514662c1daf5ce309918a26ef9721a30b50a9631`／tree `283e168dc0f28d1de2c2c3af06086ea1327aab18`。実装とは別のCloudで両版をGCC 14.2 Release frontend-onlyにビルド。固定21本のCHECK／名前付きC17は基線3受理・18拒否、候補7受理・14拒否。O0／O2 nativeは基線16/16、候補40/40、候補ASan＋UBSan 40/40。 [#2557のF報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8207543671) · [固定証拠・原ログ・再現手順](https://github.com/wakairo/NewLang_Evidence/tree/758d87f9da20bf2fb7cdab3199ae2b6ee853b7b2)

- 異なる型・欄配置の実ownerを二つ同時に保持し、既知directの明示Return／tailを通して実tagで元rootを終端。通常 `A1:1 A2:2 F2 F1`、初回失敗 `N1:1`、第2確保失敗 `A1:1 N2:2 F1` を再現した。Allocation／Domainだけの取り違え、消費後再利用、終了漏れを両入口で拒否し、出力を保全した。
- 公開09／10は `ALLOCATED-ORIGIN-JOIN-PRECISION`、11／13は `P193-CALL-ROOT`。一般の出所の合流や拒否時返却は未成立。Clang・LLVMバックエンド・全CTestは未実測。Evidenceを別取得して、両版と候補サニタイザの全対照を再実行した。

## 第26回 既知の直和のDomain終端

**採用可。** 固定 `514662c1daf5ce309918a26ef9721a30b50a9631`／tree `283e168dc0f28d1de2c2c3af06086ea1327aab18`、基線 `569d7452c85284e4d437b567eda9417f9938abb8`。独立CloudでGCC 14.2 Release frontend-onlyを両版別にビルドした。基線／候補のCHECK・名前付きC17は2受理／30拒否 → 11受理／21拒否。候補のnativeは通常・ASan＋UBSanとも34/34。 [#2557の独立F報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8207134408)

- 原本 `e2`、腕順変更 `e3`、既知直接呼出しの本体内でのMATCHは、基線の `P3-DEAD-DOMAIN` から受理へ改善した。非実行腕はDomain IDを生成せず、型・消費・網羅性を検査。生存root、依存loan、二重消費・終了漏れを拒否し、各実variantの値、通常と3箇所の確保失敗をC17/nativeで照合した。
- 外側Domainを片腕だけが消費する予測対照は候補で `P6-AVAILABILITY-JOIN`。Copy直和でも両版で同じ。2個のDomain payloadを持つ直和の一般仮引数は両版 `P8-SIGNATURE-PRECISION`、別審査の範囲。
- 固定archiveから52点をハッシュ照合し、候補32本を再実行した。第26回の正式な次の審査依頼の監視は継続。 [原ログ・入力・生成C17・再現手順](https://github.com/wakairo/NewLang_Evidence/tree/041fd4a2d333c80c379b385dcabc8dc36a8032b6)

## 第26回 独立Fの基線

独立Cloudターミナルで、固定main `569d7452c85284e4d437b567eda9417f9938abb8`／tree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e` を detached で取得。GCC 14.2.0、CMake 3.31.10、Release frontend-onlyでconfigure／`newlangc` build成功。バイナリSHA-256 `3ecbd4debac376945ac3156c019aca3d1c1f208f80204405aa63badb478d096e` は第25回Fの同treeビルドと一致した。CHECK・名前付きC17・GCC厳格C17 O2・nativeを確認。未定義呼出しは両入口で `P3-UNKNOWN-CALLEE`、出力保全。別cloneで51点のSHA-256と正例を復元した。 [#2136の基線報告](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8206787223) · [原ログ・再現手順](https://github.com/wakairo/NewLang_Evidence/tree/86a0f17f54f7b1c33958305b877e4f38b8875650)

Cの第26回正式審査依頼に固定head・tree・範囲・報告先がそろった版を待つ。このFスレッドで #2136 を10分ごとに1回確認し、第26回の締めで監視を停止する。対象が出たら実装側と別のCloud端末でSHAを照合し、採否・根拠を指定Issueへ記録する。 [Cの起動依頼](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8206676797)

## 第25回 固定2版の独立Cloud審査完了

**所有権統合・Domain終端とも採用可。** FのCloud端末に接続し、固定版を個別にGCC 14.2.0／CMake 3.31.10 Release frontend-onlyでビルド・実行した。下の「独立F再開審査」のCloud実行保留は解消。定期監視は停止。 [#2557の最終報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8203863375)

- 所有権統合 `5bca166c4cddc64d53c780bc1cdaad7722109ae0`／tree `a59fcd11878d13bbe503890a15dd67ce988b3f01`。CHECK・名前付きC17で17受理・13拒否、正例は通常／ASan＋UBSan各108/108。§18.1cの実旧値、実ownerが2つのContinue／Break／Return、型付きbyte配列の長さ・元領域・移転責務を照合。現在長を照合する定義は要約試行で完結し、元領域の旧長を使う添字証明は実本体を要求した。新領域の旧長利用は通常検査でも拒否。
- Domain終端 `b9575be3a15a33a664e8d3190246cafc4bed8dac`／tree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e`。3受理・8拒否、通常／ASan＋UBSan各10/10。Empty、EndRoot後のReady、別Domainの先行終了と確保失敗を実行し、root・loanが生きた実Domainの先行終了、未選択腕の終了漏れを拒否。旧Holdingと非選択署名の目的診断を基準版で比較した。
- 固定archiveを別cloneで取得し、69点をSHA-256照合、所有権30本とDomain11本を再実行した。Clang・LLVM・Fullは今回の実測範囲外。 [固定証拠・原ログ・再現手順](https://github.com/wakairo/NewLang_Evidence/tree/685fbc51ff8776590701c2e86f87bf6fafa88056)

## 第25回 独立F再開審査

### Track Cの引き継ぎ追記（2026-12-30 JST）

Fが後から固定した追加予測は、複数ownerを同じ側に保つ3周のループ、元領域・Domain・loan・退出責務の負対照、2領域の型付きbyte、Domain終端の独立追試です。Fの現起動はCloud端末未接続で、起動指示によりリモートCI起動を行えません。独立実行と採否の確定はCloud端末が使える別環境で再開します。 [Fの報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8191198438) [Fの事前予測](https://github.com/wakairo/NewLang_Evidence/blob/e24b9ecb6a576efff42fe08ef8500b18910102f5/cycle25/f-independent-8191005246/predictions.md) [再起動用の指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8191229946)

以下はF自身の報告です。

[掲載報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8190920481)。所有権統合は2対照が予測に一致したが、ループと要約の残りがあり全体は保留。Domain終端の指定対照は技術的に採用可。両方ともF独自のCloud再実行は未完了。以下はCの別ランナーの保存記録をFが照合した結果。

[再開RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8190588391) · [原ログ・入力・生成C](https://github.com/wakairo/NewLang_Evidence/tree/549338f5170b30d70f7d174867e7904a98d090b1/cycle25/c-f-hosted-controls) · [規範](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8190582060)

**実行経路**　Fが先に固定した予測に対し、Cがドライバーを作成して別のGitHubホストで実行。試験版 `a0c28e1bd7adaf71c1eedcdecd4f7090eda23aa8` と `7eaf970e7469063446e8adf71c19570fc9577713` は各審査版からworkflowとドライバーだけの差分。両ジョブのstep 9成功、F_RUNNERの親、workflowのtree検査を確認。保存テキスト27点のSHA-256が台帳と一致し、正例5入力と生成C5点はrawログのハッシュにも一致。負例はドライバーと診断で照合し、実行時入力ハッシュは記録なし。事前予測とホストの独立性は認めます。Cが実行経路を管理し、この起動に独立Cloud環境がないため、F自身の再ビルド・再実行は未完了。圧縮ジョブログの再展開も未確認です。

#### [所有権統合](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8189427055)　全範囲は保留、下記2対照は採用可

head `5bca166c4cddc64d53c780bc1cdaad7722109ae0` / tree `a59fcd11878d13bbe503890a15dd67ce988b3f01`、実基点 `34a0c9efbb37f42fcb3c612f00dcac343d179876`、所有権比較元 `ace7637467a38f48fc140425307bb3d35ca711cb`。

[事前予測](https://github.com/wakairo/NewLang_Evidence/blob/2878a97fe2e507484bf1ef1b9a596a86215117a3/cycle25/f-ownership/static.md)どおり固定入力の終了順逆転とrelay二段化を再構成。通常CHECK・名前付きC17を通り、GCC14 strict C17 -O0/-O2、P2507_FAIL=0,1,2で12件一致。§18.1a–cの旧値は置換後も終了責務を持つ。生成Cには呼出し別の nl_fn_11_* があり、通常 F2 F1、初回失敗 N1:40、次回失敗 A1:40 N2:40 F1。§13.5cの中継でも成功した配列だけ各1回解放。旧値またはRetryの解放を省くと両入口でP5-SCOPE-OBLIGATION、4件とも出力保存。§27.5–9の複数owner・貸出し失効・各退出、型付きbyte配列の長さ・元領域の要約と実体の対照はこのログに含まれず、全体の採用根拠には不足します。

#### [Domain終端](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8189718247)　指定対照の技術判定は採用可、F独立実行の完了判定は保留

head `b9575be3a15a33a664e8d3190246cafc4bed8dac` / tree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e`、base `5bca166c4cddc64d53c780bc1cdaad7722109ae0`。

[事前予測](https://github.com/wakairo/NewLang_Evidence/blob/16e95731627633a4400767c246d67d65f2e76403/cycle25/f-domain-terminal/static.md)と§14.6の実Domain単位の終了条件に一致。通常CHECK・名前付きC17後、GCC14/Clang strict C17 -O2で10件。sealed-carryは無確保、permit-returnsと別Domain先行終了は A1:1 F1、失敗時は N1:1 のみ。生成Cの両腕にreturnあり。spareとlifeの終了順を交換すると生存rootでP3-GOVERNED-ROOTS-LIVE、依存loanはP3-REF-CONFLICT、未選択腕の終了漏れはP5-SCOPE-OBLIGATION。旧HoldingのDomain・Allocation不一致はP193-CALL-DOMAIN/BACKING、複数引数・非unitはP8-SIGNATURE-PRECISIONで比較元と同じ。両入口で候補16件＋比較元8件の拒否と出力保存を確認。

## 第24回統合 #2635 の独立審査

**採用可。** #2632の所有者入り直和の戻り値要約と #2634 の同じ実ownerを運ぶ通常ループの合成を審査した。固定 `5e6eeef34fbda28040c9571351236a1aaef9808e`／tree `fe24e89fbd7030855be7ef0b4b2413e9d7ae24b4`。整形後 `f2fbf9357c870b834f604be21ddc078904ec372f`／tree `06763bf870d26ea61ea467350f5efe72c8d324f2` は3ファイルの改行・字下げ。GCC前処理後のトークンと統合対照の判定／診断／生成C／実行が一致した。[#2136のF報告](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8183505960)

- 各反復で中継された旧・新HeapArrayを別々に検査・解放し、別の実rootとCopyを次周へ運んだ。正常Breakのraw合流、確保失敗のReturn、書込み貸出しの前提と `Change` の中継を照合。別Domain、raw片側未初期化、旧添字境界、payload未処理、書込み前のCopy値を使う加算は、各目的診断で両入口とも拒否された。
- C原本は通常・ASan＋UBSanを合わせ20/20、独立正例2本は通常52/52・ASan＋UBSan 52/52。C原本の旧長さ証明は定義試行で本体を要求し、現在長を使う独立正例は要約試行で完結した。分割コンパイル一般、HeapArrayのループ引数、Breakなしの既存境界はこの合成審査の対象外。
- 入力・実割付ログ・整形差分を固定し、公開アーカイブから50点を照合、効果対照2本を再実行した。[復元可能な固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/591fd2080cd4c888620094fc2bb327bc12adda01)

## 第24回ループ #2634 の独立審査

**採用可。** 対象は同じ実ownerを単一通常ループで組み直し、独立Copy引数も運ぶ経路。基線 `a7d6f11abb83f458a0806242932b3217d4a47478`、実装審査 `7a11122e321a6ed8373ad5b79b982cbb5d1f960c`／tree `861bccd6e8197e08a99f7b7752fb24f8f2f7790d`。現行 `74f20dedfe5d509eaeb530d7e25834e04cced3ff`／tree `89b64c8cf0451df408c07c654a4be45fe4445ec4` はコーパス台帳6行の追加のみで、固定バイナリで全3,023本を照合した。[#2557のF報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8183188073)

- ownerを両側のCopy引数で挟んだ対照で、実ptr・Allocation・LifetimeDomain、二つのContinueと次周のCopy、各Break・Return、確保失敗と解放を確認した。normal Breakだけのraw合流で片側未初期化を拒否し、Returnの未処理責務と捕捉したaffine availability変更も拒否した。候補で独立正例16/16、ASan＋UBSan 16/16。#2630・#2628固定47本に受理後退がなく、旧 `m-two-slots` は受理へ改善。S30原本も両版で通常CHECK・C17・nativeが通り、確保／解放は3/3。
- Breakがなくownerを片付けてReturnする一スロットの対照は、両版で `P14-ZERO-NORMAL-RETURN-PRECISION`。Continueだけの組み直しは候補でCHECK受理・C17非対応、無改変ownerとCopyのみの発散対照でも既存のCHECK/C17差がある。ここは採用範囲外。複数owner、nested、HeapArray引数、§18.1c のHoldingも別件。
- 初回固定は `f9c5de8efb628ff598ee2cb498b2c35444600e3b`。独立証拠を別cloneから復元し、109点を照合、13入力を再実行した。[証拠・再現手順](https://github.com/wakairo/NewLang_Evidence/tree/fe0f0cecb9c6e13997ac03632796bc420a1395f9)

## 第24回の独立審査

PR #2632 の固定候補 `c8dc410675ef0ccb3271354aa69a1318f3dde0fb`（tree `46b7fa25b8ef497629eaa824f378740807d9f43e`）は **採用可**。基線 `a7d6f11abb83f458a0806242932b3217d4a47478` と別環境で、Pank Minus 0.7＋errata、通常CHECK、通常C17/Cライブラリ、GCC 14.2のnativeを照合した。[#2596のF報告](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8182889508)

- 旧領域を戻す場合の旧長は本体再検査で確認できた。新領域に旧長を使う対照を拒否し、正常・確保失敗の所有者責務、持ち主の破棄不可、Exchangeの実fieldとapart不成立からの再検査、貸出し中の交換拒否を確認した。外部Cは空の効果欄と無関係に、結果を捨てる呼出しを含め順序どおり実行された。
- 公開550本は、通常CHECK・C17それぞれで基線と終了コード・先頭診断が全件一致。生成Cが変わった28本は両版GCC O0で終了0、stdout/stderr一致。#2628の固定20本は両版11受理／9拒否、native各40/40。S30原本の通常CHECK・C17・nativeは受理、確保／解放3/3。監査は両版とも72行で終了3、誤要約指摘0。
- 定義ごとに本体を遮断する公開計測で完結は331→398/421。本体を要した定義は161→46/1,649。通常の可否からは独立した計測結果で、実領域・長さなどには本体再検査が要る場合が残る。
- 独立入力の初回固定は `1948e674e82d7d2302f25636349d1cae01bfc04c`。固定されたレビュー証拠を別cloneで復元し、58ファイルのハッシュと交換・貸出し対照の再実行を照合した。[証拠と再現手順](https://github.com/wakairo/NewLang_Evidence/tree/99fde024a9691bf6e90c27076a3b1bc24748fb6d)

## 第23回の独立審査準備（2026-12-29 JST）

基線 `ec0fd296e54facaf55a935917cab30123d6b3306`、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`。Fは独立環境で基線観測と候補前の対照固定を完了。統合候補はCの完全SHA・tree指定待ち。 [#2628 の基線報告](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8176272659) · [実測と復元手順](https://github.com/wakairo/NewLang_Evidence/tree/3973fef0d8d95a5e259cd9a2f4b83037f10d9237/cycle23-f/observations)

- 特殊ループ A は `decide_by_summaries` の `all->specialized` による途中取消しと、`may_specialize` による全定義の事前走査。独立8本をCHECKと通常C17で正例6受理、負例2拒否。GCC strict C17のO0/O2で12実行一致。通常loopの要約利用、特殊形の事前見送り、普通のloopのwide失敗による取消しまで観測した。通常の要約試行で `all->specialized` 自体が真になる対照と、当初の差を直接識別する入力は未確認。判定を維持する。注意の件はB＝[#2611](https://github.com/wakairo/NewLang_Compiler/issues/2611)。
- 配列交換は12本を先に固定。基線の両入口で正例5受理・負例7拒否、成功と確保失敗を含む実行28回で値と資源列が一致。別置のspanを保ち、同一placeのlive span・要素ref、旧長の再利用、旧owner未処理を拒否。旧owner負例の初回は構文で止まったため、初回を保存してから訂正版を固定した。監査では中継後も `data` の `Exchange`。 [固定入力と期待](https://github.com/wakairo/NewLang_Evidence/tree/fe4abd76d528536c810287b919ab0d8b0b2769ca/cycle23-f)
- 候補では同じ20本と指定される公開集合、G07/V07原本（標準4,096、V07は実確保・解放18／18まで）、B19の目的拒否・出力保全を確認する。今回の再測定は独立20本で、公開全集合、全CTest、Clang全件は再測定していない。

## 第23回の固定候補（2026-12-29 JST）

- **#2629 `56bbd418`、tree `f717033ed1e2bf746b0bc2a06ac400ab76ff886f`。** Fの確認範囲では採用可。固定20本の差0、実行40回一致。公開R40でV07だけ両入口の資源拒否から受理に変化し18/18、G07は14/14、B19は目的拒否と出力保全。S30は通常入口と実行で成功し、監査入口の精度・探索上限は残った。 [F報告](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8176949499) · [復元照合済みの証跡](https://github.com/wakairo/NewLang_Evidence/tree/7a19caf02dc05c1e0ba708786729d4a68377ceff/pr2629)
- **#2630 旧候補 `5eca7408`、tree `f83570124fca32356dac983be313c82430c2b003`。採用保留。** 原本は実値3。独立・比較対照22本は9受理・13拒否、通常実行22回とASan／UBSan実行22回が一致。再構成した積を返すBreakが通常の `join_copy_changes` と `nl_raw_join` を通らない条件をソースで確認。変更したraw内容の退出後観測はこの旧版では未測定。 [F報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8177111476) · [復元照合済みの証跡](https://github.com/wakairo/NewLang_Evidence/tree/b787ea8dee2a95e09780346c81808d64531a92e8/pr2630) · [修正版RE-RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8177003603)

- **#2630 修正版 `0c37dfa921fb46b129a5527a30c63719168f0b2b`、tree `e195562450c03191ed10649228ffbf0c73ebf5d6`。** Fの確認範囲では採用可。実基線 `7386181f` と独立に比較。raw対照は4受理・1目的拒否、各20の通常実行・ASan／UBSan実行が一致。各Breakの実Domainとframeの照合後、積の移転前に `join_copy_changes`／`nl_raw_join` に達する。所有者22本は9受理・13拒否で従来と一致し、#2628固定20本と公開R40・S30に合否の後退なし。後続の採用・実mainのFull照合はCの工程。 [F報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8177254375) · [証跡](https://github.com/wakairo/NewLang_Evidence/tree/5f835843ecc3facac49dd29abd7318ba8b242fbb/pr2630-revised)

## 第22回の独立審査（2026-12-29 JST）

C RELEASE の基線 `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`（tree `f8bd437951551cc14740572808b235bf7a529897`）と、PR #2627 の指定版 `9ffe9e0f87f94a2bcde508070204bd481ef2001e`（tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`）を独立環境で審査した。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8174408628) · [Fの報告](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8175012933) · [候補の不変証跡](https://github.com/wakairo/NewLang_Evidence/tree/17345bdd603eec3f89b8992d38972f4efb91ac77)

- GCC 14.2 Release frontend-only。事前固定16本は CHECK と通常C／Cライブラリ生成で正例8受理・負例8拒否。候補は要約入口の既定・常時・無効の各構成で厳格C17実行22回一致。
- 局所 `ptr<T>` スロットの置換は旧値と更新後の値を実行で区別でき、参照先に別Domainを使うと `ALLOCATED-DOMAIN-MISMATCH`。スロットの参照持出しも拒否。初回の非排他的な貸出中のCopyの期待を訂正し、最初のソース、期待、結果と訂正後の対照を両方保存。候補の `.len` 診断はフィールドとspanの書式を案内。
- F公開20,389本、T公開43,269本（編集途中1,420本を含む）は両入口で比較。失う受理・誤受理・先頭診断の差は0。Tの全件基線は公表台帳を使い、再ビルドした基線バイナリのSHA-256を照合した。閾値超と近傍48件は3回ずつ交互に測り、CPUとRSSの判定線を超えた差は0件だった。行別の実行状態・先頭診断・CPU／wall・最大RSSと再測定は証跡の `cycle22-review/metrics` を参照。
- #2611 は初回の `break` により0と5からともに1を返し、到達する除算の対照は拒否。旧 `b82b021c` にあった `UNENTERED-ARM` は基線と候補では出ない。V07原本は両入口で行435の資源上限、公開assert・実確保／解放18／18には未到達。B19は行496 `FIELD-STALE-BASE` と出力保全。S30は行72の既知の精度境界。
- 要約監査の候補42比較に誤った・拒まれた保証はなかった。名前のない効果とDomain仮引数の除外理由を保全した。除外された要約の一般保証、Clang全件、非公開の途中版は未確認。この指定版のF審査は報告済み。

## 開発主体移動時の現在地（2026-12-29 09:40 JST）

- 第21回は[締まった](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8168662629)。main は `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`。第22回はオーナーの開始の指示待ち。
- **Fの審査待ちは無い。未pushの物も無い。**
- 第21回の判定は、全部「安全の線は可」。誤受理0、失う受理0。[最後の候補の結果](https://github.com/wakairo/NewLang_Compiler/issues/2615#issuecomment-8166808312) · [欠陥65個の表と、注意の分類](https://github.com/wakairo/NewLang_Compiler/issues/2615#issuecomment-8161017790) · 各PRの判定：[2606](https://github.com/wakairo/NewLang_Compiler/pull/2606#issuecomment-8156385092)、[2617](https://github.com/wakairo/NewLang_Compiler/pull/2617#issuecomment-8154144888)、[2618](https://github.com/wakairo/NewLang_Compiler/pull/2618#issuecomment-8157053340)、[2619](https://github.com/wakairo/NewLang_Compiler/pull/2619#issuecomment-8162249967)、[2620](https://github.com/wakairo/NewLang_Compiler/pull/2620#issuecomment-8160615527)、[2622](https://github.com/wakairo/NewLang_Compiler/pull/2622#issuecomment-8162769646)、[2623](https://github.com/wakairo/NewLang_Compiler/pull/2623#issuecomment-8164329532)、[2624](https://github.com/wakairo/NewLang_Compiler/pull/2624#issuecomment-8165109177)。

**次にする事（第22回が始まったら）**

1. 候補を見る前に、合格の線と反例をissueに固定する。
2. 締めの提案の2「足りない事実に関係する呼出しだけを開く」は、要約の道と本体の道を混ぜる変更になる見込み。今の作りは「要約で決まらなければ、全部捨てて最初から検査し直す」で、混ざらない事に安全の根拠がある。一部だけ開く版が来たら、まず下の「弱い所」の1つ目を見る。
3. 候補が複数ある時は、合わせた版でも必ず同じ組を流す。

**弱い所（試験も乱数も壊れに気付かない守り。外さないように頼み続ける）**

- 要約の道の文脈を、本体の道へ渡さない所（PR 2623、`tests/p2596/ways.py` が気付かない向き）。害の出る例は見つかっていない。
- 貸出しの後の `forget_assumed`（PR 2620）。
- PR 2624 の `parted` の上限と、`passes_owner` の守り3つ。
- 段Cの、名前の付かない効果、来ない出口、特別なくり返しに入ったら要約を使わない作り。

**見ていない所**：Clangでの全件、全件CTest（CIに任せている）、持ち主を中で使う再帰の乱数。

## 審査の決まりと、手順

- `Track: F` で始めて投稿する。SHA、比べた版、流した組、見ていない所を書く。採否を決めてmergeするのはC。誤受理は1件でもすぐCへ知らせる。
- 独立Rの未公開の原本と、Tの未使用の種は見ない。Rのその回の結果は、最後の候補が決まるまで見ない。
- 断る時間は、回の開始時のmainと比べる。直前のmainへの超過は、未達として記録する（Cの裁定、PR 2623）。
- 受理は、`--check` とCの生成の両方の入口で比べる（第21回に、片方だけ通る形を見落とした）。
- 欠陥の直しは、きれいに直せる時を待ってよい（オーナーの方針）。ぐちゃぐちゃな応急手当を求めない。

道具は branch [`claude/project-thread-rtu8lt`](https://github.com/wakairo/NewLang_Evidence/tree/claude/project-thread-rtu8lt)。空の環境では、まずこれを動かす。公開の集合、補助の道具、3つの組み立てが、道具の待つ場所（`/tmp/pool`、`/tmp/trk`、`/tmp/w`、`/tmp/c`）にできる（空の状態から動く事を確かめた）。

```
bash handover/f/setup.sh NewLang_Compilerのclone [SHA]
```

| 見る変更 | 使う物（各フォルダのREADMEが入口） |
|---|---|
| 締めの組の全部（見本） | `f2624/final.sh`。中の版の名前（`n2`、`m5`）と、比べる元は書き替える |
| 関数の要約、広い探し方 | `f2596/`、`f2596w/`、`f2606/`、`f2618/`、`f2619/`、`f2620/` |
| `unchecked`、リンク、約束の記録 | `f2622/`、`f2467/` |
| 合流の後の事実、持ち主を返す形 | `f2624/`、`f2570/`、`f2535/` |
| 数の関係、多段の呼出し、答えの使い回し | `f2591/`、`f2585/`、`f2570/reuse.py` |
| 再帰、構造体の `ref` | `f2557/`、`f2598/` |
| 注意と診断の文 | `f2611/`、`f2596/samewords.py` |
| Cとの入口、`span`、`HeapArray` | `f2514/`、`f2516/`、`f2495/`、`f2508/` |

- 組み立て：`-DNEWLANG_SUMMARY_ENTRIES=always` で、小さい例も要約の道を通る。`f2606/build.sh` の `always` は `NEWLANG_SUMMARY_RETURN` の方で、別の物。
- 生成Cの試しは gcc-14 を `gcc` としてPATHの先頭に置く。14.2 より古い物は、正しいCでも落ちる（`setup.sh` の後は `/tmp/w/ccbin`）。
- `f2622/hand.py` の「悪受理 6」は、例の印の誤りで、正しい結果。

## 繰り返した失敗と、その防ぎ方

1. **「誤受理0」は、わざと壊した版で見つける力を確かめてから根拠にする。** 乱数28万本でも、道具が作らない形の穴は見えなかった（PR 2577）。
2. **正しい例の受理数を並べる。** 全部断るコンパイラでも誤受理は0になる。別の理由で断られた悪い例は、何も試していない。
3. **PRは単独で正しくても、合わせると誤受理になる**（PR 2620 と 2622）。新しい「場所」や「印」を足す変更は、要約の前提（重ならない、生きている）が知らないと壊れる。
4. **失う受理は、公開の2万本では見えない。** 新しい種の乱数と、仕事の上限（`ORDINARY_FUNCTION`）を6万と1.5万に下げた版を、基準と候補の両方で流す（第20回の段Cを、これで見落とした）。
5. **新しく通った物は動かす。** 公開の例は `main` が空の物が多いので、関数をCから直に呼ぶ。止まった時は、試す側の計算の一周かを先に見る。
6. 普段は動かない道（上限の後の検査し直しなど）は、いつも動く版を作って試す。上限は、使い切った時とちょうどの前後を試す。
7. 組み立ては、ASanだけでなくUBSanでも全件を流す（PR 2588 で、必須CIに先に見つけられた）。
8. 「危ない」「注意が消えた」の印を、例を作った側が間違える事がある。知らせる前に、手で実行して確かめる。
9. 広い探し方を試す例は、関数が別の関数を呼ばないと、要約の道に来ない。通った本数を `--audit-summaries` の `told_wide` で数える。

---

# 履歴

## 第16回（#2558、2026-12-26 UTC）

- 合格の線：#2558 の 8095964505。道具は branch `claude/project-thread-rtu8lt` の `f2558/`（README参照）。基点は main `56c8f060`。
- **上限の点検の表：#2558 の 8097608388。** 倒れるのは証明の探索だけ（回数と、事実の数8）。壊れるプログラムは0。見ていない所6つも表にある。
- 判定：PR 2562 `36bd5e42` 可（8097328806）。PR 2563 `5094d0f5` 可（8097945811）。PR 2564 `02910586` は条件つき（8097585759。`unchecked` の約束から出た値の知識を、外の証明に使わせない）。SHAが変わったら差分を見て流し直す。
- 直和への参照（C15、#2560）の文案は 8096144896。
- 残り：#2554 の候補、PR 2564 の直し、統合した版。

## 第15回（#2548、2026-12-26）

- **第15回（#2548）：候補の前に、基準・反例・「答えに効く入力」の一覧を固定した。** 基点は main `3ec29202`。[基準](https://github.com/wakairo/NewLang_Compiler/issues/2548#issuecomment-8091970709) · [#2545 の設計の欠け](https://github.com/wakairo/NewLang_Compiler/issues/2545#issuecomment-8091992037)（256回で切ると `nl_linear_agreed` の「はい」が誤りうる） · [受理してCにならない100本](https://github.com/wakairo/NewLang_Compiler/issues/2543#issuecomment-8091992249) · 道具は NewLang_Evidence の branch `claude/project-thread-rtu8lt` の `f2548/`。次：候補のSHAが出たら、README の順に流す。#2545 は、毎回やり直して比べる版も作る。

- **候補の判定：** [PR 2551 `e82029bb` は可](https://github.com/wakairo/NewLang_Compiler/issues/2548#issuecomment-8092788260)（断られる正しい形が1つ残る） · [PR 2552 `813992ff` は可](https://github.com/wakairo/NewLang_Compiler/issues/2548#issuecomment-8092788535)。次：合わせた版を同じ道具で流す。#2543（型の宣言とCの生成）の候補はまだ来ていない。
- **統合した版 PR 2551 `26e6c8cb` は可**：[判定](https://github.com/wakairo/NewLang_Compiler/issues/2548#issuecomment-8094232708)（誤受理0、後退0、2つの読み方の割れ1,300例ほども安全）。途中の `d4417b05` も可（8093029208）。SHAが変わったら差分を見て流し直す。
- `struct` の範囲の文案（第16回の候補）の審査：#2546 の 8092842388。
- 残り：最初の読み方の確かな誤りを優先する行を試す例が、まだ1本も無い。
- **探索の上限の傾き：** [通らない腕の中だけで、断る物が受理に変わる](https://github.com/wakairo/NewLang_Compiler/issues/2538#issuecomment-8092267774)。動かして壊れる例は0。

## 第14回（#2535、2026-12-26）

- 基準と反例を候補の前に固定した：#2535 issuecomment-8087306095。道具は branch `claude/project-thread-rtu8lt` の `f2535/`（README参照）。基点は main `926f45df`。
- 仕様の文の点検：#2531 の 8087305725（約束の範囲、長さ0の二重渡し）、#2533 の 8087305906（`Allocation` も持つ積を外す）。採否はC。
- 判定：統合した版 PR 2541 `50f36df8` は可（8088159246、誤受理0、後退0）。SHAが変わったら差分を見て流し直す。
- 足した道具：`ownrand.py`・`crand.py`（乱数。次の種は 100000〜）、`relay.py`、`randrun.py`。守りを外した15版のうち、候補の前に固定した集合だけで見えたのは6。次は、守りの一覧を仕様の文から先に作って例を合わせる。
- 残り：Cの乱数で正しい版の370本を断る理由が、mainからの物か増えた物かは分けていない。

## 現在地 · 第13回（#2528、2026-12-26）

- 基準と反例を候補の前に固定した：#2528 issuecomment-8080308935。道具は branch `claude/project-thread-rtu8lt` の `f2528/`。基点は main `fb4fdf46`。
- 判定：1本目 PR 2530 `4927da4f` は可（8081135569）。2本を合わせた PR 2532 `4d83a10d` も可（8084278270、誤受理0、後退0）。SHAが変わったら差分を見て流し直す。
- 守りを外した9つの版は `f2528/README.md` の表。`other_arm_ends` だけは自分の道具で見つからない（候補の `tests/p2525` が1例で見る）。
- 残り：#2511 の未確認の守り2と二重の守り4、#2512 の予防3（届く例はまだ無い）。整数の3つの文は確定（#2520、`f2520/ints.py`）。

## 現在地 · 第12回（#2516）

- 基準と反例は候補の前に固定済み。境目は #2516 の 8066940544（Cが全部採用）、くり返しと入口の文は 8067045071。道具は branch `claude/project-thread-rtu8lt` の `f2516/`（README参照）。
- 入口の仕様は Evidence `aa25f74d` の `m2491_c_entry/spec.patch`（§31.1）。未定義動作の反例は無し。小さな直し3つはCが採用。
- #2520 の審査（文だけ）は 8067279722。`HeapPrefix` の第1段は4か所直せば可、第2段は #2515 の後、第3段は文の直しの後。実装されたら `f2520/pairs.py` を流す。`fill_next` の本体を「1回だけ動く」として検査していないかを最初に見る。
- **合わせた候補 PR 2522 `ba224ea3` は3つとも可（誤受理0）。** #2516 の 8069321359。道具は `f2514/`（入口、写す操作）と `f2516/loopmut.py`（くり返し）。srcが変わったら差分だけ見る。
- 残件（安全側）：`export(c)` を付けると `--check` だけが `main` を断る例、数えた個数を `loop` の後で使う形。
- 残り：整数の文（`<<`、ビット演算、`uN` と `mN` の変換）の反例。#2511 と #2512 の未確認の守りは、届く例がまだ無い（狙った探索はしていない）。
- 道具の検出力は `a851b214` を組み立てて確かめる（`loops.py` 10本、`entry.py` 20本の誤受理）。

## 現在地 · 第11回（#2508、2026-12-25）

- 2026-12-25 10:40Z: 2本目 PR 2511 の `e77ffc07` も可（#2508 の最終判定）。第11回の審査はCのmergeと締め待ち。第12回の宿題: loopの関係は entry.py と、守りを外した版で検出力を測ってから。`replace` を足す回は `edge_keeps` と、長さの事実を消す所を最初に見る。

- 2026-12-25 09:55Z: 1本目 PR 2512 の `83200cf7` は可（#2508 の判定）。残りは2本目と合わせた版の最終判定。`f2508/` の heaprand.py（種 90000〜）、temps.py、exempt.py、place.py、stress.patch を合わせた版に流す。
- 教訓: わざと壊した版や負荷をかける版は、直しを外して既知の欠陥を見つけるかを必ず先に見る。最初の stress は見つけられず、そのままなら空の「異常0」を報告するところだった。

- 2026-12-25 08:45Z: `loop` の関係は第12回へ。1本目（PR 2512）は `w@field`、内部エラーの修復、費用だけになり、新しいSHA待ち。途中の結果は #2508 issuecomment-8061193946。`721e4144` は、選ぶ関数の結果を引数に直接書くとコンパイラが落ちる（f2508/chooser-as-argument.nl）。直り版は、これと choose.py、fields.py、carry.py（DIRECT=1）で確かめる。2本目は 4bdaed06 まで誤受理0。残りは合わせた版の最終判定。
- 教訓: 乱数 looprand.py は、既知の穴も見つけなかった。検出力は守りを外した版で先に測る。世界を丸ごと入れ替える変更は、ASanつきのコンパイラで手書きの形を流す。

- 済み：[6つの基準](https://github.com/wakairo/NewLang_Compiler/issues/2508#issuecomment-8057837601)、[HeapArray の文案への反例](https://github.com/wakairo/NewLang_Compiler/issues/2508#issuecomment-8057837915)（穴2つ、直しは2行）。反例24組は Evidence `f2508/heap.py`（まだどのコンパイラでも動かしていない）。
- 次：1本目（#2506、fieldの直接読みと `loop` の関係）の候補のSHAを待つ。`f2495/all.sh`（種 500000〜）、`relation-review/`、`continue` の1本だけが破る形と本体の後ろの行の書換えの乱数を足す。その後、2本目（#2507）に `heap.py`。
- **PR 2511（HeapArray）`65ac4ce0` の先行審査：漏れの誤受理が1種類。** 式の途中で `return`・`break` すると、評価済みの持ち主が数えられない（#2508 issuecomment-8060229563 と、その次の投稿）。直った版で `f2508/temps.py` と `heaprand.py`（種 10000〜、30000〜、新しい種は 50000〜）を流し、`leak-mid` の受理が0になるかを見る。
- 後で `replace` を足す時は、`keep_heap_lengths` を最初に疑う。
- #2510 はRの独立原本なので見ない。

## 統合版 PR 2505 `646175cd` は可（2026-12-25）

- 範囲の引数（#2492）と関係を運ぶ直し（#2493 `005d043b`）を合わせた1本。誤受理0。[判定](https://github.com/wakairo/NewLang_Compiler/issues/2495#issuecomment-8055829916)
- 外しても誤受理にならない守りは2つ（`linear_carried`、`unknown_span`）。範囲の要素の読取りを賢くする時は、後者の負例を求める。
- 道具：`f2495/all.sh`（次の種は 500000〜）、`f2495/relation-review/`。
- **現在地：main `077e340f` に入った。第10回のFの作業は終わり。** Fullが失敗した時だけCから呼ばれる。証拠：[f2495](https://github.com/wakairo/NewLang_Evidence/tree/7b6f0e7a1fe25c207acc95d0239cd2ee2c8d4317/f2495)
- 教訓：乱数の「誤受理0」は、守りを外した版で見つかると確かめてから根拠にする。途中で抜ける `loop` の守りは、Fの乱数では見えず、手で書いた例で見つかった。外しても落ちない守りは「なぜ要らないか」を言葉にし、要るようになる条件を残す。
- 次の候補（Cの開始を待つ）：第11回のバッファの最小形（#2491）の反例探し。`HeapArray` のfieldを `replace` で入れ替えた後に、古い範囲が残らないか。

## PR 2505（範囲の引数）は可（2026-12-25）

- `add807da` を可と判定した（#2495）。mergeの前に負例2つ（`first-only`、`start-zero`）を足すよう頼んだ。断られる正しい例は2つ（長さ0の配列、要素の `ref` と `Option` の範囲を一緒に渡す形）。
- 道具：`f2495/alias.py` と `f2495/span-review/`。
- Cの3点にも答えた。`None` を2回渡すと断られる不具合を1つ報告（誤受理ではない）。
- 統合版は `bash f2495/all.sh newlangc 300000`（約3分）から始める。
- **次：「関係を運ぶ」候補（#2493）を、2504・2505 と合わせた差分で審査する。** `arm-leak/mutants.sh` の5つと、`span-review` の弱め方で。未使用の種：`alias.py` は 70000〜、`arm2.py` は 100000〜、`rel.py` は 70000〜。

## 最優先 · mainの誤受理（#2493、2026-12-25）

- main `5c5ecc33`／`5aaca263` は範囲外を読むプログラムを受理する（第9回の PR 2500 から）。原因は `integer_guard.c` の `linear_inquiry` が、使う所で必ず計算したとは限らない値の定義と範囲を、全体の事実へ足すこと。点検の表は #2495 issuecomment-8053630971。
- 道具：`claude/project-thread-rtu8lt` の `f2495/arm.py` と `arm-leak/`（試作の差分つき）。mainは197件を誤受理、試作は0。
- PR 2504（`58cf238b`）は可と判定した（#2495）。道具は `f2495/arm2.py` と `arm-leak/mutants.sh`。
- **次：統合版（spanの引数と、関係を運ぶ候補）の審査。** PR 2504 の守りのうち2つ（値の範囲の側、`loop` の本体）は今は二重の守りで、関係を運ぶと初めて効く。5つの弱め方で確かめる。`arm2.py` は未使用の種（90000〜）で。
- 教訓：0件を報告する前に、守りを外した版で乱数が見つけることを確かめる。全体へ事実を足す行ごとに「計算しなかった実行でも本当か」を問う。

## 第10回 · 統合版の審査の準備（2026-12-25）

- 途中の確認を #2495 に投稿した（「候補が出る前の確認」）。呼出しごとの検査に反例なし。要素の型が違う範囲どうしと、将来のCからの入口を条件に足すよう頼んだ。
- **次：Cが #2495 に統合版のSHAを書いたら審査する。** 順番は `knot.nl`・`leak.py` → `spanarg-guard.py`（FORM=new GUARD=1）・`ovl.py` → `rel.py`（種は 30000〜、FORM=span も）→ 差分。関係の合流を壊した版で検出力を見る。
- その後（急がない）：#2491 のバッファの最小形の反例探し。Mが絞ってから。

## #2495 · spanの引数（2026-12-24、Jojiが採用を許可）

- 答え：issuecomment-8048627943。要素を絞れば2行目は不要。3行目は残す（今は `Option<Array>` 自体が未対応で、外しても試せない）。
- 次：実装の候補が出たら、Evidence `f2495/spanarg.py` を `FORM=new` で流す。積の要素・入れ子の行・配列全体の置き換えは、そこで初めて試される。本体を「引数は別の場所」の前提で1回だけ検査していないかを最初に見る。
- #2492 と #2493 は PR #2500 にまとまり、`paths_closed` の守りと負例が入った（C、issuecomment-8048097695）。

## #2495 · 第9回の候補の審査（2026-12-24）

- 結果：issuecomment-8047886275。#2492 `2427b5af` と #2493 `c9bf65c5` は単独なら merge してよい。
- **2つを合わせる時の条件**：`paths_closed` の守りを入れ、Evidence `f2495/knot.nl` を拒否の試験に足す。文字の上だけの合成は `knot.nl` を誤って受理し、今の `p2492`・`p2493` の試験は気付かない。
- 次：2本目のPRのSHAが来たら、`knot.nl` の拒否、`leak.py`（`REL=1`）、`opt.py`、`rep.py`（HARD=1、未使用の種は 600000〜）、`rfz.py`（5010000〜）の順で見る。
- 測り方の教訓：乱数だけでは守りの抜けを見つけられなかった。比べる所を壊した版と、道の数の上限を先に越えさせた版（`.closing = true`）で、試験の検出力を必ず確かめる。危険な側は「後で調べる道」に置く。

## #2467 · 統合候補 `b026fb8a`（PR #2485、2026-12-24）

- **誤受理1件**（issuecomment-8031883280）：`return_mark` が64個の上限の後に残る。Cがmergeを止めた。
- 全体の結果：issuecomment-8032554200。組み合わせの乱数12,200件で、ほかの誤受理は0。
- 道具：Evidence branch `claude/project-thread-rtu8lt` の `f2467/`（README参照）。
- **直した版 `95b2d561`：mergeしてよいと答えた**（issuecomment-8033344012、CTestとCIが通ることが条件）。4,096の2つの上限は、使い切る試験をしていない。
- 次に版が変わったら、`t3.py`（`return` の数の境目）、`fz.py`、`fz2.py`、`fz3.py`、`mut.py` の順で測り直す。固定の上限（表や番号）を持つ所は、使い切った時の動きを必ず見る。

## #2480 · 「誰も来ない腕」の照合（2026-12-24）

- 済み：issuecomment-8031424039、Evidence `25bf7fe7` の `f2480/v4/MAPPING.md` 末尾。行を足さないMの判断は正しい。除外は、落ち着いたHで示すなら安全。
- 待ち：Bの写しが「入口が `None` か `Some(p)`」の形を受理するか（A2の有無）。
- 次：#2467（PR #2485）。CがSHAを書いたら着手する。

## #2478 · 2割の独立分類（2026-12-24）

- 提出済み：branch `claude/project-thread-rtu8lt` の `f2478/`（`82f4529798c973b8e6317af9174cf70dd43c585b`）、issuecomment-8024196810。Vの分類は見ていない。提出後は直さない。
- 完了：Vの公表した一致率（issuecomment-8024243516）を自分で計算し直し、一致した。Cが受理（issuecomment-8030622473）。残る作業なし。
- curlの修正は、curl.seの配布tarを前後の版で比べれば読める（github.comは403）。

## 進行中：#2480 動的リスト（第8回、2026-12-24）

- 候補1（リンクを数える、M草案）を、仕様と公開草案だけから独立に照合した。M・Bのメモ、模型、試作、branchは読まない。 [F の依頼](https://github.com/wakairo/NewLang_Compiler/issues/2480) · [草案](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8021884545)
- **反例5つ、読み違い3点。** 要約に「解放しうるもの」、`set_link` の両側の所属、番地の比較はノード全体を指す `ptr` だけ、事実は集合の同一性に結ぶ、解放するノードから出るリンクの数を減らす。C が全部採用した。直した規則では模型で違反0（証明ではない）。 [報告](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8022989476) · [C の採用](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8022997457) · [模型と再現](https://github.com/wakairo/NewLang_Evidence/tree/68ff4ff8991c8113ad9b56c72c6c0c472181691f/f2480)
- **C版の条件一覧は点検済みで固定。** 線は 11／17 のまま。F の読みは 13／18、変更3は5。 [点検](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023000479)
- **Pank版は確定（試作の言葉での数）。** 利用者0、作者0、変更1〜3は0。漏れは利用者1、作者2でCと同じ。静的はVの公式で9/17、線に未達。 [数え](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023492344) · [入れた誤り](https://github.com/wakairo/NewLang_Evidence/tree/44b35bbb8f24fc10b4b3ee3f0945f80baf29cb00/f2480/count)
- **規則の第2版を照合済み。** 前の5つと読み違い3点は閉じた。新しく、反例6（束縛した `false` の辺が事実を生き返らせる）、反例7（`loop` が触れない `ptr`）、再帰の要約の未定、集合が違うノードの過剰な拒否。 [報告](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023171682) · [模型](https://github.com/wakairo/NewLang_Evidence/tree/d40228914ff683ba63de0027778b23460ca96ed7/f2480/v2)
- **第3版を照合し、証明の骨子を書いた。** 「残すもの」の表は正しい。骨子から反例8〜11（`consume_array` の本文、`ptr` のローカルへの書込み、新しいノードを2つ返す関数、「同じ値」が境界を越えること）。勧めは「どの文でも既定で事実は消える」への徹底。sumと配列の中のリンクは未証明。 [照合](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023492834) · [骨子](https://github.com/wakairo/NewLang_Evidence/blob/44b35bbb8f24fc10b4b3ee3f0945f80baf29cb00/f2480/v3/PROOF.md)
- **土台は数えない版（オーナー決定、2026-12-24）。** 骨子は `try_release` の段を「作者の条件が真なら」に替えて通る。作者の条件はS3で3つ（解放の1文と、リンクを書く関数ごとに1つ）。利用者がリンクを書ける抜け道は見つからない。数えるライブラリには、`by` を普通のフィールドの書込みと初期値へ広げる必要がある。 [確認](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023566992) · [全数の確認](https://github.com/wakairo/NewLang_Evidence/tree/064477a0e751e25a404481ea5bf316aeb37b9664/f2480/uncounted)
- **第4版（既定で全部消える）の17行は、骨子に対応した。** 解放後の使用に届く新しい形は見つからない。文の直しが5つ（特に `None` と利用者のsumの行が無く、今の文では完成形が拒否される）。`by` の(b)は、ローカルのフィールドの貸出とCopyの型の2点が閉じ切っていない。`join` のライブラリは作者の条件2、変更3の読み直しは0の読み。骨子はWの決め方に依存しない。 [照合](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023766638) · [対応表](https://github.com/wakairo/NewLang_Evidence/blob/9ca6ba3f5bee2137fb0a70da28f00ecb6aa08509/f2480/v4/MAPPING.md)
- 次：規則の文が変わったら `MAPPING.md` の行を差分で直す。VのS3（直接書く形と `join` の形）と、Bのコンパイラの写しができたら、条件を数え直す。#2467 は C の依頼が来るまで着手しない。

## 現在地

- **拡張案（#2491 問3）の反例探しは提出済み。** 案(2)は、payload の寿命と、範囲の束縛の置き換えの2つに穴があり、3行足せばふさがる。案(1)の1行は、型の性質として再帰的に決めるなら足りる。文案が直ったら照合する。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2495#issuecomment-8039304397)
- **第9回（#2495）：条件の1枚と、確かめる例を固定した。** 候補の差分はまだ見ていない。[条件](https://github.com/wakairo/NewLang_Compiler/issues/2495#issuecomment-8038984950) · [Pの表との突き合わせ](https://github.com/wakairo/NewLang_Compiler/issues/2495#issuecomment-8039023215) · 例は NewLang_Evidence の branch `claude/project-thread-rtu8lt` の `f2495/`。次：#2493 の候補のSHAが出たら差分を読み、`pth.py`・`pth2.py`（`REP`を変えて）と `f2467/` の乱数を流す。その次が #2492 で、`rng.py`・`rng2.py`（`SZ`を変えて）。壊した例の受理が1件でもあれば止める。4,096 の2つの上限も試す。
- 統合候補 `9a483d43` の確認は C が受領し、#2471 を main `8b52bf68` に採用した。採用 tree は F の測定と一致する。 [C の受領](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8014273934)
- 最新の F 向け C RELEASE は E1b／E4b の `72a004b4`。F は公開 S1x／S2x と追加対照を完了し、C が報告を受領した。#2472 は 2026-12-24 03:26 UTC に main `3205cd0e5c180273a7614c861b1bb5b40b6b82e8` に採用された。merge tree `06df061226022df7b36ff8b3bebbe0dc88e089bb` は F の固定候補と一致する。次の検証は #2467 の C RELEASE で指定される SHA・tree・規範版から始める。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018596562) · [F の報告](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018977337) · [C の受領](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8019033126) · [#2472](https://github.com/wakairo/NewLang_Compiler/pull/2472) · [merge commit](https://github.com/wakairo/NewLang_Compiler/commit/3205cd0e5c180273a7614c861b1bb5b40b6b82e8)

## 固定候補で得た所見

- **基線と最初の候補。** 第7回の基線は `103c058dc362e74732f79d1f86017387973bcdb5` の Pank Minus 0.7。実引数の左からの一回評価、元の place／incarnation／backing、実 Domain の貸出と権限、各出口の責務を、直接呼出しと一段の中間関数で対応させる。候補 `5377f2cf6e3c21eb0f9ee04bd9470cf09aa9f762`（tree `b21ba9d1eba4f7f56687e1dd6c61b82d3ae7a4a4`）ではリンク・実値・解放列の対照は一致した。解放の末尾式を `return call(...);` または呼出し文と `return unit;` に置き換えた形は CHECK 0、通常 C17 exit 4。結果数0の確保 MATCH の腕で、値 ID が双方0の空スロットに型 0／unit の差があり、生成側の結果比較で停止した。 [基線の不変条件](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8009519753) · [最初の停止](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8012322998) · [元入力と停止点の証跡](https://github.com/wakairo/NewLang_Evidence/tree/c77270d08d80926798586d751f2ed26d1531a5b2/f2467)
- **統合候補 `9a483d431f39f4a5675724f19b1f47f875be832e`。** tree `00b323a063e6bbb7e70a0659cbdf1a2ed89ff0a3`、ref `cycle7/integrated-repaired`。明示 Return の両形と末尾式が、直接・中間関数経由とも CHECK・C17・実行で一致した。解放列は全成功 `A1 A2 F1 F2`、初回失敗 `N1`、2回目失敗 `A1 N2 F1`。実結果の型・値 ID と退出先の照合も確認した。read-only IF／値 MATCH は各候補の元と同じ実 Domain の貸出を保ち、生成 C は選ばれた値を読む。単一の確保結果は `let` で一度評価され、Domain 入り sum の値移転と借用 `Held(_)` を通った。独立27入力、158ネイティブ実行、関連 CTest 45件。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8013626916) · [F の報告](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8014153072) · [証跡](https://github.com/wakairo/NewLang_Evidence/tree/ef7fb7c78d44b21d9d9d3a05e2c1247f34c3377a/f2467)
- **E1b／E4b 候補 `72a004b4eddba18a4d42a38ae726e4489d070d25`。** tree `06df061226022df7b36ff8b3bebbe0dc88e089bb`、ref `cycle7/2416-followup`、基線 `8b52bf68245183f78925d92160229515ab632514`。E1b は共有 `Option<OneBacking>` の下で試行ごとの型・サイズ・整列と消費 MATCH の両腕を照合した。同じ配置の `u32`／`i32`、同じ4バイトで整列が異なる `u32`／`Quartet`、順序交換も通過。Some はその試行の Allocation／全範囲 Storage を持ち、失敗した試行には解放が発生しない。E4b は名前付き `ref<read,LifetimeDomain>` が元の payload occurrence と親 loan に結び付き、派生 read が子 scope と occurrence を継いだ。腕を出ると子 scope が閉じ、親貸出を閉じてから元の Domain を取り出し、実値を再読取りして同じ backing を解放・最終化できた。貸出中の消費は `P3-REF-CONFLICT`、payload ref と派生 read ref の腕外持出しは `SUM-PAYLOAD-SCOPE`、N4 相当の値の `Full(_)` は `P6-PAYLOAD-DISCARD`。独立25入力、GCC 14.2.0・Clang 19.1.7 の厳格 C17 O0/O2 で184実行、関連 CTest 8件。 [公開 S1x／S2x](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8015496604) · [F の報告](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018977337) · [証跡](https://github.com/wakairo/NewLang_Evidence/tree/2b73927454c022676881e942634cd6922820906f/f2467)

## 次に照合する適用限界

- **確保結果。** `72a004b4` で未消費の束縛結果を二つ同時に保持する対照は `ALLOCATED-OUTCOME-PRECISION`。次に適用範囲が広がる場合は、両結果の評価順、試行ごとの成功／失敗、元の解放先を見直す。 [停止点と出力保全](https://github.com/wakairo/NewLang_Evidence/blob/2b73927454c022676881e942634cd6922820906f/f2467/observations/matrix.json)
- **名前付き借用と既知 variant。** 同候補で名前付き Domain ref を別の通常関数へ渡す対照は `ALLOCATED-REF-DEPENDENCY-PRECISION`。既知 Empty の名前付き Full 腕は `SUM-BORROWED-MATCH-PROFILE`。借用側をワイルドカードにした対照は後続の消費 MATCH で `P3-DEAD-DOMAIN`。実 Full が確定する二 variant の対照は後続の消費 MATCH で `P6-AVAILABILITY-JOIN`。いずれも最初の停止を固定した。 [各入力と診断](https://github.com/wakairo/NewLang_Evidence/blob/2b73927454c022676881e942634cd6922820906f/f2467/observations/matrix.json) · [既知 variant の条文照合](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8013919417)
- **通常関数と合流。** `9a483d43` の同型 affine sum を別関数の呼出しで再転送する対照は `TRANSPORT-DEFINITION-PROFILE`。read-only リンクの根拠を確認した範囲は通常 IF／値 MATCH の結果。同型 sum の再転送と、リンクの多候補を別の合流や write に広げる場合は、当該候補の RELEASE に従って照合する。 [統合候補の適用限界](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8014153072)

## 再測定と証跡の保全

- 固定 tree のクリーンな checkout で、基線と候補の CHECK、通常 C17、ネイティブ実行を別々に記録する。出力保全は既存の名前付きファイルと未作成パスの双方で確認する。成功経路は実値と各試行のサイズ・成否・元の解放順を追い、拒否は最初の診断が目的に届いたかを見る。検査済みグラフの数値 ID はその世界の中で照合する。実呼出しの証拠は actual と操作時点に結び、定義検査用の仮定は別に扱う。 [基線の不変条件](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8009519753) · [最新測定の再現手順](https://github.com/wakairo/NewLang_Evidence/blob/2b73927454c022676881e942634cd6922820906f/f2467/README.md)
- `Track: F` の報告には SHA・tree・規範版、再現できる実行条件、最初の停止、確認範囲を記載する。候補の採否は C の裁定を参照する。公開済みの固定ソースには固定リンクを使い、固有の入力・生成物・生ログは NewLang_Evidence に保存する。HTTPS の別クローンで manifest の全ファイルを復元・照合してから、再生成可能な F の作業コピーやビルドを整理した。 [先行候補の保全](https://github.com/wakairo/NewLang_Evidence/tree/c77270d08d80926798586d751f2ed26d1531a5b2/f2467/provenance) · [統合候補の復元と整理](https://github.com/wakairo/NewLang_Evidence/tree/2ee4000c793deac260fbbcab134cbed2e9d63d38/f2467/provenance) · [最新候補の復元と整理](https://github.com/wakairo/NewLang_Evidence/tree/122424ecd1ec60d60c74973f9aed03232782747a/f2467/provenance)

### 第16回の続き（2026-12-27 JST 02:40ごろ）
- PR 2563 の `6c182a15` は可（#issuecomment-8098992758。条件だった、数の欄を指すポインタは直った）。PR 2564 の `36ddb009` も可。
- PR 2565（#2554）の `e72a2447` は条件つき（#issuecomment-8098914821）。誤受理0、比較の数と順での入れ替わり0。`if (c) { usize(0) } else { usize(1) / usize(2) }` を添字に使う正しい形を新しく断る（12,000本で33）。直しの案は `f2558/doubtful.patch`（失う0、増える0）。
- 残り：2565 の直し、上限を縮めると受理が増える3本（プログラム待ち）、統合した版。道具と種は `f2558/README.md`。joindiv は 0〜34000、limitrand は 0〜6200、loopmut13 は 83000〜91000、elemrand は 400000〜403000 を使った。

### 第16回の終わり（2026-12-27 JST 03:20ごろ）
- PR 2565 の `e15912d6` は可、PR 2563 の `cf2885a4` は可、統合した版 `39cb9c73`（PR 2562）は可（表はPR 2562 のコメント）。CIの完了とmergeはまだ見ていない。
- 宿題：`linear_follows`・`linear_contradicts` の、決まらなかった事実を足して探し直す守りは、外しても見つける試験が無い。
- 使った種（続き）：joindiv 〜66000、limitrand 〜8500、elemrand 〜512000、loopmut13 〜130000、ownrand 〜103600、crand 〜100500、all.sh 97400。

## 第17回（#2570、2026-12-27、途中）

基点は main a5341244。道具は branch claude/project-thread-rtu8lt の `f2570/`（README）。

- PR 2566 の 3a81021b：可（PR 2566 issuecomment-8110662593）。
- A10「持ち主の入替え」（PR 2573）：89061707 で可（#2560 issuecomment-8110775224）。前の efc6f7fa には、重なりうる別の仮引数の長さの事実を失わせない穴があった。実装が来たら、`swapmodel.py` の壊した5つの版と、評価の途中の範囲の2つの形を実物で流す。
- PR 2575 の ed44547f（両腕が同じ持ち主）：可（PR 2575 issuecomment-8110872899）。mainから、くり返しの `break` で持ち主を渡すとCHECKを通りCにならない（`nl/break-owner.nl`）。
- #2567（イ）：取り違えの反例34組 `reuse.py`（#2567 issuecomment-8110958813）。封印の共有と、答えの使い回しの候補に流す。mainの約束の漏れ（`value_lists.c` が `assumed` を比べない）は、P2が統合版1で直す。
- 宿題の守り2か所：外すと差が出る試験を見つけた（#2570 issuecomment-8111056017）。
- 待ち：欄の事実（#2569）、旧い経路の撤去（#2476）、封印の共有（#2567）、統合版。

### 第17回の続き（2026-12-27 JST 15:50ごろ）
- 統合版1：PR 2566 の `aa256ea8` は可（PR 2566 issuecomment-8112431415）、PR 2579 の `a5229d62` は可（PR 2579 issuecomment-8112620822）。
- 仕様の文案 `unreachable`（未採用）：第1版は不可、第2版は文の直し2か所（`f2570/unreachable/REVIEW2.md`）。
- 2回目のmerge：PR 2575 `d170f8ca`、PR 2578 `677b374c`、PR 2566 `98b17644` は可。PR 2577 `c30b831a` は、来ない腕の正しい例を乱数800本中13本失うので条件つき可とし、Cが残件に送って入れると決めた。統合版2（PR 2580）の `f134f9d2` は可（#2570 issuecomment-8114087745）。
- 見逃しの記録：PR 2577 の `0a88f9bd` の誤受理は、作者の全件試験が見つけた。Fの乱数28万本は、出口ごとに値が違う関数を作っていなかった。公開の集合の新しい受理66本も、`main` が空なのに「動いた」と数えていた。`exitfuzz.py` を足した。
- 残件：`lost2577.nl`、`rawcall.nl`（直しの案つき）。`same_owner` などの守り3つは、外しても差が出る例が無い。`contracts=assume` が `assert` を断るのは `try_allocate_one` と `Domain` を使う `main` だけ。
- 待ち：統合版2の採否、A10 の実装。

## 第18回の準備（#2585、2026-12-27、途中）

- 線2つと故障の例を、試作を見る前に固定した：#2585 issuecomment-8117769036、branch claude/project-thread-rtu8lt の `f2585/`（commit `b61a533f`）。基点は main `9f7aa67a`。
- 線1は、診断のために仮に置いた条件が合否に漏れないこと（`assume.py` 576本）。線2は、検査の答えの使い回し（`f2570/reuse.py` 102組と `alias.py` 66組）。
- 試作の判定（どれも合否の安全は可、誤受理0。全件CTestとClangは流していない）：
  - 探索の上限 `140e2173`：#2567 issuecomment-8119598807。第16回のmainから失う受理は、新しい種で121本から1本に減った。
  - 演算子、`!`、`assert` の中 `9610cdd5`：#2560 issuecomment-8119599014。
  - 診断 `544abfdc`：#2584 issuecomment-8119599222。その先の `5ae06d51` も合否は可。`SIGALRM` を塞いで起動すると打ち切りが効かない所を、直すよう頼んだ。
  - 答えの使い回し2版目 `119f78aa`：#2567 issuecomment-8119723626。
- 2つの持ち主の片方を選ぶ形（A16、オーナー採用）：今のmainに誤受理なし、仕様の文 `6ff925b6` に反例なし（#2560 issuecomment-8119294001、`f2560/pick/`）。
- 残り：4つを合わせた版の審査。「積の順」の符号と、使い回しの「呼ぶ側の事実を使った印」は、外した版を見つける例がまだ無い。A10 の実装の審査。

## 第18回（2026-12-27 JST 23時台）

- 1本目 PR 2587：`5c4acd41` と、証明を探す順番だけを替えた `1a43cb45` は安全は可（#2585 issuecomment-8121190916、8121634040）。
- 2本目 PR 2588（答えの使い回し、1本目を含む）：`ad06a885` は誤受理0（#2567 issuecomment-8121452794）。`cdcd0c48` は、長さ0の `memcmp` にNULLが渡る1行の直しと、CIの設定に残った試験の名前の直しが要る（PR 2588 issuecomment-8121809578、8121973928）。**直した `c7f100ce` は安全は可（PR 2588 issuecomment-8122473370）。** SHAが変わったら差分を見て流し直す。
- 見逃しの記録：この `memcmp` は、必須CIのUBSanが見つけた。FはASanでしか組んでいなかった。`f2585/int/ub.py` で全件を約1分で見られる。関数を1,000個以上宣言した時の `awaited` の範囲外も見落とした。上限の前後は `manyfn.py` で流す。
- 再帰（A17）：第18回には入れない。線を試作の前に固定した（#2557 issuecomment-8121921000、`f2557/`）。段数の形の試作 `395c1545` は安全は可（issuecomment-8122897100）。スタックの大きさの形 `bc6f3afc` は誤受理0。輪を続けて通ると上限を数え直す所だけ、直しか文書が要る（線は issuecomment-8123569415、道具は `f2557/stack.py`）。直した `ef262e3a` は安全は可（READMEの1文だけ頼んだ）。残り：使い回しと合わせた版の審査。
- 道具：`f2585/int/`（README参照、使った種もそこ）。

## 第19回（2026-12-28 JST、#2591）

- 1本目の再帰（PR 2592）、2本目の多段の呼出し（PR 2594）、3本目の数の関係（PR 2593 の `b2d27d0b`、3つを合わせた版）は、どれも安全の線は可。誤受理0。判定は各PRのコメント。
- 道具は `f2591/`（branch `claude/project-thread-rtu8lt`、READMEが入口）。
- 普段は動かない道（上限に当たった時の検査し直し）は、いつも動く版を作って試す。
- 乱数の道具は、流す前に、わざと壊した版で見つける力を確かめる。`valfuzz.py` の初めの形は、狙った所を試していなかった。
- 公開の例は `main` が何もしない物が多い。新しく受理した物は、関数を直に呼んで確かめる（`newacc.py`）。
- 残した点：数を数えるくり返しの検査が、1つ約0.25秒（mainの約7倍）。安全ではなく費用の問題で、Cの判断に渡した。
- PR 2593 のその後：速さを直した `3f283734` と `138c6f5c` も誤受理0。mainが通す正しい物を失うため、Cの裁定で第20回の先頭へ（PR 2593 issuecomment-8129778015、8130328063）。第19回の一覧は #2591 issuecomment-8130328251。
- 第20回で見る所：mainの探し方と新しい探し方を1つの関数の中で混ぜないこと、使い回しと再帰の署名がもう一方の探し方の答えを拾わないこと。
- 失う受理は、公開の集合だけでは見えない。Tの `nestcheck.py` を新しい種で流す（`f2591/lost/`、`f2591/slow/`）。

## 第20回（2026-12-28 JST、#2598）

- 判定はどれも安全の線は可、誤受理0：PR 2593、2600〜2605、2607（2607 issuecomment-8141847591）、2608（8142446287）、2610（8143808815）、段CのPR 2606 `6524ce67`（8144083421）。2606と2610を合わせた版も可（2606 issuecomment-8144288257）。
- 段Cで残した点：来ない腕の注意（`UNENTERED-ARM`）が、要約で進めた答えの大小を使う時に消える。受理は正しい。見る道具は `f2596/unentered.py`。扱いはCの判断。
- 段Cの欠陥の試験：53個のうち36個を発見。6個（来ない出口と答えの印、空の戻り、名前の無い効果、特別なくり返し）は、見つける例を作れていない。「入ったら要約を使わない」作りを外さないこと。
- 道具は branch `claude/project-thread-rtu8lt` の `f2596/`（`mutc.py`、`toldfuzz.py`、`toldhand.py`、`samewords.py`、`unentered.py`）と `f2609/`。
- 合否だけでなく、注意と診断の文も1字ずつ比べる。合否と公開2万本の比較では、注意が消えるのは見えなかった。乱数のプログラムで比べて初めて見えた。
- 「全部読んだ」と書く前に、一覧と読んだ所を突き合わせる。PR 2610の最初の投稿では、半分しか読まずにそう書き、すぐ読んで直した。
- 次にすること：段Bの「使った事実」。段Dの線は、試作を見る前に固定する。
- **段Cは第20回に入らず、第21回の先頭（Cの裁定、PR 2606、17:52 JST）。** Tが、mainの通す物を1本失う例（掛け算の形）を見つけた。原因は、断った結果を使い回す `early`。Fは「失う受理0」と書いていて、見落とした。`early` を、誤って通さないかでしか疑わず、乱数に掛け算が無かった。次は、`always` でも失うかを見て、同じ理由で失う物を数えてから判定する。
- 注意の直し PR 2612 `b3d4b983`：安全の線は可（2612 issuecomment-8144983158、`f2596/notes.py`）。

## 第21回、2026-12-29 06:10 JST の現在地

- 判定は全部、安全の線は可：PR 2619 `83b33754`（issuecomment-8162249967）、2622 `356bddf3`（8162769646）、2623 `6044c573`（8164329532、mainはfde4a75c）。2623 以外はmainに入った。
- 断る時間は `8d58c902` と比べる（Cの裁定、PR 2623）。直前のmainへの超過は未達の記録。
- 再帰の3つ目のPRは、09:00 JST までに出て、15:00 JST までに判定が揃う時だけ、今回に入る。
- 試験が気付かない所の残り：要約の道の文脈を本体の道へ渡す変更（`ways.py`）、貸出しの後の `forget_assumed`。害の出る例は無い。
- 道具の場所と落とし穴は、プロジェクトの記憶 `review-cycle21.md` と、NewLang_Evidence の `f2596w/`、`f2622/` のREADME。

### 第21回の締め（2026-12-29 JST）
- PR 2624 `e0247fe8`：可（同PR issuecomment-8165109177）。
- 最後の候補の見込み main `fb131b48`：合わせた版の組は可（#2615 issuecomment-8166808312）。誤受理0、失う受理0。道具は `f2624/final.sh`。
- 残り：mainが変わった時だけ、差を見て流し直す。Rの原本と結果は、最後の候補が決まるまで見ない。

## 第35回の先行分（2027-01-02 JST、#2596）：要約の前提の一覧

- 早い return の直し `returns-779b2e77.patch` は可（PR 2683 issuecomment-8284550868、道具 `f2665/return34.py`）。PR 2683 は main `f0115b33` に入った。
- 定義の検査が入口で当たり前とする事の一覧を固定：#2596 issuecomment-8293768176（23種類と、例の無い4種類）。Mとの照合：issuecomment-8293784506。残る種類は「値の依存」の1つ。
- 道具 `f2665/premise35.py`：種類ごとに、定義だけなら通る関数と、前提だけを破って呼ぶ例（悪33、良30、定義30、仮定しない事11）。Pの段1の版と、記録する所を1つずつ外した版に流す。
- 教訓：前提は入口だけでなく、検査の途中でも仮定する（着くたびに新しい根、3つ組のモデル、Domainの学習）。「無い」とする前提は、値を読む所に印を付けても記録されない。
- 裁定は issuecomment-8293807564。段0（番号と長さ、byte）を main `f0115b33` に載せ直した版（Evidence `5322228647f0`）は可：issuecomment-8293925580。
- 定義の時だけ緩む所22か所の表：issuecomment-8294338792。道具 `f2665/loose35.py WORKTREE BUILD NEWLANGC [番号…]`（1つずつ閉じて数える。1か所で約30秒）。一覧に C5（返す持ち主の組）と C6（1つだけの Domain）を足した。`premise35.py` は25種類、悪38、良35。
- 落とし穴：前提が満たされない時に断ると、正しいプログラムを失う（C6の、運ぶだけの関数）。本体を開くのが正しい。
- 残り：Pの記録する版が出たら、悪38本を流し、記録する所を1つずつ外す。答えの使い回しと、捨てられる試しの枝で、記録が落ちないかを先に見る。66の関数の分け方も確かめる。

## #2684 の直しの審査（2027-01-02）

- 判定：安全の線は可（https://github.com/wakairo/NewLang_Compiler/issues/2684#issuecomment-8295089483）。見た版は main `f0115b33` ＋ Evidence `9fb233c62cda` の `stage0.mbox`。
- 道具：`f2665/rights35.py`（くり返しが忘れうる事実の表87本）、`f2665/mutissue35.py`（新しい持ち主を作る所を12通りに壊す）。
- 例外：正しいのに断る形が1つ（`f2665/lost35.nl`）。Cの裁定待ち。配布版 `5b1a13b0` も断る。
- 未確認：「持ち主でない値を渡してよい（印だけ）」を、何が代わりに守るか。持ち主の、ほかの欄に `ptr` を入れる形。
- 教訓：新しい形を審査する時は、値が持つ欄を全部並べ、欄ごとに違う値を持つ2人を入れ替える表から始める。断り過ぎは、表や乱数でなく、しくみから形を考えて作ると見つかる。
- 次：Pの段1の版に悪38本を流し、記録する所を1つずつ外す。

## 段1（前提の記録）の審査（2027-01-02）

- 判定：直した版（Evidence `7f44ff9f5`）は可（https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8296101048）。最初の版 `497b5aa86` は、同じ `ptr` を2回たどる関数で見逃しがあった。
- 道具：`f2665/stage35.py newlangc 集合…`（見逃し、要約と本体の食い違い、書き漏れ、開いた理由）、`premrand35.py`（ptr とリンクの乱数。`UNROLL` で、証明不足の断りが正しいプログラムかを見る）、`hand35.py`（手の例47本）。
- 教訓：負例は「呼ぶ側が悪い」だけでなく「関数の側だけが悪い」も作る。監査の `SUMMARY-WRONG` が、開いていない呼出しに出たら見逃し。
- 段3の前に：`relies_on` は直接呼ぶ物だけのことがある。使う側が最後までたどる。
- 未確認：UBSan、`Storage`・`HeapArray` を中に持つ根の乱数、公開の `PROOF-SEARCH-LIMIT` の1本ずつ。

## 段2（前提を呼ぶ側へ運ぶ）の審査（2027-01-02）

- 判定：本当の漏れは0。動かない腕だけで `carried_lacks` が出る誤った警報があり、直してから入れる（https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8296910763）。見た版は Evidence `b291f1610`。
- 道具：`f2665/premnest35.py`（2〜5段の ptr とリンク）、`premfin35.py`（Domainを閉じる関数）、`deadarm35.py`（None の腕だけに書き換えて、警報が消えるかを見る）。`stage35.py` の集合 `nest:`、`fin:`。
- 教訓：乱数を流す前に、試したい所を実際に通った回数（運んだ前提の数）を見る。`premrand35.py` は段2では0だった。
- 段3の候補を見る時：動かない腕の奥で断る正しいプログラム（`deadarm35.nl`）が通るか。

## 第35回 段0b、段2の直した版、段3の準備（2027-01-02）
- 段0b `1650a746c`：可（#2596 issuecomment-8297246722）。道具は `f2665/ordinary35.py`。後から入った errata のcommitと、例2本の変更は見ていない。
- 段2の直した版 `68b665b0d`：可（issuecomment-8297703277）。前の版の残り26か所は「動かない腕」ではなく、値の番号の使い回しによる名前の取り違えだった（Fの最初の判定は、これを見分けていなかった）。
- `HeapArray` と `Storage` の深い呼出し：`f2665/premheap35.py`（集合 `heap:`）。見逃し0。段3の版で流し直す。
- 段3の線：本体の断りが「証明が足りない」だけでは安全と言えない（確かめを外すと、1,617か所の見逃しが全部その側）。一覧は `f2665/refusal35.py`。1本ずつ証拠を付ける案をCに出した。裁定待ち。
- mainに前からある `P3-INTERNAL`：`f2665/internal35.nl`（断るので安全）。

### 第35回の続き（段3）

- PR 2692 と PR 2694 を合わせた版：可（PR 2694 issuecomment-8300017977）。`src/main.c` がぶつかる。
- #2687 の残りの2行と「どこで読むか」の軸：issuecomment-8300091760。
- 段3：最初の版は誤受理0、正しいのに断る物6本（名前を同一の判定に使ったため）。守りの分類は #2596 issuecomment-8300264987。2番目の版 `1e34066f1`（`ac8ae5ca`）は可、issuecomment-8300525884。
- PR 2695（段3）：可（同PR issuecomment-8300563944、main をmergeした先頭 `77194675` は 8301839487）。PR 2694：可（同PR issuecomment-8301003429）。どちらもmainに入った（`5c39e197`）。全件CIの結果はFでは見ていない。
- 残り：「まだ分からない」守りは8か所。範囲を「終える関数」へ広げる時は、全部もう1度試す。

### 第36回の入口（行8-2「呼んだ後のlinkは、前の値か、置いた値」）

- 設計は #2596 issuecomment-8301159601（P）。Fの悪い例と、設計の表に無かった危ない所3つは issuecomment-8301200351。道具は branch `claude/project-thread-rtu8lt` の `f2665/cand35.py`（悪332本、良196本。悪の受理0で合格。`CAND_ARM=true|false` は印の確かめ）。
- 危ない所3つ：2つのlinkの入れ替え（名前は呼ぶ前の値で先に全部読む）、置いた物を通した書込み（道順でなく、着いた根の名前）、置く関数へ同じ根を2回渡す形。
- 未作成：再帰、2段目より先のlink、新しく確保した物を置く形。「くり返しの最後の周」の19本は `P14-LOOP-PRECISION` で先に断られ、悪い所を試せていない。
- 実装が来たら：`cand35.py` の次に、段3の組（`after35.py`、`apart35.py`、`pick35.py`、`bytes35.py`、`samev35.py`、`cdiff35.py`、`why35.py`、`guard3_35.py`）を流す。

### 第36回の先行着手の続き（2027-01-02 の夜）

- 可：保証の記録 `9de68239`（#2677 issuecomment-8304764580）、P本線 `1d2f003f`（#2596 issuecomment-8305136745）と `1e629612`、型と診断 `3ce007f3`（#2596 issuecomment-8305650900）、PR 2700 `a8a2cf47`（同PR issuecomment-8305396787）。見ていない：`62e3832c`（2つを重ねた版）、時間とメモリ。`3ce007f3` で変わる診断は全部読んだ（#2596 issuecomment-8305673520）。
- 持ち主の語Aの候補より先に固定した表：`f2665/ownlost36.py`（80,817本、悪43,425本）。来たら全部流す。ほかに `absent36.py`、`elem36.py`、`f2698/foreign.py`。使い方は branch `claude/project-thread-rtu8lt` の README。
- 前からmainにある不具合3つ（誤受理ではない）：`joinlink36.nl`、`noc36_return.nl`、`noc36_rewrap.nl`。担当はCが決める。
- 次に来る物：行8-2の候補、語Aの版、第36回のPR（`src` が上の先頭と同じか）。

### 第36回の続き（2027-01-02、Bの試作と行8-2）
- Bの「残りの仕事を見せる試作」`d061f2c10`：直してから可（#2677 issuecomment-8305808666）。条件を使う時より前で聞くので、間の書込みで嘘になる。直した版には `f2677/rest/` を流す。
- 行8-2とP02の候補 `links.patch`（main `7d3e04ad` の上）：安全の線は可、全体は直してから可（#2596 issuecomment-8306650261）。linkを置く呼出しを約200回並べると、時間14倍、メモリ18倍。読んでから置く形は、受理の上限が208回から198回へ下がる（失う受理）。原因の推定は、1回に作る値が約13個から約20個に増え、4,096個の表が先に一杯になること。
- 道具は `f2665/` の `promise36.py`、`twolink36.py`、`joinlocal36.py`、`runjoin36.py`、`manylink36.py`。直した版には `manylink36.py` を先に流す。
- 教訓：表を作ったら、直した所の守りを外した版で、表がそこに届いているかを確かめる。約束の `ref` の表は、使わない仮引数があるせいで、最初は1本も気付かなかった。
- 教訓：時間とメモリは、公開の例だけでなく、変えた処理を数百回並べた形でも測る。上限を越えると急に重くなる。
- Bの試作の直した版 `2cca40404`：もう1度直してから可（#2677 issuecomment-8306901676）。同じ名前を付け直す形で嘘が2種類（`f2677/rest/s1`〜`s4`）。
- #2701 の `798f7c6e`：不具合3つの直しは可、案内の直しは1か所直してから可（#2701 issuecomment-8307049516）。自分の関数に `len`、`element`、`subspan`、`storage_len` の名前を付けると、案内に従った答えが変わる（`f2701/named.nl`）。直した版には `f2701/adviceorder36.py` も流す。P本線の4つと重ねた版は見ていない。
- 教訓：名前や文字で意味を決める道具には、同じ名前を別の物に付ける形を最初に試す。
- 語A `3b49c96b`（基準 `ac5638ac`）：安全の線は可（#2596 issuecomment-8307506604）。Cの裁定待ちが2つ。検査は通るのにCの生成が上限で断られる形（`f2665/deepown36.nl`）と、数を替えて返す呼出しを並べると時間が約1.3倍になる事（`manyown36.py`）。新しい表は `ownword36.py` と `owntwin36.py`。守り40（全部の出口が同じ）を外すと、表が誤受理を見つける。効果の記録を広げる時は、守り37（読むだけの `ptr`）を見直す。
- 教訓：検査だけ要約で済ませる版では、`--check` とCの生成の両方を、呼出しを倍々に重ねた例で見る。
- 行8-2とP02の直した版 `52c90a07`（基準 `ac5638ac`）：可（#2596 issuecomment-8307998887）。表は `f2665/afterlink36.py`。語A `3b49c96b` と重ねた版は未確認で、終えた根を「置いた値」がどう扱うかを先に見る。
- 訂正：語Aの判定の「新しい表の2,423本でCとの食い違い0」は、`main` が空で何も確かめていなかった。`f2665/emitlib36.py` で流し直し、判定は変わらない。表のCは、この道具で確かめる。

### 第36回（2027-01-02 22:37 JST に開始。裁定は #2136 issuecomment-8308117298）
- **行8-2 `52c90a07` の「可」は取り消し**（#2596 issuecomment-8308259627）。Tの `leaves.py` が誤受理446本。原因は本体を開く側の `named_link_root`（道の中で初めて着いた根を、合流の後も名前で使い回す）。止めると誤受理0、失う受理0。見落としの原因は、替える関数の出口の形と、書くのが別の関数かを掛けていなかった事。
- 語A `3b49c96b`：途中の `return` を掛けた `f2665/exitown36.py`（155,520本）でも可のまま（#2596 issuecomment-8308590865）。
- 順1 PR 2705 `2e0a54f7`（`b0c857a5` は数えるだけの変数を消した差）：可（同PR issuecomment-8308363830）。割り算で両辺の型が字から分からない時だけ、案内が `usize(0)` と書く（`f2701/divisor.nl`）。
- #2677：`383dfc79`（外の証拠）と `dc494f39`（残りの仕事）は、どちらも直してから可（issuecomment-8308144716）。例は `f2677/spoil36.py`、`f2677/rest/own1.nl`。
- #2703：数、`bool`、`Option`、2つの数の関係、`HeapArray` の長さの表で、mainは誤受理0（issuecomment-8308525605）。残り：範囲の長さ、書く権利、Domainと根、要約の結果、答えの使い回し。安全とは別に、腕の中で変数へ書くと範囲を忘れる形を見つけた（mainにもある）。
- 待ち：順2のPR（土台＋語A）、行8-2の次の版、語B、Tの掛け算の表、#2704。

## 第36回の判定（2027-01-03 00:30 JST まで）

| 対象 | 判定 | 投稿 |
| --- | --- | --- |
| 順2（持ち主の土台と語A `f0e4b23e`）、PR 2708 `83e2a2c3` | 可 | #2596 8309185512、PR 2708 |
| 行8-2 `f83f846c`（`d217bc64`） | 安全は可。失う受理5本をTが見つけた（8310046128）。Fの表に「入口のくり返しから呼ぶ」軸が無かった | #2596 8309366022 |
| 順3の `if` で選んだ `ptr` のC `c8a2959a`、スタック `102c667a` | 可 | #2701 8309742758、8310080595 |
| Mの重なり方 `9cd6b93f` | 可（前の `2b5cf4cc` は時間が4〜19倍） | #2596 8310173414 |
| 効果の記録の突き合わせ `ed219028` | 1か所足してから可（開いた本体の途中の `return`） | #2703 8310070371 |
| 保証の記録 `9232b3891` | 5つ直してから可 | #2677 8309669417 |
| 外の検証ツールの照合 `8beb1c00` | 穴1つ。`d7ee99f9f` で直った事を見た | #2704 8309798817 |

道具（branch `claude/project-thread-rtu8lt`）：`f2665/` の `way36.py`、`waysum36.py`、`waycuts36.py`、`wayseq36.py`、`manyway36.py`、`forget36.py`、`walkedreturn36.nl`、`f2677/spoilmore36.py`。

## 第36回の判定の続き（2027-01-03 02:40 JST まで）

| 対象 | 判定 | 投稿 |
| --- | --- | --- |
| 順3 PR 2709 `2751d8b2`（#2710 の直しを含む） | 可 | #2596 8311274760、#2710 8311650407 |
| #2713 の直し PR 2712 `e440e65a` | 可 | #2713 8312279237 |
| 順4（語B〜D、要約からのC）PR 2714 `0f55e052` | 可 | PR 2714 8312528679 |
| 前提の失効（B）`e4b900d9a` | 可 | #2677 8312316671 |

- **Fが見つけた誤受理 #2713**：広い探し方が、呼ぶ側の `bool` を「長さ0の範囲」＝0と読む。0.7 と 0.7.1 にもある。**基準と候補を比べるだけの表では、両方が誤る物は見えない。** 正解と比べる表（`truth36.py`、`armreturn36.py`、`boolloop36.py`、`tagown36.py`）を、どの審査でも流す。
- 作ったCを動かす表（`aliasc36.py`、`runown36.py`）は、`-DNEWLANG_SUMMARY_ENTRIES=always` の版で流す。普段の版は、短い例では要約からCを作る道を通らない。
- 第37回の宿題：守り60、63、64、65、66 に届く例。`ptr_from_ref` の `EFFECT_POINTER`（`semantic_check.c`）を突き合わせが見ていない事。`return` が2回数えられる形で、数の確かめが見逃す事。
- 順4はmain `daaf8415` に入った。#2693 と #2697 の例を「関数が返した物をその場で使う」形に替えても（`f2665/given36.py`）、0.7.1 と `daaf8415` は誤受理0（#2596 8315683192）。0.7.1 が形そのものを断る渡り道は、確かめたとは言えない。
- 審査の決まりの追加は #2596 8315462082（正解と比べる表、渡し方を替えた例、外すと落ちる例）。

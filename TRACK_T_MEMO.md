# Track T メモ

必須CIの費用と検出力、compilerの計算量、使うGCCの版についての記録。前半（#2442、#2449、GCC）はこのプロジェクトの担当、#2453 は外部のTワーカーの公開記録とCの審査から、Cがまとめた。**独立Rは、このメモを読まない。**

第24回は [固定PR CI](#第24回の固定pr-ci) を参照。第23回は [#2629の公開原本と固定CI](#第23回の公開原本と固定ci) と [採用後CI](#第23回の採用後ci) を参照。第22回は [先行候補を固定した回帰と追加対照](#第22回の先行候補を固定した回帰と追加対照) を参照。

## 第35回に先行する仕事（2027-01-02、#2596、#2684）

- 道具は `archive/cycle35-sets/`（READMEが入口）。`calls.py` は、Cの裁定で関数要約の仕事の正式な物差し。main `f0115b33` で「理由が分からない」は0（#2596 issuecomment-8294104869）。
- 段0（番号と長さ、`byte`）は採れる（#2596 issuecomment-8294795007）。main `f0115b33` の誤受理 #2684 の直しを先に入れた2つのcommitは、Evidence `9fb233c62` の `cycle35_premises/stage0.mbox`。判定は採れる（PR 2685 の `6d098099`、PR 2685 の Tのコメント）。正しいのに断る例外の形は `rights.py --known` で44本。
- **見落とし**：第33回と第34回の集合は、どの持ち主も `initialize` が返した `ptr` を使い、「読むだけ」の `ptr` が無かった。だから #2684 を見つけられなかった。次に持ち主の集合を作る時は、持ち主の記録の欄（生死、Domain、組、大きさ、権利、中身）ごとに、値の違う軸を1つずつ作る。欄の表は #2684 のPの投稿にある。
- 生成Cの字が変わった時は、`-O2` のアセンブリにして、ラベルと関数の番号を一対一でそろえて比べると、番号の付け替えだけかどうかが1分で分かる。
- **段1（前提の記録、監査だけ）は採れる**（#2596 issuecomment-8297378272、Evidence `8a7ca2ed6`）。最初の版は不合格で、同じ `ptr` を2回たどる形をFが見つけた。「前提を聞かれていない」呼出しが10（3本）残り、0と書けるのは段2の後。
- **段2の初めの版 `b291f1610` は不合格**。再帰の関数の前提を、歩いている途中の別の本体の分に数える誤報で、`good/r20/L3.nl` が見つけた。次の版は `chain.py` で見る。Cの線は、動かない腕の外の `carried_lacks` 0、行の無い呼出し0。
- **段0b（古い専用の道を外す、`1650a746c`）**：外された試験の119通りは `stage0b/` の道具で流す。正しい64本は新しい形で全部受理し、値も合う。新しい試験の `present.nl` と `read.nl` は、読む番号を変えたCでも通る弱さがある（Pに伝えた）。
- 1つの版を全部流す順は `/tmp` の台本ではなく、下の「第34回」の順のとおり。`told.py` は元の版との比較なので、字が違っても、受理の数だけ見る。

- 段2の直した版（`68b665b0d`、PR 2690）は採れる（#2596 issuecomment-8297955297）。段0b（`68b665b0d` の `ordinary.mbox`）も採れる（issuecomment-8298193559）。来ない腕の中の誤りは `deadarm.py`。

## 第36回に先行する仕事（2027-01-02 17:16 JST〜、#2596）

線は #2596 issuecomment-8302554167 と、353に直した後のCのコメント。道具は `archive/cycle36-sets/`（READMEが入口）。**独立Rは読まない。**

- **進みの物差し**：本体なしで断る正しい例418本（Tの353、リポジトリの65）。`rest.py` が行ごとに数える（#2596 issuecomment-8302596323）。足し引きしない。1本には最初に断られた所の行だけが付く。
- **直し**：第35回の「1,539本、1,266、351」は、一覧のファイルをつなぐ時に改行が無く4本を流していなかった。正しくは1,541、1,269、353。**一覧をつないだ後は、本数と、全部のファイルが有るかを先に見る。**
- **作りを散らした200本**：`spread.py`（場所と渡し方15 × 作り14）。分けない形184本が正しさの根拠。分けた形は今のmainが165本、本体なしが150本（issuecomment-8302666732）。
- 見つけた形：1つの `ptr` を関数の中で2回借り直し、書込みがあると、本体なしでは断る（353本には無い）。固定の配列の要素の `ref` を渡して `Option` か構造体を返す関数は、今のmainも断る。

- **mainの誤受理 #2697（段3、PR 2695）はTの見落とし**：腕の中でlinkを替え、腕の後で同じ `ptr` をもう一度たどる関数。`follow.py` の関数は決まった16個で、関数の中の腕やくり返しを軸にしていなかった。集合は `again.py`（総当たり10,821本、mainの誤受理103を捕まえる）。**関数の要約を見る時は、呼ぶ側だけでなく、関数の中の作りも軸にする。** 直しの PR 2699（`84e94279`）は採れる。段3の前の版は `58115127`。

- **P本線の先行の版（#2596、19:50 JST）**: `31996f79`（特別扱い3つを消した版）は差0、`02ab526a`（3つ重ねた版）も誤受理0、失う受理0で、どちらも採れる。43,224本では受理が増えないので、ねらう例 `twotag.py` を作った。残りは、作らない変種が1つあると断る形。#2697 の直しと合わせた版は、`again.py`、`twotag.py`、43,224本で流し直す。
- **保証の記録の直した版 `9de682392`（#2677 issuecomment-8305170660）**: 採れる。新しい組 `meanings.py` で見落とし0。前の244組と208組は「答え」の行を証明を通してしか聞いておらず、見落としに気付けなかった。改名だけで情報不足になる行が22ある（安全の側）。
- **古い専用のCの道を消す候補 `3ce007f3`（#2596 issuecomment-8305951918）**: 採れる。43,224本で受理、Cの有無、動きの差0。Cの文が替わった物は全部 `main` だけのプログラム。行35の受理は誤受理0。
- **P本線の版は `1e629612` まで採れる（issuecomment-8305952166）。** 第36回では、古い道を消す候補を先に、P本線の版を後に入れる順をPが勧めている。載せ直した版で流し直す。
- **★行8-2とP02の候補は採れない（前の判定は取り消し）**: 途中で `return` する関数がlinkを替えると、その道で前のlinkが残る事を忘れる。たどった先へ書くのが関数の時だけ。`leaves.py` で446本。見落としの原因は、「関数の出方」と「書くのが関数か」の2つの軸を掛けていなかった事。語を足す変更には、必ずこの2つを掛ける。総当たりで0でも、`again.py --random` を複数の種で流す。
- **行8-2とP02の候補 `links.patch`（Evidence `6bd942117`、#2596 issuecomment-8306373206）**: 採れる。本体なしで断る残りは353→298、65→63。残りの先頭は行7-2の101本と、持ち主の関数。P02で断る時の理由が合わない（数の不足も `P3-UNKNOWN-PROVENANCE` と言う）。本体なしの版は、`no-bodies-stage3.patch` を `patch -p1` で当てる（`git apply` では行がずれて当たらない）。
- **語A（`3b49c96b`）**: 採れる。43,224本の差0、本体なしの残り353→293、65→49。`ownfn.py` で誤受理0。守り5つは、外しても集合が気付かない。
- **「残りの仕事を見せる」試作（Evidence `d061f2c10`、#2677）**: 2,100本で嘘、言い落とし、件数の誤り0。「切れた所」だけ、内側のブロックで終わった名前を使う穴がある（108か所）。軸「同じ名前が、終わった内側のブロックにもある」が効いた。名前を字でたどる道具には、いつもこの軸を入れる。
- **同じ試作の直した版（`2cca4040`）**: 3,000本で誤り0、採れる。前の判定は、Fが見つけた嘘（聞く所と使う所の間でメモリが書き換わる）に気付けなかった。事実を見せる道具の集合には、いつも「同じ文の中の先の書込み、呼出し、早い return」を入れる。
- **診断の案内と合流の直し（#2701、`798f7c6e`）**: 採れる。案内の通りに直した6,000本で答えの変わる物0（前のmainは3,000本で25件）。43,224本には、直した形が1本も無かった。「差0」と言う前に、変更が効く形が集合にあるかを見る。残り: 案内の型が `usize` になる（`u8` の要素どうし）、`continue` の引数の中の `return` でCが出ない。
- **第36回（2027-01-02 22:36 JST〜）の道具**: `lentref.py`（選んだ `ptr` の借り、正しい432本でCが出ない、#2701 issuecomment-8308233644）、`stale.py`（更新の前の事実、#2703）、`cross.py`（Cが求めた掛け算の表、156,800本、`52c90a07` の誤受理に気付く）、`numbers.py`（#2704 の試作Aの正解つき乱数）。
- **第36回の判定（01-03 03:00 JST まで）**: 順3 可（#2709 issuecomment-8311749522）、#2713 の直し 可（#2712 issuecomment-8312486106）、順4 可（#2714 issuecomment-8312962344）、#2677 `e4b900d9a` 可（8312576938）。43,224本は、どれも失う受理0。
- **★差だけを見る審査は、基準も誤る物を見つけない。** #2710 と #2713 は、前の版と比べる表では見えなかった。私が可とした順2は、#2710 の穴に届く形を54本相当から408本へ広げた。今後は、候補ごとに正解と比べる表を必ず流す: `armreturn.py`、`ways.py`、`makers.py [--loops]`、`looplink.py`（種を毎回替える）。
- **★「この版は断るから影響なし」は、表を流して言う。** 0.7と0.7.1は #2710 の影響なしとされたが、関数が返した直和を `match` する形を通す（`issue2710-071.nl`、#2713 issuecomment-8313042235）。`makers.py` を古い版へ流して見つかった。
- **候補にはまず `truth.py`（約1分、9つの表）を流す。** 最後のmain `daaf8415` は、新しい種の47,568本でも誤受理0（#2596 issuecomment-8313840623）。足りない軸: `HeapArray` と持ち主の直和、直和を受け取る関数とくり返し、再帰と早い `return`、深い呼出し。
- 1つの版を全部流すのは `judge36.sh`（約40分）。本体なしの版には、候補ごとの差分が要る。
- 順1の PR 2705 は可（#2701 issuecomment-8308588643）。語A `3b49c96b` は `cross.py` の半分（78,400本）で誤受理0、答えはmainと同じ。

## 第35回（2027-01-02 12:28 JST〜、#2689）

Cの開始は #2136 issuecomment-8297847057、線は #2689。**独立Rは読まない。**

- **先に固定した集合**：`heaploop.py`（`HeapArray` のくり返し246本、#2688 issuecomment-8298159403）、`swaps.py`（1つの欄だけが違う2人の入替え1,036本、#2687 issuecomment-8298159678）。今のmainの誤受理は0。
- 断る診断が1つ（`HEAP-ARRAY-LOOP-PARAMETER`）だけの時は、負例が本物かを、くり返しを書き下した版（`unroll.py`）で今のmainに判定させられる。正しい例の方は、くり返しの無い双子（`flat`）で値を先に合わせる。
- **「食い違い282本」は全部、入口が無いかmainの型の問題**（#2689 issuecomment-8298371428、`apart.py`）。Cにすべきなのに出ない物は0。段0bで290になるが、増えるのは裁定ずみの8本。
- 保証の記録の新しい版（Evidence `4abe879a`）は採れる（#2677 issuecomment-8298437316）。独立の208組（`changes35.py`）は使い終わった。乱数（`memruns.py`）は、Cを呼ぶプログラムが多いと気付く力が0になる（道具が広い方に戻るため）。**守りを全部外した写しで、気付くことを先に確かめる。**
- #2557（`exclusive ref` の仮引数）は `zends.py`。呼出しをその場に書いた形を、古い版に判定させて正解にする。受理を広げる変更には、この形が一番安い。

- **mainの誤受理 #2693（#2688 issuecomment-8299093701）はTの見落とし**：くり返しが持ち主と一緒に運ぶ値（数、`bool`、入れ子の積）を替えても、`break` の後は入口の値だと信じていた。第34回の集合は、持ち主の欄は替えたが、一緒に運ぶ値は入口と同じ範囲にしか替えていなかった。集合は `carried.py`。一覧の行は「入る時、次の周、出る時」の3つに分ける（Cの裁定）。
- **「mainが受理して候補が断る」物は、失う受理と決める前に、値を大きく替えた版をmainへ流す。** mainの誤受理のことがある（P本線の指摘で分かった）。
- PR 2692（本線）：`2dfec788` で判定。道具は `heaploop.py`、`swaps.py`、`carried.py`、`outerdom.py`（Domainを外に残す形）、`loopmix.py`（入れ子の乱数）。
- 本体を渡さない版（#2596 issuecomment-8299137879）：誤って新しく受理する物0。正しい例の351本を断り、権利が248本。比べる道具は `nb.py`。
- 保証の記録の直し `d594f51ec`（#2677 issuecomment-8299142213）：答えの差0。Fが見つけた7つの形はTの集合に無い。
- 小さい直し（PR 2694）：入口の無いプログラムの診断だけが変わる。`apart.py` で見る。

- **段3（PR 2695、`0c034f17`）は採れる**（PRの issuecomment-8300862501）。道具は `follow.py`、`after.py`。**ふつうの版は要約で通らない時に本体を開き、要約の誤りを隠す。** 要約だけの版（`never`／`always`）でも流す。守り24か所のうち17か所は、外しても変わらない（`stage3-guards.txt`）。
- 段3の最初の版が失った形（受け取った持ち主と中で作った持ち主を腕で合流）は、Fが17本見つけた。Tの `received.py` を先に流していれば見えた。**受理に使う変更では、第34回の集合を一番先に流す。**
- 次に効く語：呼んだ後のlinkは「前の値か、置いた値」（行8-2、本体を隠した版で60本）。

- **締めの表は #2689 issuecomment-8302181618**（写し `archive/cycle35-sets/close/CLOSE.md`）。全部が入った版 `77194675` を開始のmain `755ffe8b` と比べた。次の回の比べる相手の数は、ここから取る。
- 古い専用のCの道は「そこでしかCにならない物」は0、「そこを通る物」はリポジトリでCになる物の31%。外すのは次の回（`close/old.py`、`old2.py`）。

**締め（1月2日 17時台 JST）**：段3はmain `5c39e197` に入った。木は `77194675` と同じなので、締めの表がそのまま今のmainの数。独立Rの原本62本は回帰の集合に入れた（`archive/cycle35-sets/r2686.py`）。今のmainで誤受理0、食い違い0、通らない正しい物は5本で、仕様が書いていない形4本、約束した形の未達1本。

**第36回へ残る物**

- 呼んだ後のlinkは「前の値か、置いた値」という語（行8-2）。
- 2つの変数から選んだ `ptr` の借り直し（行34、約束した形の未達）。受け取った `ptr` の借り直し（行33）は、仕様に足すかをCが決める。直ると `r2686.py` が `MET` と言う。
- 古い専用のCの道を外す。
- 段3の守りのうち17か所は、外してもTの集合が変わらない。効く例を作るか、要らないと示す。

## 第34回（2027-01-01 21:33 JST〜、#2678）

線は #2678 の本文とCの裁定。**独立Rは読まない。** 道具は `archive/cycle34-sets/`（READMEが入口）、mainの数は `results/5b1a13b0/`、最後の候補の数は `results/480e3daa/`。

**判定**

| 候補 | 判定 |
| --- | --- |
| PR 2681（要約の小さい直し） `cc0c2588` | 採用 |
| PR 2682（受け取った持ち主、診断、保証の記録） `74e6717f` | 採用（#2676 issuecomment-8283274065、#2677 issuecomment-8283274392） |
| PR 2683（本線） `7af13199` | 不可。コンパイラの範囲外の読み（ `asan.py` が見つけた） |
| 同 `06c94376` | 不可。検査は通るのにCにならない54本（ `received.py` ） |
| 同 `084493ed` 、 `480e3daa` 、 `9b8853e2`（後の2つは src が同じ） | 採れる（#2657 issuecomment-8284563627、PR 2683 issuecomment-8285319114） |

**締めの表は #2678 issuecomment-8286102743**（写し `archive/cycle34-sets/CLOSE.md` ）。公開しない556本は、ここで使い切った（誤受理0、失う受理0、 `ptr` 262 / 262）。

**1つの版を流す順（約25分）**： `exits` 、 `outer` 、 `arms` 、 `regress` 、 `mix` 、 `changes --check` 、 `told` 、 `given` 、 `received` を4本並べて約4分。次に `whole.py run` と `diff`（5分）、 `asan.py`（3分）、第33回の集合を4つに分けて同時に（約10分）、最後に「要約をいつも使う組み立て」で最初の組をもう1回。重い物だけ `heavy.py`（6分）。

**見落としと、足した集合**

- 関数が持ち主を受け取る形の軸（Domainが外、値で来る、 `ref` で来る。包みのまま、部品で、関数の中で組む）が無かった。 `received.py` を足したら、すぐ2種類見つかった（Cにならない形、早い `return` だけ断る形）。**「誰が持ち主を渡すか」と「Domainがどこにあるか」は、いつも別の軸として表に入れる。**
- 失う受理0とTが書いた版で、Fが1つの形を見つけた（来ない腕で、選ぶ物の外の持ち主を終え忘れる形。Cが例外と認めた）。Tの集合には、来ない腕の中の誤りが無い。次の回で足す。
- 保証の記録（#2677）では、Cが間に入る入口、 `assume` 、渡さない約束、Cコンパイラの版の軸をFが見つけた。「1行が頼る物の全部」から軸を数える。
- コンパイラをASanで組み立てて正しい例と誤った例の両方を流すのは、安くて効く。毎回流す。
- 1,341本の試験が手元で通っても、必須CIのASanでは新しい試験が90秒の上限に当たった。新しい試験は、ASanで45秒以下かを先に見る。

**第35回へ残る物**：根を2つ持つ包み、包みのDomainが外の根も治める形の作り直し、くり返しの中の `return` の一部、持ち主の直和を受け取って別の持ち主を返す関数（ `P8-SIGNATURE-PRECISION` ）。断る理由が本当の理由と違う物（ `P193-CALL-ROOT` ）。取り替えるくり返しの入れ子は、1段ごとに検査の時間が約4倍。

## 第33回（2027-01-01 JST〜、#2665）

線は #2665 の本文とCの裁定。**このissueとこのメモを、独立Rは読まない。**

**固定した物（候補の前、main `a674fc06`）**

- 書換えの集合3,894本と、公開しない組400本： #2665 issuecomment-8270259006 。道具は `archive/cycle33-sets/`（READMEが入口）。公開しない組は共有フォルダの `track-t-2665-private/`（T以外は開かない）。最後の候補に1回だけ使う。
- 型の組合せ190（#2662、表はM）：未達は21（表の13と、 `if` を通す8）。 `span` を `if` で運ぶ1組は、断るのが正しい。
- 積の中の積（errata E9、PR 2666）： `nested.py` で漏れ0、誤受理0。入れてよいと答えた。
- 時間とメモリの基準： `results/a674fc06/five.tsv.gz`（43,422本、1本ずつの検査の合計842秒。2回の差は1%以内）。機械を替えたら、開始の版も測り直す。

**候補を1つ判定する手順**

1. 組み立てて、 `QUICK=1 judge.sh 開始 候補 WORK 基準.tsv 公開114 OUT`（約9分）。誤受理が1つでも出たら、そこで止める。
2. `judge.sh` の残り（約20〜30分）。main自身の `.nl` と助言役の物は、 `results/repo-LIST.tsv` の一覧のとおりに集めて、 `same.py` に流す。
3. `cycle21-sets/closing.sh` の乱数（ `places`、 `chain`、 `entry`、 `relies`、 `deadowner`、 `checkemit` ）と `wholes.py`。境を0にした組み立てでも流す。
4. 最後の候補だけ、公開しない組。
5. 「元が通るなら、書換えも通る」は、元を断ると満たせてしまう。 `ptr` の3つの元（ `side`、 `of-alloc`、 `three` ）は開始の版で断られるので、 `HeapArray` と答えが揃うかを別の列で出す。

**候補の判定の結果（1月1日）**

| 候補 | 判定 |
| --- | --- |
| PR 2671（型の組合せ） `e78c14cb` | 採用 |
| PR 2672・2673（くり返しの事実、#2670） `a44759d1` | 採用。遅れて届く誤り60本と52本が0 |
| PR 2674（ `choose` の要約） `b48cdc2d` | 採用 |
| PR 2669（本線） | `f395ef15` 、 `52057ae8` 、tree `1b0dc519` は不可。 `8fbee0a3` は可（issuecomment-8275616813）。公開しない400本は、ここで使い切った |

**見落としと、足した集合**

- Tが「採れる」と書いた `23cb470d` で、くり返しで運ぶ持ち主を腕がそのまま返す形が失われていた。Fが見つけた。Tの `table.py` に、くり返しの軸が無かった。今は `carried.py` がある。
- `effd4774` では、Fが、検査は通るのにCにならない形を見つけた。「選ぶ物の外にいる持ち主」の軸が無かった。今は `beside.py` がある。
- 返す関数を、いつも `let r = …; r` と書いていたので、本体が選択そのものの関数を見ていなかった（内部エラーがあった）。 `TAIL=1 table.py` で見る。
- 直しは、直す前に無かった不具合を入れる。直した版ごとに、 `judge.sh` を全部流す。今は上の集合が全部入っている（ `QUICK=1` で約9分）。
- 43,422本の時間の合計は、機械の速さで1.1倍まで動く。線の近くなら `alternate.py` で、同じプログラムを交互に測る。
- 公開しない組は、Fの判定と必須CIの成功の後に流す。先に流していれば、 `effd4774` で使い切っていた。

**第34回へ残る物：** 札で選ぶ `match` と、確保した場所の中で選ぶ形は、 `ptr` だけ断られる（ `HeapArray` は通る）。持ち主1人の正しい3,924本のうち2,004本。 `LifetimeDomain` などを `if` で運ぶ形。

## 開発主体の移動に伴う引き継ぎ（第32回）

- **#2660採用後。** 実main `e1cfa1601f5236eb8a11ca0c98b0ef37f94c6fff`、tree `33abc30c753c5aaab17644d3661d3fcbcdf530e0`。自然pushの Compiler validation `52936430484` と Production `52936430545` の最新attempt 1はいずれも成功。採用前に固定した必須8件と実ジョブ16件の成功をGitHubで確認。元ログで実checkout 11/11、Full・接頭辞なしを照合した。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52936430484) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/52936430545) · [採用前の照合](https://github.com/wakairo/NewLang_Evidence/blob/c23d5d294eea92d6ac4c4c988a9642f01fa965cd/cycle32/c/ci/2660/pr.json)
- **#2661採用前。** 固定HEAD `ab00de0b032039528d1f328e5fe7a4d7cab9d055`、実base `e1cfa1601f5236eb8a11ca0c98b0ef37f94c6fff`、仮合成 `d36dc3e8df409de69887ae85be9e82dca1ad9472`。自然PR Full `52936539315`・`52936539461` のattempt 1は必須8件・実16ジョブ成功。checkout 11/11のtreeは `1573e71bc32818179faaa1e5fb592e97a06e9938`、Full、接頭辞なし。 [採用前の証跡](https://github.com/wakairo/NewLang_Evidence/blob/c63783ce7ca356b2faf7547077cb4dad6bbc89e5/cycle32/c/ci/2661/pr.json)
- **#2661採用後。** 実main `a674fc068420426734ee92a248e8a60274f27a66`、tree `1573e71bc32818179faaa1e5fb592e97a06e9938` への自然push `53060611808`・`53060611790` は最新attempt 1で必須8/8・実16/16成功。元ログの11実行枠で同main/treeのcheckout・Full・`NEWLANG_TEST_PREFIXES=[]`、5集約で配下と分割計画の一致を照合した。第32回の実main監視は終了。次の依頼も、自然PRの仮合成と実mainの自然pushを別々に固定して同じ項目を検証する。 [正式な締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8269486499) · [実mainの証跡](https://github.com/wakairo/NewLang_Evidence/blob/601c42ef95a8f70d0bcd99b0f99de01ad29b0d57/cycle32/c/ci/2661/main.json) · [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/53060611808) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/53060611790)

## 旧引き継ぎ（2026-12-29 JST、第21回の終わり）

オーナーの指示（2026-12-29）で、開発主体が移る。前のプロジェクトでのTの作業は、ここで止めた。動かしている測定も、判定を待っている候補も無い。

**今の状態**

- main は `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`。第21回は締めた（[Cの締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8168662629) 、[Tの表](https://github.com/wakairo/NewLang_Compiler/issues/2615#issuecomment-8166676068) ）。第22回は、オーナーの指示待ち。
- Tの表の要点：失う受理0、誤受理0。検査の時間は `8df83439` に対して、通る物が0.42倍、断る物が0.72倍。診断が誤りの場所を指す割合は67%のままで、良くなっていない。
- 独立Rの第21回の40本は公開ずみ（branch `archive/cycle21-r-originals`）。Tはまだ集合に足していない。

**次の回で、Tが最初にする事**

1. `bash archive/cycle21-sets/setup.sh COMPILER-REPO WORK 8df83439 fb131b48` を流す（約1分半）。公開のcommitだけで、集合とコンパイラを作り直す。中身がSHA-256の一覧と同じことも確かめる。2026-12-29に、空のフォルダから通ることを確かめた。
2. `WORK/bin` をPATHの先頭に置く（gcc 14が要る。13.3は生成Cを誤って最適化する）。
3. 候補が出る前に、第21回の40本（重い3本と、値4,096個の上限で断られる V07）を集合に足して、固定する。
4. 基準は `archive/cycle21-sets/results/fb131b48/main.tsv.gz`（1本ごとの合否、診断、秒、MB）。時間は機械で2倍近く違うので、新しい機械では、基準の版も測り直す。

**候補を1つ判定する手順**（道具の説明は `archive/cycle21-sets/README.md`）

1. `five.py measure` と `compare`：43,269本の5点。約15分。
2. `cycle20-sets/same.py` と `runboth.py`：Cの生成までの合否と、Cが変わった物の動き。約15分。
3. `checkemit.py`：`--check` とCの生成の合否が同じか。**省かない**（下の「見落とし」）。
4. 新しい種の乱数：`places.py`、`chain.py`、`entry.py`、`relies.py`、`wholes.py`、`deadowner.py`、`cycle20-summary/nearlimit.py`。種は、流す時に作って、結果に書く。
5. 小さい乱数は、今の境（1,000）では新しい道を通らない。CMakeの `-DNEWLANG_SUMMARY_ENTRIES=always` で組んだ版でも流す。
6. 1.2倍を超えた重い物は、ほかを止めて、1本ずつ3回測り直してから書く。
7. その変更だけの新しい形は、固定の集合に無いことが多い。正解を別に計算する乱数を、毎回1つ作る（`wholes.py` が例）。
8. 締めは `closing.sh`（約45分）と、2、`wholes.py`、`counts.py`。`counts.py` に要るpatchは、branch `claude/project-thread-e26tky` の `cycle21_stage_c/counts-*.patch`。版ごとに当たる物が違うので、当たらなければPに頼む。

**守ってきた決まり**

- 線は、候補の結果を見る前に数で決める。TはPの差分も `src` も読まない。mergeはしない。
- 合否は、`--check` とCの生成の両方で比べる（#2615 issuecomment-8162344934）。
- 独立と呼ぶのは、Rが新しく書いた原本だけ。Rの結果は、最後の候補が決まるまで見ない。このメモはRに読ませない。
- NewLang_Evidence は公開。非公開の試料、種、生成器は、使い終わるまで上げない。
- GitHubの投稿は、リンクの `)` の後に半角の空白を入れ、投稿の後に取り直して原稿と比べる。

**見落としの記録（同じ失敗をしないために）**

- PR 2620 を `--check` だけで比べて「可」とした。通るのにCにならない物が残っていた（PR 2623 で直った）。
- 単独で正しい2つの変更が、合わせると壊れた（PR 2620 と PR 2622）。合わせた版でも必ず流す。
- 自分の「誤りの例」が、正しいプログラムだったことがある（`limits/words`）。正解は、値の範囲まで手で確かめる。

**残っている問題（Tが見た物）**

- 断る時間：要約の道で本当の誤りが見つかっても、最初から検査し直す。B35は1.36倍、B16は1.33倍（PR 2619 の後のmainとの比べ）。
- モデルの途中の75版のうち3本は、断るまで30秒以上（最長45秒）。
- 上限で終わった検査が、確かな誤りと言うことがある（#2621）。`chain.py` で見える。
- 10秒の目標は機械で変わる。L01とB35は約9秒で、別の機械では超えた。

**移動先から見えない物（前のプロジェクトの共有フォルダ）。中身は公開しない**

| 場所 | 何か | 状態と、無い時の扱い |
| --- | --- | --- |
| `track-t-2481`、`2494`、`2503`、`2509`、`2517`、`2528`、`2535`、`2548`、`2558`、`2570` の `-private/` | 第8〜17回の集合の、公開しない半分、生成器、種 | 各回の測定に使い終わった。公開の半分は `archive/cycle8〜17-*` にある。無くても次の回は進む |
| `track-t-2585-private/` | 第18回の、誤りが複数ある集合と、普通に書いた集合の、公開しない半分 | 普通の半分は1回使った。**もう流さない**。誤りの半分は2回使った。独立な測定とは呼ばない |
| `track-t-2596-private/`、`track-t-2598-private/` | 取り置きの乱数の種 | 全部使用ずみ（最後のE組は途中まで使って終わりにした）。新しい種を作る |
| `v2568-d/drafts/drafts.json` | モデルが本当に書いた途中の版153本（試験D、持ち主はV）。SHA-256 は `fe0b3e69…79d4a` | これだけは作り直せない。無い時は `five.py sets` の最後の引数を省く（ほかの43,269本は同じ）。要るなら、オーナーかVに頼む |

`drafts.json` のVの条件：公開してよいのは、本数、時間、メモリ、診断の番号の数だけ。このコードに合わせた直しをしない（小さい例は、別の題材で新しく書く）。Cの対照の試験が終わるまで、ほかの担当へ中身を渡さない。`8df83439` より前の版では8本が4 GBを使い切るので、同時に2本まで。同じ場所の `sealed`、`solvers` は開かない。

下は、回ごとの記録。

## 前の引き継ぎの記録（2026-12-24 UTC）

- **#2472 採用後の main Full は完了。** オーナー指示で監視を止めた後、自然 push の結果を引き継ぎ時に C が確認した。実 main `3205cd0e5c180273a7614c861b1bb5b40b6b82e8`、tree `06df061226022df7b36ff8b3bebbe0dc88e089bb`。両 run の attempt 1 が成功し、11の実行ジョブログが同じ SHA と Full 範囲を示した。必須8件・全16ジョブ成功。失敗・skip・cancel は各0件。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/51500397361/attempts/1) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/51500397335/attempts/1)
- **時間と登録数。** 2026-12-24 03:26:39 UTC 作成、04:00:25 UTC に最後のジョブ（GCC Release）が完了。経過 **2,026秒（33分46秒）**、子・集約を含む **18,078 runner秒（5時間1分18秒）**。Production は経過1,451秒、2,189 runner秒。GCC／GCC Release／Clang は各1,710、UBSan は855＋855、ASan は427＋429＋427＋430、Production は854＋855の CTest が成功した。GCC／ASan の追跡 `.nl` は各2,401件を照合。 [Compiler validation のジョブ一覧](https://github.com/wakairo/NewLang_Compiler/actions/runs/51500397361/attempts/1) · [Production のジョブ一覧](https://github.com/wakairo/NewLang_Compiler/actions/runs/51500397335/attempts/1)
- **計測の出発点。** #2472 の通常 PR は固定候補 `72a004b4` で511秒・2,061 runner秒。上の Full は採用後の実 main の基準とする。通常 PR は PR 範囲で、main push・手動・`ci-full`・`.github/` の変更・変更を特定できない場合は Full。旧検出実績19/20、35/40は採用前の数字。 [現行運用](https://github.com/wakairo/NewLang_Compiler/blob/3205cd0e5c180273a7614c861b1bb5b40b6b82e8/docs/Compiler_CI_2453.md) · [#2472 の PR 計測](https://github.com/wakairo/NewLang_Evidence/blob/0293a4c0a784cc1bc161f95fb34cd5c45cfe759b/archive/ci-2453/pr2472-72a004b4-attempt1.json)

## 第18回（#2136 issuecomment-8120826860、2026-12-27）
- Tの担当は規模の測定。道具は `archive/cycle18-scale/`（`stages.py`、READMEが入口）。1本目（PR 2587、`5c4acd41` と同じ `src/`）では、`book`、`sheet`、9行の `triple-6` が、関数の定義の検査で止まる。原因は同じ関数の検査のやり直し。結果は #2585 issuecomment-8121191832。
- 最後の版 `cdcd0c48`（PR 2588）: 公開しない半分を1回だけ流した。普通に書いた16本は、直した版で15本（公開8/8、非公開7/8）、書いたままで11本（5/8、6/8）。誤受理0。規模は `book`、`sheet`、`triple-6` を含めて全部通る。線の未達は `web` と `book` のメモリ。誤りの集合の非公開（2回目）は、演算子の形を除いて33/44。**普通に書いた物の公開しない半分は、使い終わった。次に独立の数が要る時は、新しい原本を使う。**
- 再帰の11本: Fの線が固まったので、中身と結果を `cycle18-recursion/` に公開した。スタックの大きさで止める `bc6f3afc` でも測り直した。

## 第18回の準備（#2585、2026-12-27）
- 集合は2つ。`archive/cycle18-errors/`（誤りが複数あるプログラム27本、112個、直す場所の正解つき）と `archive/cycle18-plain/`（普通に書いた16本）。非公開の半分は、共有フォルダの track-t-2585-private。どちらもREADMEが入口で、線もそこ。
- 候補ごとに流す物: `errs.py rounds`、`first.py`（公開と非公開）、`measure.py`、`byfn.py`、そして第17回の `triples.py` を `--errors=some` つきと無しで比べる（合否が漏れないこと）。
- 測った版: main 9f7aa67a と、Track Bの試作 b43baba。数は #2585 の issuecomment-8118096017 と 8118236702。
- Track Bの `544abfdc`: 公開で61/65、合否は不変、`sheet` に24秒（線は10秒）。探索の上限の `7695c701`: 普通の公開8本は2本のままで、診断もmainと同じ（この集合に探索の上限で止まる所は無い）。
- `f6790d66`（和、差、掛け算を足した版）: 普通の公開8本は2本のまま、関数では9から7に減る。誤受理0。[乱数の道具](archive/cycle18-arith) `arithrand.py` を足した。`matrix-1` の2番目は、この版から誤りではない。
- `c92df85f` と `6a94bd64`（入れ子のくり返しなど）: 普通の公開8本のうち7本。残りは `sheet`（枝の仕事の上限、約24秒）。誤受理0。[`nestrand.py`](archive/cycle18-arith) を足した。
- [再帰の割合](archive/cycle18-recursion): 題材40個のうち15個、案の形で足りるのは11個。再帰は「仕様の中、証明の下限の外」なので、今後の数は「含めた」と「除いた」を並べる（Cの裁定）。普通に書いた16本には再帰が無く、甘めの集合である。
- 再帰の11本をPankで書いて固定した（`archive/cycle18-recursion/PANK-SHA256`、中身は共有フォルダの track-t-2585-private/recursion-pank）。試作（探索の上限の担当）のcommitが来たら、`measure.py` で証明まで通る数とCの答えを数える。最初の測定の後に中身を公開する。Fの線が固定されるまで、結果をFに見せない。
- **公開しない半分は、Cの裁定で、直しがそろってから1回だけ流す（#2584 issuecomment-8118226730）。** 候補ごとに流すのは公開だけ。誤りの集合は `b43baba` で1回使ったので、次は「2回目、中身は渡していない」と書き、独立な測定と呼ばない。普通に書いたプログラムは、試作を全部合わせた版で1回だけ。独立な測定と呼ぶのは、Rが新しく書く40本だけ（Cの裁定、2026-12-27）。
- **教訓。** (1) 1回に1つの診断しか出ないコンパイラでは、関数ごとに切って流すと、止まる所が全部見える。(2) 仕様書だけを見て書いても、私の書き損じが16本中5本に出た。集合の「正しい」は、解釈器と参照の両方で確かめる。(3) `--errors=some` は大きいプログラムで1分かかる。
- 1つの式に演算子2つ以上は、#2560 で認めると決まった。その規則が入った版には `first.py ... precedence` を使う。

## 第17回（#2570、2026-12-27）

基点は main `a5341244`。どれも、候補の中身を見る前に固定した。
- **規模（#2567）。** 例5本と線は [道具](archive/cycle17-scale) `scale.py`（1つずつ、空いた機械で）、`grow.py`。線は10秒、1,024 MB、多段は1秒。mainは5本とも満たさず、きついのはメモリ。[固定](https://github.com/wakairo/NewLang_Compiler/issues/2567#issuecomment-8111159239)
- **機能3つまでの組合せ。** [道具](archive/cycle17-triples) `triples.py`（12,838本、約80秒）、`least.py`、`same_owner.py`、`scalars.py`。非公開の半分の形は共有フォルダの track-t-2570-private。[固定](https://github.com/wakairo/NewLang_Compiler/issues/2570#issuecomment-8111309181)
- **条項ごとの4列。** [道具](archive/cycle17-clauses) `clauses.py`（5秒）、`examples.py`。mainは版の中の99行中81行。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2570#issuecomment-8111552149)
- **PR 2566 の `3a81021b`。** 誤受理0。`joins.py` の種171で、mainの受理4本を失う（最小の例は `let v = y / u8(16); if (y < v) { x / v }`）。[報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8111566096)
- **現在地。** 統合版1 `a5229d62` はmainに入った（[結果](https://github.com/wakairo/NewLang_Compiler/issues/2570#issuecomment-8112926563)）。統合版2 `f134f9d2`（PR 2580）は「可」（[結果](https://github.com/wakairo/NewLang_Compiler/issues/2570#issuecomment-8113794978)）。誤受理0、条項の表は81から92行。証拠は [results](archive/cycle17-results)。
- **未達。** 規模の線は5本とも。`book` は `P13-BRANCH-WORK-LIMIT` で、上限を上げても11 GBを超えて止まる。PR 2577 は、乱数3,755本のうち3本を、通らない腕のために断る。§27.5 と §27.8〜27.9 は一部だけ（後者の例は `archive/cycle17-loops/return-parameters.nl`）。
- **未測定。** 10/34,990本と、上限を縮めた3本。
- **乱数の道具。** [生のバイト](archive/cycle17-raw) `rawrand.py`、[読んだ値の事実](archive/cycle17-reads) `readrand.py`、[持ち主とくり返し](archive/cycle17-loops) `looprand.py`。どれも模型で誤りを判定する。
- **教訓。** 乱数の道具は、誤受理が分かっている版で、見つけられるまで形を足す。`readrand.py` は、出口が2つとも `return` で同じ場所に書く形を足すまで、`0a88f9bd` の誤受理を1本も見つけなかった。
- **教訓。** 2つの参照の引数は、定義では別の場所として検査され、呼ぶ時に検査し直される。同じ場所を渡す呼出しまで書かないと、誤受理に見える。
- **教訓。** 候補が続けて来る時は、全部の比較を候補ごとでなく、統合した版で1回流す。
- **教訓。** 自分の「誤りの例」が本当に誤りかを、模型で確かめる。最初の版の組合せには、弱めても正しいままの例と、関数だけでは正しくない「正しい例」が混ざっていた。

## 第11回：loop、field、HeapArray の集合と、費用（#2509、2026-12-25）

基点は main `077e340f`。どれも、Track Pの候補より前に固定した。
- **1本目。** field 486対、loop 904対。[道具](archive/cycle11-loops-fields) `measure5.py`、2通りの書き方の比較は `spelling.py`。loopは、使う直前に確かめ直す対（G）を足したので、今のmainでも81対が証拠になる。
- **2本目。** `HeapArray` 568対と規則26組。[道具](archive/cycle11-heap-array) `measure6.py`、`rules5.py`。まだどのコンパイラでも動いていない。候補が出たら、貸出中の移動の診断の番号を `TARGET` に足す。
- **費用。** 候補ごとに `archive/cycle10-scale/cost.py main 候補`（命令数）。基線は `cost-077e340f.md`。128回の重なるspanは約9分かかる。
- **全件試験の時間。** runnerのCPUが毎回違い、EPYC 7763 は速い機種の約1.6〜1.9倍かかる。同じ機種どうしで比べる。[数字](archive/cycle11-ci-time)
- **PR 2512 の `a851b214`（1本目の最初の候補、入らず）。** loopとfieldの集合は誤受理0だったが、Cが、集合に無い形（`if` の腕の中のloop）で誤受理を見つけた。足した集合 `places` では960対中64件。`main` を空にする `uncalled.py` を通さないと見えない。loopの関係は第12回へ。
- **PR 2512 の `83200cf7`（loopの関係を除いた版）はTの集合で合格。** field 453/486、誤受理0、mainから減ったもの0、call/scalar 0.86。証明が「矛盾しない事実の組」を使う形に変わったので、`contradict.py` を足した（40,000件、誤受理0）。
- **PR 2511 の `e77ffc07`（2本目、HeapArray）はTの集合で合格。** 568対とも正しい側が動き、誤受理0。規則は26組のうち25組が証拠。乱数の変更でも0。1本目の集合はmainと同じ。命令数の差は1%以内。
- **教訓。** 「止まった」が、関数の定義で止まったのか、`main` の呼出しで止まったのかを分ける。`other stop` の列は必ず中身を読む。
- 候補が出たら: 公開と非公開（共有フォルダの track-t-2509-private）の両方、第10回以前の集合、`cost.py`。

## 第10回：関係の運び方とspanの引数（#2503、2026-12-25）

基点は main `5c5ecc33`。3つとも、Track Pの候補より前に固定した。
- **関係の13通り。** 115件。`8 - off` の関係はmainで4/13、直す対象は5通り。[道具](archive/cycle10-relations) · [結果](https://github.com/wakairo/NewLang_Compiler/issues/2503#issuecomment-8053061052)
- **spanの引数。** 400対（半分は非公開）と、置けない場所の14対。mainで動くのは直接の形だけで、公開28対・非公開24対。その誤りは全部、目的の検査で止まった。[道具](archive/cycle10-span-args) · [結果](https://github.com/wakairo/NewLang_Compiler/issues/2503#issuecomment-8053428637)
- **規模。** 範囲を渡す呼出しと、1,024要素までの読取り・書込み・写し。[道具](archive/cycle10-scale)
- **事実が、ある腕の中だけで本当な形。** 1,540対（半分は非公開）。mainの誤受理（#2493 で報告）を56件で再現した。第8〜9回の乱数集合には、この形が無かった。[道具](archive/cycle10-arm-facts) 計算の定義と範囲から漏れる形（Track Fの発見）を124対足した（`defs-*`、誤受理22件）。
- **直しの候補 `58cf238b`（PR 2504）。** 誤受理78件が0件。1万件余りのうち、結果が変わったのはその78件だけ。[記録](archive/cycle10-arm-facts/candidate-58cf238b.md)
- **統合版 `646175cd`（PR 2505）。** 誤受理0件、mainで動いた正しい例の減少0件。関数を通すspanの対は、訂正後の252対中234対が動いた。集合の69対は私の誤り（`Option` の中の弱めは仕様に無い）で、`corrections.tsv` に分けた。[件数](archive/cycle10-span-args/candidate-646175cd-counts.txt)
- 候補が出たら: `measure3.py`（公開と、共有フォルダの track-t-2503-private）、`rules.py`、`scale10.py`、第8回・第9回の集合の順に測る。
- **現在地（2026-12-25）。** 統合版は main `077e340f` に入り、測定は終わった。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2503#issuecomment-8056315440) · [Cの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2503#issuecomment-8056330309)
- **次の集合で足すもの。** (1) `loop` を `break` で抜ける形の、動く正しい側。今の616対は1対も動かず、証拠になっていない。(2) `Option<span<read,T>>::Some(書込みの範囲)`。Cの裁定で正しい書き方になった（実装は未対応）。
- **測り方の教訓。** 時間はこの環境で2倍近く揺れる。小さな悪化は `valgrind --tool=callgrind` の命令数で見る。正しい側が断られたら、compilerの不足と決める前に、仕様がその書き方を許すかを読む。非公開分の番号や理由は、公開へ保存する前に一覧から外す。
- 学んだこと: 正負の対を1か所だけ変えて作ると、「止まった」が証拠になるかを対で数えられる。判定器の「貸出は1つだけ」という思い込みは、mainの受理と仕様（`loan_write` は排他でない）を見て直した。集合を固定する前に試し測りをして、mainと食い違う例を読む。

## 第9回：規模の指標と新しい集合（#2494、2026-12-24）

- **規模の指標。** 15の軸で、最初に断られる大きさを測る（`scale.py`、約1分）。main `32df9c81` では、閉じた関数の呼出し5回、値の配列17要素、条件つきのリンク5本で断られる。 [結果](https://github.com/wakairo/NewLang_Compiler/issues/2494#issuecomment-8039102178) · [道具](https://github.com/wakairo/NewLang_Evidence/tree/2e101270a1a204e739eb9105a362a47db60bb9aa/archive/cycle9-scale)
- **新しい集合3,200件。** 範囲、計算、17要素以上、2万字までの長さ、くり返しの呼出し、2本以上の辺の責務、`loop` の持ち回り。A（本体）2,400、R（今回受理すると決めた規則1〜3）480、B（迷う形）320。列は足さない。 [公開分・判定器・測定器](https://github.com/wakairo/NewLang_Evidence/tree/36549e6631caa3a2ff5468dd9954d1814b7dded3/archive/cycle9-next-set) · [結果](https://github.com/wakairo/NewLang_Compiler/issues/2494#issuecomment-8040531104)
- **main `32df9c81` の基線（A）：正例native 公開307/600、非公開296/600。誤受理は全列で0件。** 断定した `semantic` で目的の検査に止まった危険な入力は145/600と146/600。
- **範囲の誤りは `precision` で止まるのが普通。** 「証明できない」という停止なので、安全な相手も同じ停止で断られる形では、止まっても検査の証拠にならない。形ごとの表で、正例の受理と並べて読む。
- 長い入力は、部品を1〜3種類に絞って作ると原因を分けられる。全部を混ぜると、どれか1つの未対応が全体を止め、長さの影響が見えない。
- 固定する前に基線を試しに測ると、集合の誤りが見つかる。compilerが断定した `semantic` と予定が違う例だけを読む。今回は誤りが2つ入った負例が見つかり、引き直した。
- **候補 `bffee6af`（PR 2500）：正例native（A）は公開398/600、非公開380/600。誤受理0件。** 基線で通った正例と、目的の検査で止まった危険な入力は、1件も失っていない。  [結果](https://github.com/wakairo/NewLang_Compiler/issues/2494#issuecomment-8049147166) 配列は256要素まで、閉じた関数の呼出しは64回まで。全CTest 1,720件（GCC Debug）は1周で失敗0件。残る停止は責務の合流と持ち回り。
- 第8回の集合は、同じmainで `95b2d561` と全件同じ。退行の検査に使い続ける。

## 次の乱数集合（#2481、2026-12-24）

- **3,200件を固定した。** 本体は正例1,200と危険1,200、範囲か迷う形は別の列に800。半分は公開、半分はIDとSHA-256だけ。 [公開分・判定器・測定・基線](https://github.com/wakairo/NewLang_Evidence/tree/ab1b132dacf1a267da6e973896968915ebaa2ecb/archive/cycle8-next-set)
- **main `3205cd0e` の基線（公開と非公開の合計、本体）：正例1,200件のうちnativeまで99件（8.3%）、誤受理0件。** 合流後に相関が要る正例480件は、受理0件。
- **「誤受理0」は安全の証拠として弱い。** 本体の危険な入力1,200件のうち、目的の検査で止まったのは116件（9.7%）だけ。残りの大半は、誤りより手前の精度不足や未対応で止まる。受理が広がるほど、危険な入力が初めて検査に届くので、候補ごとに測り直す。
- **統合候補 `b026fb8a`：正例nativeは公開552/600、非公開544/600。誤受理は両方0件。** 差は1.3ポイントで、偶然の範囲。例に合わせた修復の兆しは無い。目的の検査は520/600と511/600。残る停止の約9割は `P14-LOOP-CARRY`。 [結果](https://github.com/wakairo/NewLang_Compiler/issues/2481#issuecomment-8031877228)
- **直した統合版 `95b2d561`：3,200件すべて、診断コードと位置まで `b026fb8a` と同じ。** 主な数字は、断定した `semantic` で目的の検査に止まった件数（公開474/600、非公開469/600）。
- **`b026fb8a` には、この集合が見つけなかった誤受理があった**（Fが別の形で発見、 [#2467](https://github.com/wakairo/NewLang_Compiler/issues/2467) ）。直した版との差が0件なのは、集合がその形を含まないためで、直ったことの証拠にはならない。
- **次の集合に足す形（C、2026-12-24）：** 2本以上の辺で責務を合わせる形。確保の失敗を関数から返す、エラー時に別の責務を返して抜ける。長さの違う例も入れる（選んだリンクがあると、約14,600字から正しい入力も断られる。今の集合は6,000字以下なので見えない）。
- 隠した原本、生成器、seedはTrack Tが非公開で保管する。測定は `measure.py` で半分あたり約6秒。
- 生成器には自分の誤りが入る。判定器を別に書いて食い違いを1件ずつ見ると、周回をまたぐ誤りの見落としが見つかった。

## 見逃した5件の再投入（第8回、2026-12-24）

- **5件とも、通常PRの選択（GCC Debug、1,037件）で検出した。** main `3205cd0e` に1件ずつ入れ、対応する試験が故障を理由に落ちた。対照は失敗0件。追加の試験は不要。検出する試験を固定した後の確認なので、検出率には数えない。 [#2453 の結果](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8021493506) · [証拠と手順](https://github.com/wakairo/NewLang_Evidence/tree/01660b6e0b7426b268397c320662088c15134cca/archive/cycle8-ci-refault)
- 12、31、32、38を止めるのは、それぞれ試験1件だけ。31（`p1984_callee_field_copy`）と38（`p2029_post_write_octet`）は固定枠だけが選ぶ。外すと見逃しが戻る。
- **12は確保失敗ではなく、参照の保持の失敗を無視する故障だった。** 確保500回を1回ずつ失敗させても、正常版と同じ `P3-OUT-OF-MEMORY`。参照数が上限に達したときだけ成功を返し、終了処理で解放済みを読む。上限は `SIZE_MAX` なので、通常の入力では起きないと推論した。故障を記録するときは、行だけでなく、何の失敗を無視するのかまで書く。
- 故障の再投入は、ビルド済みのtreeを写して同じパスに見せ、差分だけ作り直すと、1件2〜3分で済む（`case.sh`）。

## CI切替えと第7回の記録（2026-12-23〜24）

- **必須CIの切替え [#2461](https://github.com/wakairo/NewLang_Compiler/pull/2461) がmain `103c058d` に入った。** 通常のPRは候補、main・手動・`ci-full`・`.github/` の変更・変更を特定できない時はFull。必須の8名とrulesetは変えていない。
- 規則は [Compiler_CI_2453.md](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/docs/Compiler_CI_2453.md)、試験を選んだ理由は [ci/minimum](https://github.com/wakairo/NewLang_Compiler/tree/103c058dc362e74732f79d1f86017387973bcdb5/ci/minimum) が正本。
- **第7回の基点 `103c058d` の Full は必須8件、全16 job が成功。** 両 run とも attempt 1。2026-12-23 20:38:10 UTC の workflow 作成から最後の必須チェックまで **36分15秒**、全 job の runner 時間の和は **4時間42分21秒**。Production は経過22分52秒、runner 35分10秒。失敗 job は0件。全2,391 `.nl` の照合は GCC 4.78秒、ASan 32.84秒。 [必須結果と所要時間](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703) · [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/51432770927) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/51432770974)
- **通常 PR の登録監査。** 同じ基点で `src/` だけを変えるパス入力に現行の選択を適用。履歴上の5件に対応する既存登録は GCC Debug で5件とも固定枠に入り、短い3件は自動選択でも入る。UBSan と ASan は自動選択で3件。`tests/p1984/` と `tests/p2029/` の変更パスを与えると両構成で残る2登録も追加される。5/5 は登録選択の結果で、採用前の検出実測は19/20と35/40。 [選択の内訳](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703)
- **見逃し12の資源状態。** 第8回で測定した（上の節）。
- **最初の通常機能 PR #2470。** Draft の固定 HEAD `5377f2cf6e3c21eb0f9ee04bd9470cf09aa9f762`、両必須 workflow は attempt 1 の `PR` 範囲。2026-12-23 22:44:41 UTC 作成から 22:51:25 UTC の GCC Release 完了まで **404秒（6分44秒）**。必須8件と実 job 16件がすべて成功し、skip・失敗・cancel 各0件。子と集約を含む runner 合計 **1,965秒（32分45秒）**。Production は134秒、231 runner秒。GCC Debug は1,038登録が成功し、旧見逃しに対応する5登録も実行・成功した。 [#2453 実測](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703) · [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/51456233605/attempts/1) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/51456233601/attempts/1)
- **統合 Draft #2471。** 固定 HEAD `9a483d431f39f4a5675724f19b1f47f875be832e`、checkout merge `d9e1b6629686e4d1af508633adcf233a0351d0b0`、同じ tree `00b323a063e6bbb7e70a0659cbdf1a2ed89ff0a3`。両必須 workflow の attempt 1 は `PR` 範囲で、必須8件と実 job 16件がすべて成功。skip・失敗・cancel 各0件。2026-12-23 23:53:33 UTC 作成から 23:58:56 UTC の GCC Release 完了まで **323秒（5分23秒）**、runner 合計 **1,729秒（28分49秒）**。Production は107秒、191 runner秒。GCC Debug は1,041登録が成功し、旧見逃しに対応する5登録も実行・成功した。 [#2453 実測](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703) · [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/51467738824/attempts/1) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/51467738927/attempts/1)
- **統合後の main Full。** #2471 のマージcommit `8b52bf68245183f78925d92160229515ab632514`、tree `00b323a063e6bbb7e70a0659cbdf1a2ed89ff0a3`。両 push workflow の attempt 1 で、全11実行側 job のログが同じ SHA と `Full` を示し、必須8件・全16 job が成功。skip・失敗・cancel 各0件。2026-12-24 00:15:23 UTC 作成から 00:50:02 UTC の最後の集約まで **2,079秒（34分39秒）**、runner 合計 **18,066秒（5時間1分6秒）**。GCC/ASan 各2,399 `.nl` の照合は4.10秒/48.67秒で成功した。 [#2453 実測](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703) · [集計JSON](https://github.com/wakairo/NewLang_Evidence/blob/15a320381adaffa38bd7eaa89ed1fcc7bba0cf37/archive/cycle7-ci/main-8b52bf68-attempt1.json) · [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/51471216686/attempts/1) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/51471216719/attempts/1)
- **Draft #2472。** 固定 HEAD `72a004b4eddba18a4d42a38ae726e4489d070d25`、base `8b52bf68245183f78925d92160229515ab632514`、checkout merge `9f50902979fa4f3badb5a7e0239ba8dfadd1821d`、tree `06df061226022df7b36ff8b3bebbe0dc88e089bb`。両必須 workflow の attempt 1 は `PR` 範囲で実行され、必須8件と全16 job が成功。skip・失敗・cancel 各0件。2026-12-24 03:08:34 UTC 作成から 03:17:05 UTC の GCC Release 完了まで **511秒（8分31秒）**、runner 合計 **2,061秒（34分21秒）**。Production は114秒、212 runner秒。GCC/ASan は各2,401 `.nl` 照合成功。 [#2453 実測](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703) · [集計JSON](https://github.com/wakairo/NewLang_Evidence/blob/0293a4c0a784cc1bc161f95fb34cd5c45cfe759b/archive/ci-2453/pr2472-72a004b4-attempt1.json) · [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/51497687894/attempts/1) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/51497687882/attempts/1)
- #2449（PRの結果をmainへ引き継ぐ判定）は終了し、codeも消した。

## #2453 必要十分の最小（2026-12-23 採用）

### 基準

仕様の観測単位ごとに直積から組を作り（強さ2か3）、担当の試験を1つずつ割り当て、過去の失敗と隠した不具合で足りない所を足す。**「最小」は件数ではなく時間で数える。** 短い試験を減らしても速くならず、見逃しだけが増える。だから0.2秒未満は全部流す（GCCで1,005件、合計33秒）。厳密な最小の証明は要らない。残す試験に理由が1行あればよい。

### 検出力を上げたのは、組の数ではなかった

| 判定 | 結果 | 分かったこと |
| --- | --- | --- |
| Tの最初の自己評価 | 30件中30件 | 検出する試験を知って選んだので、独立の証拠にならない |
| Cが隠した18件 | 10件 | 仕様の組だけでは、実装の内部の境界を拾えない |
| Tが無作為に作った新しい30件 | 29件 | 全 `.nl` の終了コードと先頭診断の照合が、24件を検出した |
| Cが `src/` の行から抽選した44件 | 最初の20件中19件、全体40件中35件 | 採用前の見逃しは5件。対応する既存登録3件のGCC時間は各0.01秒 |

- **全 `.nl` の照合（`corpus.tsv`）が最も安くて強い。** GCCで約4秒、ASanで約45秒。ただし生成Cの値は見ないので、値はnativeの試験が担う。
- **成績は、試験を足す前の数字で書く。** 足した後の「全部検出」は育成の結果で、検出力ではない。
- 時間の記録が無い試験は、新しい試験とみなしてPRで流す。初めの版では、PRで足した試験がそのPRで動かなかった。
- 候補の採用で、選び方の誤りは「検出の遅れ」になる。mainのFullだけが見つけた不具合は、最小例を1つ足し、発見したrunと原因を記録する。

[T再判定](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-7995172453) · [C判定](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-7997581368) · [過去の失敗の集計](https://github.com/wakairo/NewLang_Evidence/tree/8b915455241cffc2908f542c306b257127c23ff3/archive/cycle6-ci-tiers)

## #2442／#2449 CIの費用（2026-12-22〜23）

- 当時の必須CIは、1回で約3.7時間分のrunnerを使い、約48分で終わった。変更の大きさとは関係が無く（順位相関0.02）、文書だけのPRも同じだった。
- 確保失敗を順に起こす試験（oom・rollback・fault）が、全試験時間の61%を占めた。
- 公開リポジトリなので標準runnerは無料。害は費用ではなく待ち時間で、同時20件の上限を超えたときに出る。5分を超えて待ったPRは217件中11件。
- mainがPRの結果を引き継げるのは89件中84件だったが、速くなる効果は小さく、採らなかった。**測ると「できる」と「する価値がある」が分かれた。**

### 数え方の落とし穴

- 失敗したjobだけ再実行すると、APIは動かしていないjobもattempt 2に写す。`started_at` が `created_at` より前の行を除く。
- 実行機は、同じ試験でも最大約1.7倍の差がある。版の比較は同じ種類の実行機で行う。UBSanの43分と73分の差は、GCCの版ではなく実行機だった（版の差は約1%、比較できたのは1組）。
- 遅いjobは、手順ごとの時刻を先に見る。パッケージの取得だけで50〜67分かかった例がある。今は `.github/apt-install.sh` が120秒で打ち切り、別の配布元でやり直す。遅い実行機での効果は未確認。
- jobの「成功」は、判定の成功ではない。#2449 の最初のmainは、jobは成功、中身は「判定不能」だった。summaryまで読む。
- 新しい試験は、通常の所要時間を上限の6割以下にする。中で並列に走る試験は、CTestに `PROCESSORS` を申告する。

[費用の結果](https://github.com/wakairo/NewLang_Compiler/issues/2442#issuecomment-7971305972) · [引継ぎの結果](https://github.com/wakairo/NewLang_Compiler/issues/2449#issuecomment-7983518484) · [道具と生データ](https://github.com/wakairo/NewLang_Evidence/tree/ea3149513e5d6f4c31af3a1cf9b38c36a52cd8a7)

## compilerの計算量（main `151ddf83` で測定）

- CHECKの命令数は、400段から800段で、算術が段数の約2.2乗、代入が約2.6乗で増える。算術800段で約2.3秒、メモリは15 MB以下。
- 計算量は、両方の版が受理する入力で比べる。拒否されると途中で終わり、速く見える。
- 作業環境の時間は11〜24%ばらつく。伸び方は `valgrind --tool=callgrind` の命令数で確かめる。

## GCCの版（#2443、[#2446](https://github.com/wakairo/NewLang_Compiler/pull/2446) で採用）

- **サポートするのは14.2以降。** 古い版は、生成Cの先頭3行の `#error` とCMakeで止まる。
- 原因は [GCC PR 114207](https://gcc.gnu.org/PR114207)。最適化が書込みを見落とし、値が変わる。12.3、12.4、13.1〜13.3、14.1が誤り、12.5、13.4、14.2、15.3、16.2は正しかった。Ubuntu 24.04の `gcc-13` は未修正。
- 値の違いが出たら、`-fno-ipa-modref` を付けて比べると、この不具合かを切り分けられる。
- **CIの版を上げても、利用者は守られない。** 利用者は自分のGCCで生成Cをコンパイルする。だから出力側で止める。
- 生成Cを書き出す経路は10か所ほどある。経路を足したら先頭に `NL_C17_GCC_VERSION_GUARD` を置く。漏れは試験 `p2443` が見つける。

[調査と再現例](https://github.com/wakairo/NewLang_Evidence/blob/236d7cf0023c65f34a1c483a6643ad3cf799a3f3/gcc-pr114207/README.md)

## 第16回（#2558、2026-12-26）
- 基点は main 56c8f060。順は、集合の固定（issuecomment-8096191921）、伸びる配列と使用頻度（8096604347）、差分の表（8096647764）、候補の測定。
- 置き場所: `archive/cycle16-sets`、`cycle16-grow`、`cycle16-use`、`cycle16-gaps`。非公開の半分は共有フォルダの track-t-2558-private。
- G7 を見つけた（腕の中で、変換の結果から struct を作るとCにならない。#2557 issuecomment-8096127706）。`arms.py` で追う。
- 候補を流す順は、固定した集合、第15回の線、既存の全部の前後比較。
- **現在地。** 統合版 `39cb9c73`（PR 2562、#2557 は入っていない）は、「失う受理は0」だけ未達、ほかの線は合格。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2558#issuecomment-8101225963) 。証拠は `archive/cycle16-results/`。誤受理0、CにならないCHECK通過 64→58、時間は受理0.62倍。
- 未達の中身: 腕と割り算を通る乱数（`cycle16-limits/joins.py`、種2と3、90,000本）で、mainの受理34,990本のうち10本を断る。10本とも、断られた計算は実際には通らない腕の中（65,536組で確認）。Cの裁定は、未達と書いて入れる（#2554 issuecomment-8100035371）。次の回の宿題は #2538。
- **教訓。** (1) 証明の探索を変える候補には、比較だけの集合（`noise.py`）では足りない。値が腕と割り算を通る `joins.py` を必ず足す。一度「採れる」と書いて取り消した。(2) 新しい乱数の道具は、後退があると分かっている版（`e72a2447`）で、後退を見つけられるまで本数を増やしてから使う（3,000本では0、30,000本で11本）。(3) `mutate6.py` の N は1本ごとの回数。全体の本数と間違えると終わらない。(4) `quantiles.py` の3つ目の引数は出力先。忘れると、最初の集合のファイルを上書きする（一度 `defs-public.jsonl` を壊し、履歴から戻した）。

## 第15回（#2548、2026-12-26）
- **現在地。** 統合版 `26e6c8cb`（PR 2551）は固定した集合で合格。誤受理0、後退0。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2548#issuecomment-8094119968) 。証拠は `archive/cycle15-results/`（READMEが入口）。集合と線は[本文](https://github.com/wakairo/NewLang_Compiler/issues/2548#issuecomment-8091886371) 、差分の表は[直した表](https://github.com/wakairo/NewLang_Compiler/issues/2548#issuecomment-8092309367) 。mainに入ったら、版の中で残る行を数え直す。
- 測る順: `identical.py` で前の集合（`shapes` が一番重いので最後に）、`measure6.py` と `uncalled.py` で `ret`、`styles.py` で `styles` と `old`、`opaque.py`、`toc.py`、`rules_ret.py`、`quantiles.py`、`lost.py`、`../cycle15-gaps/left.py`。非公開の半分は、共有フォルダの track-t-2548-private。
- **教訓。** (1) 受理された物は、必ずCにして組み立てる。結果を `assert` で確かめる試験だけだと、Cの書き手が見つからない短い物を見逃す。(2) 「断られた数」は、使っている機能で分けてから原因と呼ぶ。`main` の名前の209本は、ほとんどがDeferredの `LiveTail` だった。

## 第14回（#2535、2026-12-26）
- **現在地。** 統合版 `e0939c0e`（PR 2541）は固定した集合で合格。誤受理0、後退0。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2535#issuecomment-8088578542) · 証拠は `archive/cycle14-results/`。必須CIへの提案（405本）は `archive/cycle14-required-ci/`、[本文](https://github.com/wakairo/NewLang_Compiler/issues/2535#issuecomment-8088734724)。Cが2つとも採用し、[PR 2542](https://github.com/wakairo/NewLang_Compiler/pull/2542) の `80b5fbbb` は main `3ec29202` に入った。#2535 は完了、残件は #2538。
- 固定した集合は `archive/cycle14-sets/`（READMEが入口）。非公開の半分は、共有フォルダの track-t-2535-private。
- 毎回の後退の確認は、`verdict.py` より `same_output.py` が良い。判定、診断、生成Cが同じなら、前の集合の実行結果をそのまま使える。
- 時間は `quantiles.py`（`REPS=2 EVERY=4` で約5分）。機械が空いている時に流す。
- **教訓。** (1) worktreeごとに `FETCH_HEAD` は別。別の所でfetchした後は、commitのhashでcheckoutし、`git rev-parse HEAD` を見る（一度、古い版を測り直していた）。(2) 新しい構文の集合は、固定の後に試作で綴りだけを確かめ、直した所と時刻を書く。(3) 仕様が「実行時に止める」とする形を、CHECKの拒否として期待しない。

## 第13回（#2528、2026-12-26）
- 固定した集合: `archive/cycle13-consistency/`（判定の一貫性と、診断の行）。候補ごとに `consistency.py`（functions と callers）、`lines.py`、`hosts.py` を、公開分と非公開分（共有フォルダの track-t-2528-private）で流す。
- 毎回測り直す物: 入れ替わる2つの状態の72対（cycle12-loops の shapes、`place` が two states that swap）と、一括コピーの63対を**分けない**まま（cycle12-copy、分ける前284/347、分けた後347/347）。報告は「見分けた／別の所で止まった／証拠なし」の3つ。
- **現在地（2026-12-26）。** 統合版 `4d83a10d`（PR 2532）は固定した集合で合格。誤受理0、減った受理0。入れ替わる72対は69、0、3（見分けた、別の所、証拠なし）、くり返し3,219対は2,594、61、564。乱数80,000件では、mainが受理した234件を断る（動かない所か、いつも同じ側に決まる条件がある物だけ）。CHECKの時間は集合全体で1.40倍。[結果](archive/cycle13-results)
- 候補の後に足した道具: `swapfuzz.py`、`oneside.py`、`times.py`、`slow.py`、`mutdef.py`。次の回では、候補の前に固定した集合と区別する。
- 評価器は `judge7.py`（swap、byte、`export(c)` の印、LiveTail を足した）。
- **教訓。** (1) 断られるのは「同じ範囲の2つの要素を `swap` する関数を、要素1つの配列で呼ぶ」形だけ（17個全部）。`replace` と `store` で書くと通る。(2) 診断の行は関数の名前の順で変わる。`main` より前の名前なら原因の行、後なら呼出しの行。(3) 値が違うと出たら、まず自分の期待値を疑う（今回の9件は、別の版の結果を期待値にした私の誤り）。

## 第12回（#2517、2026-12-25）
- 固定した集合は2つ。`archive/cycle12-loops/`（くり返し 1,355対）と `archive/cycle12-entry/`（Cからの入口 149宣言、2,082対）。非公開の半分は、共有フォルダの track-t-2517-private。
- くり返しの候補では、第11回の904対と960対、今回の1,355対を流し、**どれも `uncalled.py` を必ず通す**。`mutate6.py` は今回の集合にも使える。
- 入口の候補では、COMMAND を決めて `run_entry.py` と `rules_entry.py`。README の「文の読み方」5つが、確定した文と合うかを先に見る。
- 後退の確認: 第10・11回の集合、`contradict.py`、`cost.py` の7入力（main 4be6b586 の木は e77ffc07 と同じなので、`cost-e77ffc07.md` が基準）。
- **現在地（2026-12-25）。** `93776a1f`（PR 2521）と `ba224ea3`（PR 2522）はTの集合で合格。誤受理0、mainから減ったもの0。[結果](archive/cycle12-results)
- 足した道具: `loopfuzz.py`（loopの乱数、答えは65,536通りの計算）、`same_output.py`（生成Cがmainと同じなら、実行し直さなくてよい）、`split_main.py`、`loop_copy.py`。
- **教訓。** (1) 試験の `main` に呼出しを約50回並べると、機能と関係なく経路の上限で断られる。6回ずつ関数に分ける。(2) `mutate6.py` の `accepted unsafe` は必ず中身を分ける（今回の87件は、実行時に失敗する `assert` だけだった）。(3) 乱数の道具は、前回誤った版（`a851b214`）で誤りを見つけられるまで形を足してから、候補に使う。
- 残り: 入れ替わる2つの状態のloopは、受理する版が出るまで証拠が作れない。

## 第19回（2026-12-28 1時〜9時 JST、#2591）
- 道具と線は `archive/cycle19-scale/`。`calls.py`（多段、再構成）、`owner.py`（オーナーの9行の原本）、`grow.py`（増え方、4倍で6倍まで）、`mix.py`（再帰、数える、二分探索、入替えの乱数）、`r40.py`（独立の40本）。
- main 73012644: calls 58/96、40本は25。再帰の候補 4dc06c10: 40本は32、誤受理0、乱数4,000本で失う受理0。
- PR 2594（多段、5250e275）: 9行の原本が合格、136本は期待どおり、失う物0。PR 2593（数の関係、aea0840e）: 40本は37、mainが通す15本を失う（`lost-aea0840e/`）。#2591 issuecomment-8127427030。
- 失う物を見つけたのは `cycle18-arith/nestrand.py` と `cycle17-triples/triples.py` だけ。候補ごとに必ず流す。
- 第19回の終わり: 採用は再帰と多段の呼出し（main 64ecc574）。数の関係（PR 2593、最後の版 138c6f5c）は、初めて流した乱数で正しい物を2本失い、第20回の先頭へ。使っていない乱数を毎回1つ足すと、担当が直しに使った集合では見えない物が出る。次は seed 75 から。

## 第20回の準備（関数の要約、#2596、2026-12-28）
- 集合と道具は `archive/cycle20-summary/`（READMEが入口）。割合の分母は main 64ecc574 で固定。取り置きの種は共有フォルダの `track-t-2596-private/`（T以外は開かない）。段Aの版が決まってから1回だけ使う。

## 第20回（2026-12-28）

- 集合は `archive/cycle20-sets/`（READMEが入口）。取り置きの種は2組（A、B）で、1つの版に1組だけ使う。場所は共有フォルダの `track-t-2598-private/`。
- mainは、`bool` に入れた簡単な条件をもう通す。通さないのは「2つのうち片方は終わっていない」で、直に書いても断る。
- **締め。** 最後のmainは `8df83439`。表は #2598 issuecomment-8141284311、元の出力は `archive/cycle20-sets/results/8df83439/`。公開ずみの80本は66から78本、失う物0、誤受理0。未達は、断る時間の2組（能力を混ぜた乱数2.36倍、第18回の悪い原本2.93倍）。
- **第21回へ。** 段C（PR 2606）の最初の版 `aa36b054` は、正しい9行の関数を1つ断る（`archive/cycle20-summary/results/aa36b054/lost-h2.nl`）。Pの説明では、要約のための仕事が、プログラムの仕事の上限に数えられていた。直した版は `3d7ab349` 。後の `85f344d7` を測った（#2596、`results/85f344d7/`）：41,357本と `nearlimit.py`（上限の近くまで働く関数の乱数）で失う物0。約400行を超える一部の関数はmainの1.4〜1.9倍で、縮めた例は `slow-cut.nl`。取り置きの種はA〜Eとも使用ずみなので、新しく作る。

## 第21回（2026-12-28〜、#2615）

- 集合と道具は `archive/cycle21-sets/`（READMEが入口）。1つの版は `five.py`（約17分）、`nearlimit.py`（毎回新しい種）、形ごとの乱数（`places.py`、`entry.py`）で見る。
- 時間の線は、重い関数を1本ずつ、ほかを止めて測り直してから言う。`five.py` の「1.2倍超」の一覧の重い物も、報告の前に静かな時に測る。段C（PR 2606、`321afcc1`）では、書きかけの `r19-L01-352` の1.24倍を、mergeの後で確かめた。
- 採用: #2613 の直し（PR 2617）、段C（main `456acfdc`）。PR 2619 の `4f8f814a` は、来ない腕の中の数の誤りで、通る物を失った（Fが見つけた。Tの固定の集合には無い形。道具は `f2619/deadarm.py`）。
- 採用（続き）: PR 2618（main `3d03d2dd`）、統合版 PR 2620（main `8d58c902`、`src` は測った `32368e15` と同じ）。PR 2619 の `73cdf4f5` は、モデルが書いた途中の75版の断る時間が1.17〜1.21倍で、直しを待つ。PR 2622 の `45c86638` は、統合版と合わせるとCの生成が止まる（`relies.py` で見つけた）。
- **集合の正解の訂正。** `limits/words` の確かめの無い側は、正しいプログラムだった（`line` は `at` と一緒にしか増えず、範囲の長さは `PTRDIFF_MAX` まで）。「誤り」と決めた物は、値の範囲まで手で確かめる。
- 締めは `closing.sh OLD NEW SETS CORPUS OLD.tsv OUT`。

- **締め（2026-12-29、最後の候補 `fb131b48`）**: 表は #2615 issuecomment-8166676068（`archive/cycle21-sets/results/fb131b48/closing.md`）。失う受理0、誤受理0、通る物0.42倍、断る物0.72倍、モデルの75版 764→289秒。4題はTの環境で10秒以内（L01とB35は余裕なし、Fの環境では超えた）。
- 採用: PR 2619（`83b33754`）、2622（`356bddf3`）、2623（`6044c573`）、2624（`e0247fe8`）。
- **見落としの記録。** PR 2620 を `--check` だけで比べて「可」とした。`--check` が通すのにCにならない物が残っていた（PR 2623 で直った）。以後は `checkemit.py` を必ず流す。
- 残り: 断る時間（要約の道で本当の誤りが見つかっても、最初から検査し直す）、30秒を超えるモデルの3版、診断が場所を指す割合67%。
- 数えるpatchが新しい版に当たらない時は、自分で直さずPに頼む（実装を読まない決まり）。

## 第22回の公開回帰基線

- 固定基線は `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`／tree `f8bd437951551cc14740572808b235bf7a529897`。GCC 14.2 Release frontend-only。公開43,269本のLISTと全件SHA-256、公開R40の40本の再展開と正常20本の独立オラクルを照合した。 [固定資料と手順](https://github.com/wakairo/NewLang_Evidence/tree/ea8f23322062613cf0fcdd9a7d8a2ec60e0ebad9/archive/cycle22-t/baseline-preflight)
- 公開R40は正常・変更後20本中19本が両CLIで受理され、19本ともstrict C17/native実値・確保解放が一致。V07は両CLI `P3-RESOURCE-LIMIT` 行435。本来の拒否20本は両CLIで拒否、先頭エラー行は各18/20。本体の受理比較と編集途中の観測を別々に記録する。 [#2625](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8172258602)
- 公開43,269本の両入口の計測は2026-12-29 02:22:31→02:57:13 UTCの **34分42秒**。CHECK 19,017受理、C生成18,511受理、真正負例134本は両入口とも拒否。前回公表CHECK合否と差0。2 workerでwall和は1,869.30秒／2,067.90秒、CPU和1,453.41秒／1,641.19秒、最大RSSは各1,220.4 MiB。 [行別実測](https://github.com/wakairo/NewLang_Evidence/tree/52139c1ca6819364c99c9493bc723638cb6585b3/archive/cycle22-t/baseline-public)
- 集計差506行は基線既存で、実行入口のない実行C17経路373（呼出し解決290、入口確認83）、公開入口のないCライブラリ経路129、規則外の `main` 署名4。候補との比較は入力キーとSHAを合わせ、基線既存の差・新規の差・解消を記録する。先行比較では公開R40と編集途中1,420本を、全件と同じモードで測れる。 [両入口の台帳](https://github.com/wakairo/NewLang_Evidence/blob/52139c1ca6819364c99c9493bc723638cb6585b3/archive/cycle22-t/baseline-public/entry-ledger.json.gz)
- 準備資料12点・169,900 bytesと全件資料8点・3,331,542 bytesは、それぞれ別の新規GitHubクローンで実ファイル全件照合済み。非公開モデル途中版はこの公開分母に含まれない。 [Tの公開報告](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8172258602)

## 第22回の先行候補を固定した回帰と追加対照

- 基線 `fb131b48` と先行候補 `c222b1a9` を公開43,269本の同じ入力SHAで照合。両CLIの合否、終了コード、先頭診断、C出力有無の変化は0件。正しく拒否すべき134本は両CLIで全件拒否。CHECK受理19,017とC生成受理18,511の差506件は全件基線の台帳と一致。編集1,420本を先に実測し、残り41,849本は31分48.106秒で完走した。 [全件と版の固定](https://github.com/wakairo/NewLang_Evidence/tree/d92980f2217a834c9a9fdda696ec08b81beff04c/archive/cycle22-t/candidate-preflight)
- 公開R40は両CLIで基線と同じ合否と初診。受理19本のstrict C17/native実値・確保解放は全件一致。本来の拒否20本は両CLIが拒否し、V07は両CLIで `P3-RESOURCE-LIMIT` 行435。 [R40と編集途中](https://github.com/wakairo/NewLang_Evidence/blob/d92980f2217a834c9a9fdda696ec08b81beff04c/archive/cycle22-t/candidate-preflight/README.md)
- 2 workersの全件測定のCPU総和はCHECK 1,453.411→1,692.048秒、C生成1,641.194→1,891.077秒。ピークRSSは各約1,250,000KiB。重い拒否 `r20-L1-403-12` の2版交互測定ではCPUが+46〜50%。Pの3版対照と、全件完走後にTが行った3版対照では正逆で増減が分かれた。Tの追加対照のCPU中央値は基線20.938秒、`c222b1a9` 20.554秒、試作 `d6df8a71` 22.536秒。全6回で先頭 `SPAN-ELEMENT-BOUNDS` 行404、major faultsとcgroup throttleは0。 [追加対照の個票と方法](https://github.com/wakairo/NewLang_Evidence/blob/d92980f2217a834c9a9fdda696ec08b81beff04c/archive/cycle22-t/candidate-preflight/HEAVY_CHECK.md)
- 先行回帰の21点、3,199,363 bytesをGitHubからの新規クローンで照合し、解凍後の43,269行とR40の40行もSHA-256が一致した。Cは試作を保留した。統合候補の追加照合はCの固定HEAD指定を待つ。 [manifest](https://github.com/wakairo/NewLang_Evidence/blob/d92980f2217a834c9a9fdda696ec08b81beff04c/archive/cycle22-t/candidate-preflight/SHA256SUMS.tsv) · [#2625](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8172258602)

## 第23回の公開原本と固定CI

- #2629 HEAD `56bbd418724dc7d40636aac87a86bb4fe2e93918`／tree `f717033ed1e2bf746b0bc2a06ac400ab76ff886f`。基線 `ec0fd296`。公開R40の入力SHA-256を照合し、両入口で19→20受理。V07が資源上限から受理になり、候補の受理20件は全件strict C17/native実値・確保解放が一致。拒否20件は両入口で同じ判定と先頭診断。G07は14確保・14解放、V07は18・18、B19は `FIELD-STALE-BASE` 行496。 [局所回帰の個票](https://github.com/wakairo/NewLang_Evidence/tree/8fadd5a3293751293b25eb753046bcda8427d6f7/archive/cycle23-t/pr-2629)
- 無変更S30原本は基線の両入口の拒否から、候補の通常CHECKとC17受理へ進んだ。strict C17 O0/O2で4欄と期待文字列のassert、3確保・3解放が一致。候補の `--audit-summaries` は終了3で、先頭 `USIZE-ADDITION-PRECISION` 行72と `PROOF-SEARCH-LIMIT` のopenが残った。 [通常とauditの観測](https://github.com/wakairo/NewLang_Evidence/blob/8fadd5a3293751293b25eb753046bcda8427d6f7/archive/cycle23-t/pr-2629/README.md#公開r40とs30原本)
- 固定HEADの必須8/8、実ジョブ16/16が初回成功。合成checkout `5f9c51c3` は親の基線／候補と候補treeを照合。両CIに通常PR範囲とprefix `p2557`・`p2584`・`p2596` の証拠がある。必須の作成から最終jobまで783秒、実ジョブのrunner秒の和4,066。早期2構成も成功。 [CIの個票と実ログ](https://github.com/wakairo/NewLang_Evidence/tree/8fadd5a3293751293b25eb753046bcda8427d6f7/archive/cycle23-t/pr-2629)
- 必須外のTrack T run `52462222847` は、同じcheckoutと選択範囲で6/6成功。経過1,274秒、runner秒の和3,371で、15分条件を374秒超えた。最終はTrial ASan。必須・局所照合13点264,668 bytesと試行4点27,386 bytesを、それぞれ新規クローンで復元し全件のサイズとSHA-256を照合した。 [完了した試行](https://github.com/wakairo/NewLang_Evidence/tree/f37e0b7b44eb4b62abbeda1c23b29ad55bc11032/archive/cycle23-t/pr-2629-trial) · [公開報告先 #2596](https://github.com/wakairo/NewLang_Compiler/issues/2596)

## 第23回の採用後CI

- #2629採用直後の実main `7386181f`／tree `f717033e` は、push `52466158829`・`52466158827` で必須8/8・実ジョブ16/16成功。11 workerのcheckoutは実main、範囲はFull。作成から最終jobまで2,043秒、runner秒の和16,283。 [先行mainのFull証拠](https://github.com/wakairo/NewLang_Evidence/tree/2b3c204961ec0ad8b4b8aad97cad6e4cde5596f2/archive/cycle23-t/post-2629-ci)
- #2630の台帳修正HEAD `94e8be91` は、実main `7386181f` を第一親に持つ合成 `e138a930`／tree `a8bbd7ef` をcheckout。必須 `52468159434`・`52468159413` は通常PR範囲、8/8・実16/16成功、938秒・3,696 runner秒。GCCとASan a1の入力一覧は各3,017件成功。早期は2/2。必須外Track T `52468159430` は6/6成功、経過1,314秒・3,033 runner秒で15分条件を414秒超過した。 [最新PRと非必須試行](https://github.com/wakairo/NewLang_Evidence/blob/2b3c204961ec0ad8b4b8aad97cad6e4cde5596f2/archive/cycle23-t/post-2629-ci/README.md#2630の台帳修正headと通常pr-ci)
- 旧stackedでは台帳未登録の8パスで失敗した。mainへの付け替え直後の再開では、APIが現在のbaseを表示する間に実ログのcheckoutは旧合成 `c8073630` を示し、必須の範囲はFull。参照安定後の再開ではmain親の `42061294` とPR範囲を確認した。先行main、最新PR、旧実行の履歴9点492,190 bytesは新規cloneで全件照合した。 [再開履歴と台帳照合](https://github.com/wakairo/NewLang_Evidence/blob/2b3c204961ec0ad8b4b8aad97cad6e4cde5596f2/archive/cycle23-t/post-2629-ci/HISTORY.md)
- #2630採用後の実main `a7d6f11a`／tree `a8bbd7ef` は `7386181f`・`94e8be91` を親とし、候補HEADからのファイル差分は0件。最終Full `52471095219`・`52471095211` は必須8/8・実ジョブ16/16が初回成功し、範囲を決めた11 workerのcheckoutはすべて実main、範囲はFull。07:50:10 UTC完了、作成から2,119秒、runner秒の和15,521。GCCとASan a1は台帳3,017件ずつ成功。証拠5点107,111 bytesの全ハッシュを新規cloneで復元照合した。 [最終mainのFull証拠](https://github.com/wakairo/NewLang_Evidence/tree/4ab865a2cf8fc799a33635089b588b953cd2189e/archive/cycle23-t/post-2630-main)

## 第24回の固定PR CI

- #2631修正版 `766d7e1f`／tree `033c0c30` の必須 `52499360611`・`52499360620` は8/8・実16/16が初回成功。11 workerの原ログは全部、基線 `a7d6f11a` と修正版を親に持つ `e97f49b3`、通常PR範囲、prefix `integration`・`p2557`・`p2596`。必須は10:31:06 UTC完了、803秒・4,496 runner秒。必須外早期は同じcheckoutで2/2。 [固定PRのCI証拠](https://github.com/wakairo/NewLang_Evidence/tree/3394d917958e2268bbb49958aa98325645cc9050/archive/cycle24-t/pr-2631)
- 初回 `06161e2d` のvalidationで、GCC・ASan a2・UBSan u1が `cli.help` と `cli.no_arguments` の2件で失敗。CLIの新しいhelp出力4行を `tests/integration/cli_test.py` の期待値に足し、修正版の3構成で両登録が成功した。GCC・ASan a1のCLI台帳3,017件、S30回帰、公開規範例回帰も成功。資料5点53,143 bytesの全件を新規cloneで復元照合した。 [初回と修正版](https://github.com/wakairo/NewLang_Evidence/blob/3394d917958e2268bbb49958aa98325645cc9050/archive/cycle24-t/pr-2631/initial-failure.json) · [#2631](https://github.com/wakairo/NewLang_Compiler/pull/2631)


## 第24回 #2633 の固定PR CI

- 修正HEAD `6c840898`／tree `4c03c9d2` の必須 `52502054056`・`52502054099` は8/8、実16/16が初回成功。11 workerの原ログは基点 `50a98a85` と修正HEADを親に持つ `b12acdae`、通常PR範囲、prefix `integration`・`p2584`・`unit`。必須は10:50:17 UTC完了、966秒・3,727 runner秒。同じcheckoutの早期2/2は必須外。 [固定PRのCI証拠](https://github.com/wakairo/NewLang_Evidence/tree/1eb1ecc15f4e352bdb774f604ab5b0e3a3592fdd/archive/cycle24-t/pr-2633)
- 旧stacked `5de5bcfd` のvalidationではClang、ASan 4分割、UBSan 2分割で `src/main.c` の構造体初期化を同じ `-Wmissing-field-initializers` が拒否。指定初期化子へ直した修正版で7構成すべて成功。旧実checkoutの親は `766d7e1f` と旧HEAD。証拠5点127,916 bytesを新規cloneで復元し、全ハッシュ、チェック、scope、時刻を照合した。 [初回と修正版](https://github.com/wakairo/NewLang_Evidence/blob/1eb1ecc15f4e352bdb774f604ab5b0e3a3592fdd/archive/cycle24-t/pr-2633/initial-failure.json) · [PR #2633](https://github.com/wakairo/NewLang_Compiler/pull/2633)

## 第24回 #2631 採用後main

- 実main `50a98a85`／tree `033c0c30` は `a7d6f11a` と `766d7e1f` を親とし、修正PRのHEADとのファイル差分は0件。自然push `52501953502`・`52501953528` は必須8/8、実16/16が初回成功し、11 workerの原ログはすべて実main・Full・prefix `[]`。11:07:30 UTC完了、作成から2,035秒、15,020 runner秒。GCCとASan a1のCLI台帳3,017件ずつ、S30と公開規範例の回帰も成功。証拠5点101,874 bytesは新規cloneで全ハッシュと集計を照合した。 [実mainのFull証拠](https://github.com/wakairo/NewLang_Evidence/tree/0aeb10e7e03671156e5711c5c3370e009806b168/archive/cycle24-t/post-2631-main)

## 第24回 #2635 の統合PR CI

- 固定HEAD `811c6535`／tree `fcfb10e7` は実main基点 `50a98a85` を第一親とする合成 `f39a3083` をcheckout。自然run `52508785111`・`52508785112` は必須8/8、実16/16が初回成功。11 workerの原ログは通常PR範囲、prefix `integration`・`p2557`・`p2584`・`p2596`・`unit`。11:31:24 UTC完了、957秒、4,273 runner秒。GCCとASan a1のCLI台帳は各3,027件成功。必須外の早期は2/2。 [固定CIと原ログ](https://github.com/wakairo/NewLang_Evidence/tree/56c945988a304c7ad1e7ae3097b51e7fe2624b08/archive/cycle24-t/pr-2635)
- 初回 `5e6eeef3` のClangは3ファイルで固定clang-format 23.1.3の整形違反。整形修正版 `f2fbf935` でClangは成功し、GCC・ASan a1・UBSan u1は旧期待値 `P14-LOOP-CARRY` を持つ `carry_rebuilt_owner` の受理で各1登録が失敗した。元入力731 bytesを変えずに正常例台帳へ移した `811c6535` で3構成の同じ登録が成功。証拠5点320,109 bytesを新規cloneで復元し、全ハッシュと必須実測を照合した。 [旧2版の履歴](https://github.com/wakairo/NewLang_Evidence/blob/56c945988a304c7ad1e7ae3097b51e7fe2624b08/archive/cycle24-t/pr-2635/prior-heads.json) · [PR #2635](https://github.com/wakairo/NewLang_Compiler/pull/2635)

## 第24回 #2635 採用後mainと診断期待値の修正

- 必須外のTrack T候補 `52508785116` は、同じ `f39a3083`・通常PR範囲で5成功・Trial ASan取消。11:35:48 UTC終了、1,221秒・3,135 runner秒。15分以内の6構成成功は観測されなかった。 [必須外試行の最終個票](https://github.com/wakairo/NewLang_Evidence/blob/569898d09a837c724816bd27f4be55225bf498d4/archive/cycle24-t/pr-2635-trial-terminal.json)
- #2635採用後の実main `27111f44`／tree `fcfb10e7` で、自然push `52511603639`・`52511603646` の11 workerは全件実main、Full、prefix `[]`。必須8件が失敗、実16件は5成功・11失敗。6 workerの失敗はすべて `p2362_arithmetic_call_diagnostic.integration` の1件で、5件は集約。先頭診断とCHECKの終了3は保たれ、stderrに追加された境界のnote 2行で旧完全一致が停止した。12:04:18 UTC完了、1,890秒・15,098 runner秒。 [実mainのFullと初回失敗](https://github.com/wakairo/NewLang_Evidence/tree/4134611ed0f52d955f0363ebbc0e02dd3335d215/archive/cycle24-t/post-2635-main)
- #2636 HEAD `99342e65`／tree `32223d1a` は `tests/p2362/run.py` の期待値のみを変更。自然PR `52513873569`・`52513873697` は必須8/8、実16/16初回成功。11 workerは `27111f44`・`99342e65` を親に持つ `81e5678f`・PR範囲・prefix `[p2362]`。該当回帰はGCC、UBSan u1、ASan a2で実行成功し、ProductionのPR検査では登録一覧に載った。12:04:27 UTC完了、1,051秒・4,522 runner秒。旧main Fullの6点116,075 bytesと修正PRの4点105,029 bytesを新規HTTPS cloneで復元照合した。 [修正PRの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/4134611ed0f52d955f0363ebbc0e02dd3335d215/archive/cycle24-t/pr-2636)

## 第24回 最終main

- #2636採用後の実main `50d290ad`／tree `32223d1a` は `27111f44` と `99342e65` を親とし、修正候補とのファイル差分は0件。自然push `52516972911`・`52516973001` は必須8/8、実16/16が初回成功。11 workerの原ログは実main・Full・prefix `[]`。12:41:59 UTC完了、2,133秒・15,116 runner秒。 [最終mainのFull](https://github.com/wakairo/NewLang_Evidence/tree/9f660bd36938dfea0cb6b854d1eb7b3d20b260b8/archive/cycle24-t/post-2636-main)
- 旧Fullで失敗した `p2362_arithmetic_call_diagnostic.integration` は、Production f2、GCC、GCC Release、Clang、UBSan u2、ASan a2の同じ6構成で実行成功。GCCとASan a1のCLI台帳は各3,027件。証拠5点107,236 bytesは新規HTTPS cloneで全ハッシュ、必須チェック、checkout、6構成の成功行と時刻を再照合した。 [6構成の原ログ](https://github.com/wakairo/NewLang_Evidence/blob/9f660bd36938dfea0cb6b854d1eb7b3d20b260b8/archive/cycle24-t/post-2636-main/job-log-excerpts.json)

## 第25回 #2637 診断限定PR

- 固定HEAD `4dac6090`／tree `7d7e0994` の自然run `52527867615`・`52527867695` は必須8/8・実16/16が初回成功。範囲を決めた11 workerの原ログは基点 `50d290ad` とHEADを親とする `7987b16a`、通常PR範囲・prefix `[p2557]`。13:26:30 UTC完了、899秒・4,253 runner秒。必須外早期2/2、Track T候補6/6で1,193秒・3,264 runner秒。 [固定PRのCI証拠](https://github.com/wakairo/NewLang_Evidence/tree/6e5d804eb35c525e31382d3d4ed6c8bb993c5e01/archive/cycle25-t/pr-2637)
- `p2557_owner_continue.integration` はGCC・UBSan u2・ASan a4で実行成功。追加3入力は所有者を含む直和のループで `P14-LOOP-PRECISION` を求め、GCCとASan a1のCLI台帳は各3,030件成功。証拠4点53,760 bytesを新規HTTPS取得し、全ハッシュと結果を再照合した。 [原ログ](https://github.com/wakairo/NewLang_Evidence/blob/6e5d804eb35c525e31382d3d4ed6c8bb993c5e01/archive/cycle25-t/pr-2637/job-log-excerpts.json)

## 第25回 #2637 採用後main

- 実main `34a0c9ef`／tree `7d7e0994` の自然push `52530984911`・`52530985007` は必須8/8、実16/16初回成功。11 workerの原ログは実main checkout・Full・prefix `[]`。14:04:25 UTC完了、2,086秒・15,779 runner秒。所有者ループの診断回帰と `p2362` はGCC、GCC Release、Clang、UBSan u2、ASan a2、Production f2の6構成で実行成功。証拠4点40,200 bytesを新規HTTPS取得し、全ハッシュと集計を照合した。 [採用後Full](https://github.com/wakairo/NewLang_Evidence/tree/4c45d59395569949577b7d9168c54582d1599877/archive/cycle25-t/post-2637-main)
- 公開R原本に基づく診断候補の検索は15コード、380ファイル、163の直下ディレクトリで、前回Fullだけで失敗した `tests/p2362/run.py` を含む。共有診断や受理を変える候補は公開前に固定版の全登録を1構成で流し、重点候補は検索結果からCTest登録と実行行へつなぐ。 [固定診断検索](https://github.com/wakairo/NewLang_Evidence/tree/a146913fcec58d060e12c559d876f4f9c8ce3566/cycle25/c-first-advice) · [前回のFull証拠](https://github.com/wakairo/NewLang_Evidence/tree/4134611ed0f52d955f0363ebbc0e02dd3335d215/archive/cycle24-t/post-2635-main)

## 第25回 #2638 初回opened CI

- 初回の診断候補 `f315261a`／tree `d3d91f23` の必須 `52541629973`・`52541629902` は、11 workerの実checkout `58df5cda`・通常PR範囲・prefix `integration`、`p2362`、`p2584`。必須は3成功・5失敗、実16件は9成功・7失敗。GCCの `p1968` と、GCC・UBSan u1・ASan a1の `p2524` が、終了3とstdout空を保ちながら新しい助言2行でstderr期待値に掛かった。証拠3点46,268 bytesを新規HTTPS取得し、全ハッシュと原ログを照合した。 [初回openedのRED](https://github.com/wakairo/NewLang_Evidence/tree/4604232abed9d7f340432c214366a22bfcee3766/archive/cycle25-t/pr-2638-opened)

## 第25回 #2638 先行候補の再開Full

- `ci-full` 付与後の同HEAD `f315261a` の自然run `52541718751`・`52541718761` は、11 workerが実checkout `58df5cda`・Full・prefix `[]`。観測時の合成ref `e261adf3` と実checkoutは同じ親・tree `d3d91f23`。必須8件が失敗、実16件は5成功・11失敗。GCC、GCC Release、Clang、UBSan u2、ASan a2、Production f2の6構成で同じ `p1968` と `p2524` のみが失敗し、5件は集約。15:04:20 UTC完了、2,062秒・16,433 runner秒。 [再開Fullの原証拠](https://github.com/wakairo/NewLang_Evidence/tree/2286e962e3bdf37791c50735a5b6dad3051ab89d/archive/cycle25-t/pr-2638)
- 手元Fullで時間切れの `p1654` と `p1738` は、自然Fullで各6構成が実行成功し、GCC Releaseでは13.14秒と57.01秒。 `p2362` と `p2584` のspelling／more findingsも各6構成で実行成功。証拠5点86,534 bytesをGitHubから新規取得して全ハッシュと失敗集合を照合した。 [実行結果と原ログ](https://github.com/wakairo/NewLang_Evidence/blob/2286e962e3bdf37791c50735a5b6dad3051ab89d/archive/cycle25-t/pr-2638/ci-observation.json)

## 第25回 #2638 修正版の採用前Full

- 修正HEAD `ace7637`／tree `8021bcf0` の自然run `52545324043`・`52545324042` は必須8/8・実16/16が初回成功。11 workerの原ログは `34a0c9ef` と修正HEADを親とする `b7df4e60`、Full・prefix `[]`。15:25:11 UTC完了、2,133秒・16,804 runner秒。早期2/2は必須外。 [修正版の固定Full](https://github.com/wakairo/NewLang_Evidence/tree/9548dbb2aea33dbbe770d5c35fb01dbd3ec749c2/archive/cycle25-t/pr-2638-ace763)
- 旧REDの `p1968` と `p2524`、手元で時間切れだった `p1654` と `p1738`、`p2362` と `p2584` の2登録は各6構成で実行成功。GCC Releaseの `p1654` と `p1738` は12.62秒と54.16秒。証拠4点63,049 bytesは新規HTTPS取得し、全ハッシュ・実行行・集計を照合した。 [原ログ](https://github.com/wakairo/NewLang_Evidence/blob/9548dbb2aea33dbbe770d5c35fb01dbd3ec749c2/archive/cycle25-t/pr-2638-ace763/job-log-excerpts.json)

## 第25回 #2638 採用後main

- 実main `a7908816`／tree `8021bcf0` は `34a0c9ef` と `ace7637` を親とし、採用した候補との差分は0件。自然push `52552194335`・`52552194508` は必須8/8・実16/16が初回成功し、11 workerの原ログはすべて実main・Full・prefix `[]`。16:01:06 UTC完了、2,090秒・15,735 runner秒。 [採用後Fullの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/854e6b62fd92fb6a19a8de93c5cf642a0f6dc427/archive/cycle25-t/post-2638-main)
- 先行版で失敗した `p1968` と `p2524`、手元で時間切れだった `p1654` と `p1738`、`p2362` と `p2584` の2登録は各6構成で実行成功。GCCとASan a1のCLI台帳は各3,030件、Productionは各739件が成功。証拠4点58,073 bytesを新規HTTPS取得して全ハッシュ、checkout、実行行を照合した。 [原ログ](https://github.com/wakairo/NewLang_Evidence/blob/854e6b62fd92fb6a19a8de93c5cf642a0f6dc427/archive/cycle25-t/post-2638-main/job-log-excerpts.json)

## 第25回 #2639 所有権統合PRの再開Full

- 候補 `8ce1245d` は審査版 `5bca166c` と実main `a7908816` を親に持ち、審査版とtree `a59fcd11`・ファイル差分0。観測時の合成ref `eabaf8dd` と11 workerの実checkout `5892717c` は、基点 `a7908816`、候補 `8ce1245d` の親順とtreeが一致。再開 `52558617756`・`52558617739` はFull・prefix `[]`、必須8/8、実16/16が初回成功。16:39:18 UTC完了、2,324秒・15,114 runner秒。 [再開Fullと初回openedの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/bfa7864d3f4e45d036bfff8d1488a7c0602d9b74/archive/cycle25-t/pr-2639)
- 再開Fullで保持、所有者ループ、所有者結果、診断回帰2登録がそれぞれ6構成で実行成功。CLI台帳はGCC・ASan a1の各3,041件。初回の通常PR `52558504034`・`52558504016` は実checkout `5892717c`・prefix `[p2557,p2596]`、必須8/8・実16/16、1,344秒・3,739 runner秒。再開後の必須外Trialは5成功・ASan取消。証拠5点122,903 bytesを新規HTTPS取得して、両段階の全ハッシュ、check、原ログと集計を照合した。 [実行行の原ログ](https://github.com/wakairo/NewLang_Evidence/blob/bfa7864d3f4e45d036bfff8d1488a7c0602d9b74/archive/cycle25-t/pr-2639/job-log-excerpts.json)

## 第25回 Domain終端の先行手動Full

- 公開審査版 `b9575be3`／tree `2f29711e` の先行手動run `52560547595`・`52560548142` は初回の実16/16が成功。11実行枠の原ログはすべて実 `b9575be3`、Full、prefix `[]`。16:47:40 UTC完了、2,222秒・14,965 runner秒。 [手動Fullの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/e2562e3cc72a09aefaf286425c62d056c93d3db7/archive/cycle25-t/manual-b9575b)
- 保持、所有者ループ、所有者結果は各6構成で実行成功。Production f1で保持と所有者ループ、f2で所有者結果を実行し、GCCとASan a1のCLI台帳はそれぞれ3,041件成功。証拠4点47,756 bytesを新規HTTPS取得し、全ハッシュ、checkout、実行行、集計を再照合した。 [原ログ](https://github.com/wakairo/NewLang_Evidence/blob/e2562e3cc72a09aefaf286425c62d056c93d3db7/archive/cycle25-t/manual-b9575b/job-log-excerpts.json)

## 第25回 #2640 Domain終端の初回通常PR

- `841b10e5`／tree `2f29711e` は独立審査版 `b9575be3` と実main `10eea550` を親に持ち、独立審査版とのファイル差分は0件。初回 `52640984652`・`52640984630` は必須8/8・実16/16成功。11実行枠は実checkout `e053fd0b`、通常PR範囲、prefix `[p2557]`。API合成 `d5929739` と実checkoutは親順・treeが一致。00:10:20 UTC完了、907秒・3,920 runner秒。 [初回の固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/6c155c53464fb341107c39c2080664b94bedf7a2/archive/cycle25-t/pr-2640-opened)
- 保持と所有者ループはGCC・UBSan u1・ASan a1で実行成功。所有者結果はGCC・UBSan u2・ASan a2で実行成功。証拠4点49,290 bytesを新規HTTPSから復元し、全ハッシュと集計を照合した。 [原ログ](https://github.com/wakairo/NewLang_Evidence/blob/6c155c53464fb341107c39c2080664b94bedf7a2/archive/cycle25-t/pr-2640-opened/job-log-excerpts.json)

## 第25回 #2639 所有権統合の採用後main

- 実main `10eea550`／tree `a59fcd11` は `a7908816` と `8ce1245d` を親に持ち、採用HEADとのファイル差分は0件。自然push `52640788259`・`52640787937` は必須8/8・実16/16が初回成功。11実行枠は実main・Full・prefix `[]`。00:23:50 UTC完了、1,796秒・14,312 runner秒。 [採用後Fullの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/f10aec523875f58c152b123a2f1ac68cbca54bf6/archive/cycle25-t/post-2639-main)
- 保持・所有者ループ・所有者結果、診断回帰 `p1968`・`p2524` は各6構成で実行成功。GCCとASan a1のCLI台帳は各3,041件。証拠5点63,121 bytesを新規HTTPS取得し、採用直前に保存済み再開Fullと一致した最新check ID 8件も再照合した。 [採用直前の照合](https://github.com/wakairo/NewLang_Evidence/blob/f10aec523875f58c152b123a2f1ac68cbca54bf6/archive/cycle25-t/post-2639-main/pr-2639-latest-gate.json) · [原ログ](https://github.com/wakairo/NewLang_Evidence/blob/f10aec523875f58c152b123a2f1ac68cbca54bf6/archive/cycle25-t/post-2639-main/job-log-excerpts.json)

## 第25回 #2640 Domain終端の採用前Full

- 固定HEAD `841b10e5`、実main基点 `10eea550`、tree `2f29711e`。自然再開 `52641053716`・`52641053735` は必須8/8・実16/16初回成功。11実行枠の原ログは `e053fd0b`、Full、prefix `[]`。API合成 `d5929739` と実checkoutの親順・treeが一致し、00:37:45 UTCの最新check ID 8件も同じrunの成功jobと一致した。00:37:16 UTC完了、2,496秒・15,072 runner秒。 [採用前Fullの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/920191b102728f27ef5d7af1edfd9daacd3e2ac5/archive/cycle25-t/pr-2640)
- 保持・所有者ループ・所有者結果と診断回帰 `p1968`・`p2524` は各6構成で実行成功。GCCとASan a1のCLI台帳は各3,041件。証拠5点68,495 bytesを新規HTTPSで復元し、全ハッシュ、checkout、実行行、最新check、集計を再照合した。 [原ログ](https://github.com/wakairo/NewLang_Evidence/blob/920191b102728f27ef5d7af1edfd9daacd3e2ac5/archive/cycle25-t/pr-2640/job-log-excerpts.json)

## 第26回 #2641 READMEの通常PR CI

- `d44c7239`／tree `a42250ab` はREADMEと詳細ビルド手順の2ファイルを更新。自然run `52658989899`・`52658989898` は必須8/8、実16/16初回成功。11実行枠の原ログは実main基点 `569d7452` と候補HEADを親に持つ実checkout `a6d8c333`、通常PR、prefix `[]`。02:11:34 UTC完了、742秒・4,028 runner秒。必須外早期は2/2。 [固定PRの証拠](https://github.com/wakairo/NewLang_Evidence/tree/df3285b9a2f69df708bda560cf77c8493668b76e/archive/cycle26-t/pr-2641)
- GCCは943件、Production f1は `cli.check_source`、f2は `p2567_values.integration` を実行成功。GCCとASan a1のCLI台帳は各3,041件成功。証拠5点51,498 bytesを新規HTTPSで復元し、全ハッシュ、checkout、実行行、最新必須check ID 8件に加えて集計を照合した。 [採用前の最新必須check](https://github.com/wakairo/NewLang_Evidence/blob/df3285b9a2f69df708bda560cf77c8493668b76e/archive/cycle26-t/pr-2641/latest-required-gate.json) · [原ログ](https://github.com/wakairo/NewLang_Evidence/blob/df3285b9a2f69df708bda560cf77c8493668b76e/archive/cycle26-t/pr-2641/job-log-excerpts.json)

## 第26回 #2641 README採用後の実main

- 実main `d6cb9442`／tree `a42250ab` は `569d7452` と `d44c7239` を親に持ち、採用HEADとファイル差分0。自然push `52660985249`・`52660985165` は必須8/8・実16/16が初回成功。11実行枠の原ログは実main、Full、prefix `[]`。02:53:26 UTC完了、2,401秒・16,057 runner秒。 [採用後Fullの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/a5de9dc322d20454670fb439902801e8111e07b8/archive/cycle26-t/post-2641-main)
- `p2011` はGCC Debug・GCC Release・Clang・UBSan u1・ASan a3・Production f2で実行成功。保持・所有者ループ・所有者結果も各6構成、GCCとASan a1のCLI台帳は各3,041件成功。証拠4点66,796 bytesを新規HTTPS取得し、全ハッシュ、実行行、必須checkと時刻を照合した。 [原ログ](https://github.com/wakairo/NewLang_Evidence/blob/a5de9dc322d20454670fb439902801e8111e07b8/archive/cycle26-t/post-2641-main/job-log-excerpts.json)

## 第26回 #2645へ集約した旧3候補のCI

- #2642・#2643・#2644 は実main `d6cb9442` 基点で自然Fullを実行した。集約のため、旧候補の21原ログと状態を先に固定し、未完了のvalidation `52661773441`・`52662139323`・`52663154759` を取消。3本は `cancelled`、各Production 3/3と各早期2/2は成功。範囲を決めた11実行枠は各候補の指定checkoutでFullだった。 [取消前後の固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/cb17d0bd88d2878ca9968cca72a076783161e67a/archive/cycle26-t/superseded-before-2645)
- #2642の実16は15成功・GCC取消。GCC原ログでは取消の直前にCTest 1,480件成功を記録した。#2643・#2644はそれぞれ実16で4成功・8取消・集約4失敗。失敗した集約8件の原ログに `cancelled or missing evidence` があり、試験ジョブの失敗・時間切れは観測されなかった。#2643のClangとProduction f1で `p2468`、#2644のProduction f1で `p2468` と保持、ASan a3で保持が実行成功。証拠7点244,393 bytesを新規HTTPSで復元し、47原ログ、checkout、取消と集約の個票を照合した。 [実行行と集約ログ](https://github.com/wakairo/NewLang_Evidence/blob/cb17d0bd88d2878ca9968cca72a076783161e67a/archive/cycle26-t/superseded-before-2645/after-cancel-log-excerpts.json)

## 第26回 #2645 統合候補の採用前Full

- `a11ae976`／tree `02e6e31e` の自然run `52666526080`・`52666526020` は必須8/8・実16/16初回成功。11実行枠の原ログは実main基点 `d6cb9442` と固定HEADを親に持つ `d00c4491`、Full、prefix `[p2468,p2557]`。03:29:26 UTC完了、2,122秒・15,520 runner秒。採用直前の03:30:17 UTCに現行mainと合成refを再確認し、厳格mainルールの最新必須8件を同じ実job IDに照合した。 [採用前Fullの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/ea47c3a5210ae36b5706035c6f1b59dc4856af8c/archive/cycle26-t/pr-2645)
- `p2468`、保持、`p2011`、所有者ループ、所有者結果はそれぞれ6構成で実行成功。GCCとASan a1のCLI台帳は各3,041件。証拠5点79,905 bytesを新規HTTPSで復元し、全ハッシュ、checkout、実行行、最新check ID、集計を照合した。 [原ログ](https://github.com/wakairo/NewLang_Evidence/blob/ea47c3a5210ae36b5706035c6f1b59dc4856af8c/archive/cycle26-t/pr-2645/job-log-excerpts.json)

## 第26回 最終main CI確認待ち

- 採用後の実mainは `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`／tree `02e6e31ea512f666b2e17df03bad03e519205e39`。親は `d6cb9442` と `a11ae976`。採用HEADとのファイル差分は0件。GitHubで#2642・#2643・#2644・#2645が同じ実mainへの採用として閉じたことを確認した。 [起動時のGitオブジェクトとPR個票](archive/cycle26-t/post-2645-main-start.json)
- 実mainの自然push Fullは2026-12-30 03:31:10 UTCに起動。03:32:05 UTCの観測では両runが実行中だった。第26回は最終main CIの結果確認待ち。 [Compiler validation 52671582583](https://github.com/wakairo/NewLang_Compiler/actions/runs/52671582583) · [Production 52671582581](https://github.com/wakairo/NewLang_Compiler/actions/runs/52671582581)

## 第27回の起点 第26回の最終main Full

- 実main `c7881021`／tree `02e6e31e`、親 `d6cb9442`・`a11ae976`。自然push `52671582583`・`52671582581` は必須8/8・実16/16が初回成功。11実行枠の原ログは実main、Full、prefix `[]`。04:06:56 UTC完了、2,146秒・17,688 runner秒。GCCとASan a1のCLI台帳は各3,041件成功。第26回からのmain CI確認待ちはこの終端を照合した。 [起点Fullの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/5733727971d8f4bcfc285ec9f6f685b646099991/archive/cycle27-t/post-2645-main)
- p2199のread-only viewと拒否rollback、p733のsource rollback、Holding、p2468、p2011はそれぞれ6構成で実行成功。証拠4点74,750 bytesを新規HTTPSで復元し、全ハッシュ、実行行と集計を照合した。 [原ログ](https://github.com/wakairo/NewLang_Evidence/blob/5733727971d8f4bcfc285ec9f6f685b646099991/archive/cycle27-t/post-2645-main/job-log-excerpts.json)

## 第27回 #2270の補助観測

- c7881021の共有Releaseで、p2199の登録済み8正例とtyped carrierの `p2557/holding/exact-native.nl` は通常CHECK・位置指定/名前付きC17・厳格C17 O0/native・既存traceとauditがすべて終了0。C17の2入口のバイト列は9本とも一致。p2199のviewは実callのIF/Return辺ごとの結果package・元のbacking・他方の解放を確認し、typed carrier正例は初期化側の貸出終了後に作ったOwnerをordinary callへ渡す。 [Tの固定観測](https://github.com/wakairo/NewLang_Evidence/tree/5733727971d8f4bcfc285ec9f6f685b646099991/archive/cycle27-t/2270-readonly-baseline)
- p2193由来6件と旧p733のactive loan対照は現行CLI台帳で先頭 `P3-UNKNOWN-TYPE`。p2199の `choose_packet` とtyped carrierの `deposit` はauditの対象呼出しの比較から外れ、いずれも `confirmed=0`。#2270に必要な追加観測は、同じ実carrierの貸出終了と移転の前後、一つの到達辺・実call内でのactual/formal/resultの関係。T補助資料5点55,859 bytesを新規HTTPSから復元し、9入力63段階の結果、出力ハッシュ、trace/auditを再実行して照合した。 [到達層と未計測の個票](https://github.com/wakairo/NewLang_Evidence/blob/5733727971d8f4bcfc285ec9f6f685b646099991/archive/cycle27-t/2270-readonly-baseline/README.md) · [独立F RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8209786266)

## 第27回 追加3段階試験のオラクル照合

- 公開版 `eb2cb2a4` のC基準3段、`api.h`、共通オラクルの5ファイルは検証したものと同じバイト。C基準とPank生成Cの各3段・before/afterを厳格C17 O2とASan＋UBSanで照合し、24実行・10,944ケースがすべて成功した。1実行の件数は436／466／466で、第2・3段には2回目のOOMを各30件含む。 [公開版の試験](https://github.com/wakairo/NewLang_Evidence/tree/eb2cb2a4ba154c08817f6d4ad195165410729790/v2568/audit27/difficulty) · [固定検証個票](https://github.com/wakairo/NewLang_Evidence/tree/361f3fd1e7f91bcdb5a740e4c79ef95114ae17f3/archive/cycle27-t/assurance-oracle-validation)
- 要求の欠落、重複解放要求、取消時の左誤公開、右公開だけを抑えて一時領域を構築する対照は、各3段でオラクルが想定どおり拒否した。GCC `-fanalyzer` はCの6翻訳単位とPank生成Cの第2・3段で終了0、Pank生成Cの第1段の両版で `analyzer-null-argument`。証拠3点16,394 bytesを新規HTTPSで照合し、公開固定版からもC beforeの3段を復元して436／466／466ケースの一致を確認した。 [再現条件と結果](https://github.com/wakairo/NewLang_Evidence/blob/361f3fd1e7f91bcdb5a740e4c79ef95114ae17f3/archive/cycle27-t/assurance-oracle-validation/README.md)

## 第27回 #2646 固定候補の自然Full

固定HEAD `bc90d7298356e26e661d9466eb6b0ff45b76599b`、base `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`、tree `c94114372613d82ad88185c84c66e8fced68aafb`。実装版 `557e84431a1cc651b0e451183433fa53c7e5d4ed` とsource、tests、CLI台帳のGitオブジェクトが一致。自然pull_request初回 `52686493842` / `52686493826` は必須8/8、実16/16が成功。11枠の実checkoutは `56b8770fbad0f81244897f0cd599f5009ef5adcf` × 11、全枠Full、prefix `[p2557]`。5集約の原ログで全laneの成功receiptと同じpartitionを確認した。2026-12-30 06:01:30 UTC完了、経過2,208秒、16,014 runner秒。GCCとASan a1のCLI台帳は各3,042件。別HTTPS cloneで5点125,312 bytesを照合した。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/4f6f934416e0eadef0d1521433a0ecb6ff5f9838/archive/cycle27-t/pr-2646) · [復元記録](archive/cycle27-t/pr-2646-restore.json)

## 第27回 #2647 固定候補の自然Full

固定HEAD `69cc052fc31968c01a4bb8beadd3fb9a7aa6d9f9`、base `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`、tree `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4`。実装版 `3e45dffa958d2db893b1f6a4554e1435d24bbeea` とsource、tests、CLI台帳のGitオブジェクトが一致。自然pull_request初回 `52688781357` / `52688781391` は必須8/8、実16/16が成功。11枠の実checkoutは `19a22e0646d1f564bb470a981bfaecb74e702161` × 11、全枠Full、prefix `[p2557]`。5集約の原ログで全laneの成功receiptと同じpartitionを確認した。2026-12-30 06:19:35 UTC完了、経過2,235秒、15,737 runner秒。先行 #2646 は祖先。追加された `mixed-owner-return.pank` を含む `p2557_holding.integration` は6構成の実行成功行で照合した。 GCCとASan a1のCLI台帳は各3,042件。別HTTPS cloneで5点126,692 bytesを照合した。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/203ead3ee63aa15ea6853e676c9c7292c360035b/archive/cycle27-t/pr-2647) · [復元記録](archive/cycle27-t/pr-2647-restore.json)

## 第28回 #2648 Productionの先行記録

固定HEAD `a7dc21b7` の自然PR Production `52703801039` は2026-12-30 07:47:33 UTCに3/3成功。実checkout `dfcb0514` の2枠でFull、prefix `[]`、CTest 739/739と740/740、両receiptの分割一致を確認。経過907秒、1,631 runner秒。別HTTPS cloneで4点21,045 bytesを全照合した。Compiler validationは先行記録の時点で実行中。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/f7a38bbf5c557fe0a0d6ea391c68aeafbba17921/archive/cycle28-t/pr-2648-production) · [復元記録](archive/cycle28-t/pr-2648-production-restore.json)

## 第28回 #2648 正式PRの自然Full

固定HEAD `a7dc21b74e6f49f0b452017469c533a5fdce7d38`、実main `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d`、tree `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2`。自然pull_request初回 `52703801103` / `52703801039` は最新必須8/8と実16/16が成功。実checkoutは `dfcb05142c04f5a111fe29138174342a20537084` × 11、全11枠がFull、prefix `[]`。保持テストは6構成、GCCとASan a1のCLI台帳は各3,043件が一致。2026-12-30 08:06:37 UTC完了、経過2,051秒、16,422 runner秒。別のHTTPS cloneで5点120,005 bytesの全照合を完了した。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/78d604bb41287a37a0d724aea8366a348d9667bc/archive/cycle28-t/pr-2648) · [復元記録](archive/cycle28-t/pr-2648-restore.json)

#2648は08:08:02 UTCに採用され、実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb` のtreeは採用前と一致。両親は `0a4864c9` と `a7dc21b7`。採用後の自然pushは初回実行を確認し、終端の監視はCが担当。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52708895577) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/52708895452)

## 第29回 #2649 固定候補の自然Full

固定HEAD `cb54bc2e02079c27c7b7181a78669ef9b1dd9b04`、実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb`、tree `fde760d7d71591ac353a386f694ff3231fcb562c`。自然pull_request初回 `52717526849` / `52717526831` は最新必須8/8と実16/16が成功。実checkoutは `efaffcac3391467e7829e4a757f07688c4848552` × 11、全11枠がFull、prefix `[]`。保持テストは6構成、GCCとASan a1のCLI台帳は各3,044件が一致。2026-12-30 09:38:37 UTC完了、経過2,025秒、15,333 runner秒。別のHTTPS cloneで5点119,725 bytesの全照合を完了した。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/833f6e8aa1cccbbe1e567f57565ed56795c30b76/archive/cycle29-t/pr-2649) · [復元記録](archive/cycle29-t/pr-2649-restore.json)

## 第29回 #2650 固定候補の自然Full

固定HEAD `17039ebb6c7d59b8919886713a9f2e3962786353`、実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb`、tree `4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c`。自然pull_request初回 `52719099262` / `52719099252` は最新必須8/8と実16/16が成功。実checkoutは `a721f0dc9668b68803ef244d36d7e27620014491` × 11、全11枠がFull、prefix `[]`。保持テストは6構成、GCCとASan a1のCLI台帳は各3,047件が一致。2026-12-30 09:53:24 UTC完了、経過2,324秒、13,938 runner秒。別のHTTPS cloneで5点122,485 bytesの全照合を完了した。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/15a2a8f2a215aaef9ba6c5da798b95325d5e7455/archive/cycle29-t/pr-2650) · [復元記録](archive/cycle29-t/pr-2650-restore.json)

## 第30回 #2651 先行 d7eeb9d9 の最初のCI失敗

先行draft HEAD `d7eeb9d9`、実main基点 `e165edcd`、仮合成 `3aa7f0de`、tree `eaf91392`。自然pull_request初回 validation `52739040195` のClang `163227332593` は実checkoutとFull・prefix `[]` を確認。11:19:42 UTCに2ファイル計8箇所の整形診断でfailure、CTest stepはskipped。初回の原ログとjob状態を固定し、別HTTPS cloneで4点52,708 bytesを全照合した。 [先行RED固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/3495e1963e121be7e46485ed626d3a406a4461ac/archive/cycle30-t/pr-2651-d7eeb9d9-red) · [復元記録](archive/cycle30-t/pr-2651-d7eeb9d9-red-restore.json)

## 第30回 #2651 途中3HEADの記録

先行 `e837a17e`、`b25a76a2`、`166875ec` の自然runを実head単位で保存。取得済み原ログの実checkoutは各 `fcd54616`、`9f64735f`、`8b13c8a0`。別HTTPS cloneで3組12点79,404 bytesを復元した。保全後に旧run 9件の取消を受理し、11:52:16 UTCの公式APIで9件がcompleted/cancelledと確定した。 [e837a17e](https://github.com/wakairo/NewLang_Evidence/tree/8b6fc962efdcded96af7ba4ba5f8ab0e7ca099dd/archive/cycle30-t/pr-2651-e837a17e) · [b25a76a2](https://github.com/wakairo/NewLang_Evidence/tree/8b6fc962efdcded96af7ba4ba5f8ab0e7ca099dd/archive/cycle30-t/pr-2651-b25a76a2) · [166875ec](https://github.com/wakairo/NewLang_Evidence/tree/8b6fc962efdcded96af7ba4ba5f8ab0e7ca099dd/archive/cycle30-t/pr-2651-166875ec) · [取消記録](archive/cycle30-t/intermediate-cancellations.json)

## 第30回 #2651 先行 d7eeb9d9 の終端

11:54:53 UTCに先行runが終端。最新attempt 1で必須7成功・1失敗、物理15成功・1失敗。11枠の実checkoutは `3aa7f0de` でFull、prefix `[]`。Clangは最初の整形失敗でCTest stepがskipped、実行した10枠のCTestは成功した。CLI台帳はGCCとASan a1で各3,049件一致。経過2,153秒、13,866 runner秒。別HTTPS cloneで4点106,351 bytesを復元した。 [先行終端の証拠](https://github.com/wakairo/NewLang_Evidence/tree/d90858f93c8fe4bc599a2d585e54f50dcd54cfc6/archive/cycle30-t/pr-2651-d7eeb9d9) · [復元記録](archive/cycle30-t/pr-2651-d7eeb9d9-restore.json)

## 第30回 #2651 3d4d65f5 固定候補の自然Full

固定HEAD `3d4d65f584ccf6b8ac544f544421ad39faf4fd3b`、実main `e165edcdaee105632f821ff88d74baec78dddc5b`、tree `0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2`。自然pull_request初回 `52742892766` / `52742892863` は最新必須8/8と実16/16が成功。実checkoutは `1926b15c68530afe8ccb77da2563173af6a28889` × 11、全11枠がFull、prefix `[]`。保持テストは6構成、GCCとASan a1のCLI台帳は各3,054件が一致。2026-12-30 12:25:09 UTC完了、経過2,494秒、16,155 runner秒。別のHTTPS cloneで5点124,381 bytesの全照合を完了した。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/313f5ec4968e298c1341c744a387e1577990b047/archive/cycle30-t/pr-2651-3d4d65f5) · [復元記録](archive/cycle30-t/pr-2651-3d4d65f5-restore.json)

## 第31回 #2652 固定候補の自然Full

固定HEAD `79541b5cbd96fc00486ea168d9438142c9bd06c9`、実main `677dd17f97d34cbd6e2dc51e4d7571594906e103`、tree `f2c2673a3668f1a3439213428634b4323179c8fb`。`ci-full` 付与後の自然 `pull_request/reopened`、Compiler validation `52889315092` と Production `52889314964` の最新attemptが必須8/8・実16/16で成功した。実checkoutは `5423ab0e51cc399dcfa726f8e82c604b9d3fcf37` × 11、原ログ上の11枠はFull・prefix `[]`。GitHubのPR仮合成 `82fd54b2faae4c2cffebad8fdecbcad88e8609a7` と実checkoutの親順とtreeを照合し、5集約で配下の成功と分割計画の一致を確認した。先行 `52888869683` / `52888869621` は標準PR範囲。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/e38558af03c813a0813140153e3de0f05dd8f305/archive/cycle31-t/pr-2652-79541b5c)

`p2557_holding.integration` は ASan a3, Clang, GCC, GCC Release, Production f1, UBSan u1 で成功。GCCとASan a1は各3,054件の追跡 `.nl` を照合した。2026-12-31 03:22:28 UTC 完了、経過1,913秒、15,038 runner秒。新規HTTPS cloneで5点125,634 bytesを復元し、全ハッシュ、checkout、必須確認、集約を再照合した。 [復元記録](archive/cycle31-t/pr-2652-79541b5c-restore.json)

## 第31回 #2656 先行HEADのClang整形失敗

先行HEAD `4375d52ab04bcd88f852394fa8805aa05f64c6b1`、実main基点 `9f28497f`、実checkout `b9028c7f`、tree `4714ca3b`。自然再開 Compiler validation `52893847539` attempt 1 のClang `163752149462` は原ログでFull・prefix `[]`。2026-12-31 03:44:11 UTCに `src/semantic_check.c:145:15` の整形診断で失敗し、Configure/build/CTestは未実行。修正候補artifact `18301067518` のuploadは成功した。固定証拠5点68,395 bytesを新規HTTPS cloneから復元した。 [先行REDの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/58bc80d45dcc58f3aa62f5d9af8240aba5de8151/archive/cycle31-t/pr-2656-4375d52a-clang-red) · [復元記録](archive/cycle31-t/pr-2656-4375d52a-clang-red-restore.json)

## 第31回 #2656 先行HEADのProductionテスト期待値の失敗

同じ先行HEAD `4375d52a` の自然再開Production `52893847572` attempt 1、f2 `163752149020`。元ログの実checkout `b9028c7f`、Full、prefix `[]`。選択CTestは739成功・1失敗。`p2557_after_calls.integration` の `two bools that are exchanged` で期待値3に対しCHECKが0を返し、`UNENTERED-ARM` を報告した。Mは `z=false` の元入力を正例、`z=c` を目的の負例と裁定した。こちらは先行Clangの整形失敗と別の実行結果。新規HTTPS cloneで証拠5点70,312 bytesを復元した。 [先行Productionの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/e507565e3a06e7c55f8fb920b131b821ee352e2d/archive/cycle31-t/pr-2656-4375d52a-production-red) · [復元記録](archive/cycle31-t/pr-2656-4375d52a-production-red-restore.json)

## 第31回 #2652 採用後の実main Full

実main `9f28497f0b37a52d7af1ddf74085bb57521ac3e1`。親は `677dd17f97d34cbd6e2dc51e4d7571594906e103` と `79541b5cbd96fc00486ea168d9438142c9bd06c9` の順。 tree `f2c2673a3668f1a3439213428634b4323179c8fb`。mainへの自然 `push`、Compiler validation `52893479513` と Production `52893479551` の最新attemptが必須8/8・実16/16で成功した。実checkoutは `9f28497f0b37a52d7af1ddf74085bb57521ac3e1` × 11、原ログ上の11枠はFull・prefix `[]`。GitHubの対象commit `9f28497f0b37a52d7af1ddf74085bb57521ac3e1` と実checkoutの親順とtreeを照合し、5集約で配下の成功と分割計画の一致を確認した。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/7abeb32746e0abe86b45e67cbbacbc2b798fee6f/archive/cycle31-t/main-2652-9f28497)

`p2557_holding.integration` は ASan a3, Clang, GCC, GCC Release, Production f1, UBSan u1 で成功。GCCとASan a1は各3,054件の追跡 `.nl` を照合した。2026-12-31 03:57:38 UTC 完了、経過2,039秒、13,537 runner秒。新規HTTPS cloneで5点127,274 bytesを復元し、全ハッシュ、checkout、必須確認、集約を再照合した。 [復元記録](archive/cycle31-t/main-2652-9f28497-restore.json)

## 第31回 #2656 固定候補の自然Full

固定HEAD `70a2ebe68041662039d129723578845e6eb7a626`、実main `9f28497f0b37a52d7af1ddf74085bb57521ac3e1`。 tree `1eddf197ccd5606e2e5b7d301abcba629b2b5a85`。`ci-full` 付与後の自然 `pull_request/synchronize`、Compiler validation `52896693289` と Production `52896693218` の最新attemptが必須8/8・実16/16で成功した。実checkoutは `218b06da80230b9f51f5f8fd534b83c480508e6c` × 11、原ログ上の11枠はFull・prefix `[]`。GitHubの対象commit `218b06da80230b9f51f5f8fd534b83c480508e6c` と実checkoutの親順とtreeを照合し、5集約で配下の成功と分割計画の一致を確認した。先行 52893612301 / 52893612297 / 52893847539 / 52893847572 / 52896203809 / 52896203788 は別記録。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/1c2de32d6a08d319eb64c6fd89770d8477dd49d4/archive/cycle31-t/pr-2656-70a2ebe6)

`p2557_holding.integration` は ASan a3, Clang, GCC, GCC Release, Production f1, UBSan u1 で成功。`p2557_after_calls.integration` はASan a2、Clang、GCC、GCC Release、Production f2、UBSan u2で成功。GCCとASan a1は各3,055件の追跡 `.nl` を照合した。2026-12-31 04:27:12 UTC 完了、経過2,241秒、15,527 runner秒。新規HTTPS cloneで6点135,074 bytesを復元し、全ハッシュ、checkout、必須確認、集約を再照合した。 [復元記録](archive/cycle31-t/pr-2656-70a2ebe6-restore.json)

## 第31回 #2656 採用前の任意Trial ASan

採用前の固定HEAD `70a2ebe6`、実checkout `218b06da`。任意workflow `52896693227` attempt 1 の Trial ASan `163761458495` はFull、prefix `[]`。原ログ上の選択CTestは04:11:49 UTCに750/750成功。その後04:12:25 UTCに取消行があり、選択stepとjobの公式結論は `cancelled`、jobの終了は04:12:29 UTC。必須ASan4枠はいずれも `52896693289` で成功している。 [任意Trial ASanの元ジョブ](https://github.com/wakairo/NewLang_Compiler/actions/runs/52896693227/job/163761458495)

## 第31回 #2656 採用後の実main Full

実main `e32956140c001e4dcfa0234479d8ddaab4a70ba9`。親は `9f28497f0b37a52d7af1ddf74085bb57521ac3e1` と `70a2ebe68041662039d129723578845e6eb7a626` の順。 tree `1eddf197ccd5606e2e5b7d301abcba629b2b5a85`。mainへの自然 `push`、Compiler validation `52901543420` と Production `52901543373` の最新attemptが必須8/8・実16/16で成功した。実checkoutは `e32956140c001e4dcfa0234479d8ddaab4a70ba9` × 11、原ログ上の11枠はFull・prefix `[]`。GitHubの対象commit `e32956140c001e4dcfa0234479d8ddaab4a70ba9` と実checkoutの親順とtreeを照合し、5集約で配下の成功と分割計画の一致を確認した。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/f01c5e04f43a382ad962ef2b181d4885ac6e9546/archive/cycle31-t/main-2656-e3295614)

`p2557_holding.integration` は ASan a3, Clang, GCC, GCC Release, Production f1, UBSan u1 で成功。`p2557_after_calls.integration` は ASan a2, Clang, GCC, GCC Release, Production f2, UBSan u2 で成功。GCCとASan a1は各3,055件の追跡 `.nl` を照合した。2026-12-31 05:04:00 UTC 完了、経過2,106秒、16,715 runner秒。新規HTTPS cloneで6点131,409 bytesを復元し、全ハッシュ、checkout、必須確認、集約を再照合した。 [復元記録](archive/cycle31-t/main-2656-e3295614-restore.json)

# 第35回の道具（Track T、#2596）

**独立Rは、ここを読まないでください。**

`calls.py`：ソースに書いた呼出しを1つずつ、何で決まるかに仕分けます。数えたいのは割合ではなく、`UNKNOWN` と `symptom`（「理由の分からない呼出し」）が0かどうかです。

```
python3 calls.py NEWLANGC NEVER DIR|LIST... [--every K] [--right] [--save FILE.tsv]
```

- `NEWLANGC` は調べる版、`NEVER` は同じソースに Track P の `cycle34_summary/only-summaries.patch` を当て、`-DNEWLANG_SUMMARY_RETURN=never -DNEWLANG_SUMMARY_ENTRIES=always` で組んだ版（本体を開けない）。
- 呼出しの場所は、監査の出力からではなくソースから数えます。監査が言い落としても、`no line` として残ります。
- `--right` は、正しいと分かっているプログラムだけを渡す時に付けます。断られた呼出しが「仕様の未達」（`gap`）になります。付けなければ `refused` です。
- 組の意味は、`calls.py` の先頭にあります。Mの表の行は `cycle34_m/SUMMARY_TABLE.md`（`fa772ab6`）の番号です。
- 生成Cの検査には gcc 14 が要りますが、この道具はCを組み立てません。

限界：監査は、やり直した呼ぶ側の全部の呼出しに、同じ診断を1つ付けます。その時は `NEVER` が最初に止まった所の理由を使うので、1本の中に理由が2つあれば、1つにまとまります。`numbers` は、診断の種類から「数の関係」と決めていて、足りない関係の名前ではありません。

番号と長さの要約（12a）を判定する乱数は、`../cycle34-sets/index.py` です。

`lenmix.py NEW SEED COUNT [OLD]`：番号と長さの要約で、spanの名前と中身がずれる形の乱数（切った物、`let` で隠した名前、数え下げるくり返し、早く出る関数、`byte` を返す関数）。正しいかどうかを表で決めず、受理したプログラムを小さい入力で全部動かして、範囲外の読みをsanitizerで見ます。1,200本で約1分。

`rights.py NEW [OLD] [--ids] [--known]`：くり返しが運ぶ持ち主と、その `ptr` の「書く権利」（#2684）。第33回と第34回の集合に無かった軸です。正しい2,292本、誤り1,272本、2つの版で約30秒。`peer.py` は、持ち主の中身の欄に入れた `ptr` の権利の24組です。`--known` は、1周目で必ず替える形の288本で、正しいのに断ってよいとCが決めた形（#2684 issuecomment-8295096068）を数えます。

段1（前提の記録）の道具です。

- `premises.py NEW NEVER DIR|LIST... [--every K] [--right]`：要約だけで決まる呼出しの全部に前提の一覧が付き、呼ぶ所で聞かれたか。断られたプログラムでは、断りが通った呼出しの全部が「前提が成り立たない」と言うかを見て、言わない物を `MISS` と数えます。段2の版では、呼ぶ側の本体を歩いた時の `inside` の行で聞かれた呼出しを別に数えます。
- `breach.py NEW`（`--write DIR` で書き出す）：呼ぶ側が、本体の当たり前を1つだけ破る366本（誤り165本）。正解は、先頭の表 `NEED` です。`NEWLANG_PREMISE_WITHOUT=番号` を付けて流すと、記録を1つ切った時に気付くかが分かります。
- `chain.py NEW DIR|LIST...`（段2）：呼び先の前提を呼ぶ側へ運ぶ記録を調べます。動かない腕の外で `carried_lacks` が出ないか、本体の中の呼出しが全部聞かれたか、`rests_on` が `relies_on` を最後までたどった答えと同じかを見ます。`--hand` は、前提をそのまま渡すだけの関数の一覧です。

段0b（`Array<Option<u8>,4>` の専用の道を外す）の道具は `stage0b/` です。

- `old_cases.py`：外された試験（`p2045`、`p2050`、`p2058`）が作っていた119通りのプログラムを、`array_element(r, i)` の元の形（`.old`）と `element(array_span(r), i)` に直した形（`.nl`）で書き出します。試験の元は `git show 755ffe8b:tests/pNNNN/run.py` などを `/tmp/t35/old/` に置きます。
- `old_run.py NEW`：119通りを流します。結果は `old_run.tsv`。`old_vals.py` は、正しい64通りに値の `assert` を足して、sanitizerつきで動かします。
- `every_slot.py`：4つの枠の `None` と `Some` の16通り、2つの配列、4つの番号の128回の読みを、全部違う値で確かめる1本を作ります。
- `coord.py NEW COUNT`：`uintptr` の計算と関数と `assert` を一緒に使う乱数。答えを先に計算し、範囲を出る物は断ることを見ます。

`deadarm.py NEW [OLD]`（段3の前に足した軸）：来ない腕の中の1つの誤りと、同じ誤りを来る腕に置いた対の146本。誤りは10種類、腕の選び方は8通り。来る腕の誤りは必ず断る。来ない腕の方は、断ってもよいので、2つの版で比べます。受理した物はsanitizerつきで動かします。約5秒。リンクを持つノードの形はFの `f2665/deadarm35.nl`（Evidence `48e8c89ef`）を使います。main `755ffe8b` では、来る腕の67本を全部断り、来ない腕は67本のうち16本を受理します。
- `places.py NEW DIR|LIST...`（段2）：受理したプログラムの、ソースに書かれた呼出しの全部に、監査の行が場所ごとにあるかを数えます。

`HeapArray` のくり返し（#2688）と、欄の軸（#2687）を足した集合です。どちらも、実装を見る前に固定しました。

- `heaploop.py NEW`：くり返しが `HeapArray` を運ぶ246本（正しい188本＋長さの事実などの14本、誤り44本）。正しい物は、0〜6周、やめる周、確保の失敗を全部動かし、中身と長さから作った値を、この道具の中の模型と比べます。解放の回数も数えます。`flat` の60本は、くり返しを使わずに書いた同じ処理で、今のmainでも通ります。`--all` で1本ずつ。
- `unroll.py NEW`：上の誤りと長さの例を、くり返しを使わず5周分書き下した物に直して流します。mainが `HEAP-ARRAY-LOOP-PARAMETER` で全部断る間も、誤りが「ねらった理由で」誤りであることを確かめられます。
- `swaps.py NEW`：1つの欄だけが違う2人を、持ち主を作る・合わせる処理に通し、入れ替えて使う1,036本（正しい590本、誤り446本）。`--ids` が、試していない欄と処理を言います。
- `*-755ffe8b.txt`：第35回の開始のmainの結果。
- `apart.py NEW WHOLE.tsv SETS CORPUS [--given] [--called] [--list]`：`--check` は通るのにCが出ない物を、`whole.py run` の結果から拾い、Cの生成が言う事と入口の有無で分けます。`--called` は、全部の関数を1回ずつ呼ぶ入口を足して、もう一度Cを頼みます。入口を自動で作れない5本は、手で足した `apart5/` です。
- `memruns.py NEWLANGC ASSURANCE.py SEED PROGRAMS EDITS`：保証の記録（#2677）のための乱数。`assert` の値が、参照、span、配列、`HeapArray` の中身を通って来ます。正解は、両方の版をCにして動かし、どの `assert` で止まったかで決めます。
- `changes35.py`（`pairs35/`）：#2677 のための独立の208組。Bの新しい版（`4abe879a`）を判定するまで公開しませんでした。`--b`、`--judge`、`--check` は `../cycle34-sets/changes.py` と同じです。
- `zends.py NEW OLD SEED COUNT`：`exclusive ref<read,LifetimeDomain>` を受け取って根を終える関数（#2557）の乱数。同じ処理を、呼出しと、その場に書いた形の2通りで作り、その場に書いた方の古い版の答えを正解にします。

- `nb.py NORMAL HIDDEN ONLY LIST|DIR`: 本体を渡さない版の答えを、ふつうの版と、要約だけの版に比べる。
- `loopmix.py NEW [OLD] SEED COUNT`: 持ち主を運ぶくり返しを1〜3段重ねる乱数。腕の順を逆にした版と判定を比べ、受理した物はASanで動かす。`KIND=ptr`、`GOOD=1` で絞る。
- `carried.py OUTDIR COMPILER...`: 912本。くり返しが持ち主と一緒に運ぶ数を、替えた後も入口の数だと思い込むか。`carried_types.py` は `bool`、`u32`、`i32`、入れ子の積で同じ事を見る。main `4d43f5f0` は `ptr` の持ち主で16本を誤って受理する（`carried-results.txt`）。
- `pr2692/`: PR 2692 の判定で見つけた例。`entry-number.nl` は正しいがmainが偶然通す物、`main-accepts-wrong.nl` と `main-divides-by-zero.nl` はmainの誤受理。
- `outerdom.py OUTDIR COMPILER...`: 135本。`LifetimeDomain` を外に残した持ち主を、くり返しで組み直す、替える、入れ替える。`ptr` の写しを取る所と使う所を軸にする（`outerdom-results.txt`）。
- `follow.py SEED COUNT NEW [OLD]`（段3）：`ptr` をたどるだけの関数を呼ぶ乱数。3つのnode、2つのDomain、link、`ptr` の写し、`if` で選んだ `ptr`、呼出しをまたぐ `ref`、途中で終わるnode。正解は模型。`EASY=1` は要約だけで決まる物を増やし、`OWN=1` は選んだ持ち主とくり返しを足す。
- `after.py SEED COUNT NEW OLD [MORE]`（段3）：何も知らない仮引数を持つ定義が、呼んだ後に何を知るか。知り過ぎると、Domainを早く閉じる誤りが通る。古い版の答えと比べ、受理した物はASanで動かす。
- 段3は、要約を先に使う版（`-DNEWLANG_SUMMARY_RETURN=never -DNEWLANG_SUMMARY_ENTRIES=always`）でも流す。ふつうの版は、要約で通らない時に本体を開くので、要約の誤りが隠れる。
- `stage3-guards.txt`：段3の守りを1つずつ外した時、`follow.py`、`after.py`、`breach.py` の答えが変わるか。
- `close/`：締めの表と、それを作った台本。
- `r2686.py COMPILER`：独立Rの第35回の62本（#2686、commit `bb76304a` から読む。写しは置かない）。誤りの28本は全部断り、正しい34本のうち29本を受理する。通らない5本には印を付けた。**仕様が書いていない形4本**（P01-b、P02-b、P03-b、P04-b）と、**約束した形の未達1本**（P02-a）。読みは #2596 issuecomment-8302083116。1秒未満。受理に変わると `MET` と出る。

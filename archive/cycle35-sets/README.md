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

- `premises.py NEW NEVER DIR|LIST... [--every K] [--right]`：要約だけで決まる呼出しの全部に前提の一覧が付き、呼ぶ所で聞かれたか。断られたプログラムでは、断りが通った呼出しの全部が「前提が成り立たない」と言うかを見て、言わない物を `MISS` と数えます。
- `breach.py NEW`（`--write DIR` で書き出す）：呼ぶ側が、本体の当たり前を1つだけ破る366本（誤り165本）。正解は、先頭の表 `NEED` です。`NEWLANG_PREMISE_WITHOUT=番号` を付けて流すと、記録を1つ切った時に気付くかが分かります。
- `chain.py NEW DIR|LIST...`（段2）：呼び先の前提を呼ぶ側へ運ぶ記録を調べます。動かない腕の外で `carried_lacks` が出ないか、本体の中の呼出しが全部聞かれたか、`rests_on` が `relies_on` を最後までたどった答えと同じかを見ます。`--hand` は、前提をそのまま渡すだけの関数の一覧です。

段0b（`Array<Option<u8>,4>` の専用の道を外す）の道具は `stage0b/` です。

- `old_cases.py`：外された試験（`p2045`、`p2050`、`p2058`）が作っていた119通りのプログラムを、`array_element(r, i)` の元の形（`.old`）と `element(array_span(r), i)` に直した形（`.nl`）で書き出します。試験の元は `git show 755ffe8b:tests/pNNNN/run.py` などを `/tmp/t35/old/` に置きます。
- `old_run.py NEW`：119通りを流します。結果は `old_run.tsv`。`old_vals.py` は、正しい64通りに値の `assert` を足して、sanitizerつきで動かします。
- `every_slot.py`：4つの枠の `None` と `Some` の16通り、2つの配列、4つの番号の128回の読みを、全部違う値で確かめる1本を作ります。
- `coord.py NEW COUNT`：`uintptr` の計算と関数と `assert` を一緒に使う乱数。答えを先に計算し、範囲を出る物は断ることを見ます。

`deadarm.py NEW [OLD]`（段3の前に足した軸）：来ない腕の中の1つの誤りと、同じ誤りを来る腕に置いた対の146本。誤りは10種類、腕の選び方は8通り。来る腕の誤りは必ず断る。来ない腕の方は、断ってもよいので、2つの版で比べます。受理した物はsanitizerつきで動かします。約5秒。リンクを持つノードの形はFの `f2665/deadarm35.nl`（Evidence `48e8c89ef`）を使います。main `755ffe8b` では、来る腕の67本を全部断り、来ない腕は67本のうち16本を受理します。

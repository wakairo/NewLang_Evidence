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

`rights.py NEW [OLD] [--ids]`：くり返しが運ぶ持ち主と、その `ptr` の「書く権利」（#2684）。第33回と第34回の集合に無かった軸です。正しい2,292本、誤り1,272本、2つの版で約30秒。`peer.py` は、持ち主の中身の欄に入れた `ptr` の権利の24組です。

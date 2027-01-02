# 本体を隠した版（#2596、第35回、P）

`no-bodies.patch` は `stage2.mbox` の上に当てる。組む時は `-DNEWLANG_SUMMARY_RETURN=never -DNEWLANG_SUMMARY_ENTRIES=always`。

定義を1度検査して要約を作った後、ほかの関数の本体（構文木と原文）を指す番地を、読めば必ず落ちる値に替える。その間に、定義、入口、Cの組立ての計画を行う。隠したまま落ちなければ、呼ぶ先の本体は読まれていない。保証の記録だけは、最後に原文を読む（判定とCには使わない）。

- `nbrun.py NORMAL NOBODY LIST STRIDE OUT`: 判定、断る理由、Cが出るかを比べる
- `nbval.py NORMAL NOBODY LIST STRIDE OUT`: 両方のCをASanとUBSanで組み、`main`、数の関数を `export(c)` にした呼出し、確保と解放の順と大きさ、確保を1つずつ失敗させた時を比べる
- `loop_copy.py`: 「結果はどの引数の写しか」と、くり返しの取替えを組んだ例

限り: 値を見るのは、数と `bool` だけを受け渡す関数と、`main` の中の `assert` まで。

# p2479 · #2479（責務を持ち運ぶ形）の確認道具と結果

基点は NewLang_Compiler の main `3205cd0e`、変更は branch `claude/project-thread-e26tky` の `81793ad0`。

- `tools/sweep.py <旧newlangc> <新newlangc>`: 既存の全 `.nl` の結果を前後で比べる（約15秒）。
- `tools/asanall.py <ASanのnewlangc>`: 全 `.nl` をASanのcompilerに通す（約40秒）。
- `tools/carrier.py <newlangc> <seed> <件数> [neg]`: 積・関数・確保・解放を乱数で組み合わせ、独立した評価器の値とnativeを比べる。`neg` は責任を1つ壊した例。
- `tools/shrink.py`: 失敗例の縮小。
- `tools/run.sh <newlangc> files…`: CHECKからnativeまで1件ずつ流す。
- `probes/`: 手で書いた例。名前の `_ok` は受理の予想、`_neg` は拒否の予想、`_any` は現状を記録するだけの例。`results.txt` は変更前（base）と変更後（new）の結果。

`c1_ok`、`k1_ok` が `P5-DUPLICATE-BINDING` で止まるのは、同じscopeで名前を使い直しているため（#2479 で判断待ち）。

- `tools/carrier2.py`: `carrier.py` に、grantとDomainを関数経由で運ぶ書き換えを加えたもの（受渡し、確保失敗時に受け取った責務を返す形）。
- `t2481/`: Tの公開分（#2481、commit `ab1b132d`）の測定結果。`branch-81793ad0` はこのbranch、`merged-trial` は下の統合の試し。
- `merge-trial/resolve-2475-after-2476.patch`: `81793ad0` に #2476（`3d7d898`）、#2475（`7fc2a74`）の順で合わせたときの衝突の解き方。#2475 の `different_objects` が範囲外を読む箇所の修正を含む。採用版ではなく、確認用。
- `results.txt` は最初の版（`b011b9ec`）の結果。その後に足した例（`b_`）は含まない。

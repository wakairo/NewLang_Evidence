# 第10回で足した規模の軸（#2503 の3）

`scale10.py NEWLANGC OUT.tsv --native gcc-14`。前の軸は `../cycle9-scale/scale.py` のまま使う。

- `call/*`: 関数を n 回呼ぶ。`ref` は配列を借りて渡す今の書き方、`span`・`mid`（関数の関数）・`option`・`overlap`（重なる2つ）はspanの引数。
- `element/*`: 16〜1,024要素の配列の、実行時の添字での読取り、全要素の書込み、関数での写し。`ref` と `span` を同じ処理で比べる。
- 全部が正しい入力。1か所誤らせた相手は、すべての大きさで断られること。
- CHECKの時間は3回のうち最短（ミリ秒）。
- `baseline-5c5ecc33.*` は新しい軸、`old-axes-5c5ecc33.*` は前の15軸の、mainの結果。

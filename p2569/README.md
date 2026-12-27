# 書いていない欄の事実を残す（#2569、第17回）

候補は NewLang_Compiler の PR 2577（`0a88f9bd`、PR 2566 の `685520fe` の上）。比べた基点は PR 2566 の `3a81021b`。

| ファイル | 使い方と、何が分かるか |
|---|---|
| `fuzz.py COMPILER FROM TO [--run]` | 乱数のプログラムを、判定と小さい入力での模型で比べる。`UNSOUND` は誤受理、`NO C` は検査を通りCにならない例。`--run` は、10本に1本を決まった値で呼んで動かす |
| `runs.py COMPILER FROM TO` | 上の `--run` に当たる例だけを流す。`main refused` は「定義は通るのに呼ぶと断られる」例 |
| `shrink.py COMPILER SEED` | `main refused` の例を小さくする |
| `hand.py`、`hand2.py` | 手書きの良い例（`+`）と悪い例。`!!` は期待と違う物。`hand2.py` の `+nestloope` は、直す前からの制限で断られる |
| `break.sh NAME FILE OLD NEW` | 守りを1つ外したコンパイラを作り、`fuzz.py` と `hand.py` が見つけるかを試す（`/tmp/b/sab/src` に写しを置く） |
| `compare.py OLD NEW OUT SET...` | 公開の集合で、判定、診断、時間を比べる |
| `public-compare.txt` | 22,927本の比較の結果 |

落とし穴

- 具体的な場所への `struct` 全体の書込みは、欄ごとの書込みに置き換えられない。Cを出す側が、場所の値と書いた値が同じ番号であることを確かめているため。代わりに、場所に「中身が変わっていない」印（`kept_from`、`kept_at`）を付けた。
- 「定義は通るのに、決まった添字で呼ぶと断られる」例は、`--check` だけの乱数では見えない。必ず `runs.py` も流す。
- 試験の途中で、使っているコンパイラを作り直さない。写しを使う。

# 第13回の統合版の測定（#2528、2026-12-26）

候補: `4d83a10d0b708e77d5bffb6e15fa27d2734012e5`（PR 2532、1本目の `2fea4de4` を含む）。基点は main `fb4fdf46786330fbc5faffdc7bafcf24e0b5e110`。

| file | 中身 |
| --- | --- |
| `shapes-public.*`、`loops-public.*`、`places-public.*` | くり返しの3つの集合（`cycle12-loops`、`cycle11-loops-fields`）。入れ替わる72対は shapes の `two states that swap` |
| `copy-public.*`、`split-public.*` | 一括コピー。`split` は `main` を分けた物 |
| `hidden-totals.md` | 非公開分の件数だけ |
| `same-output.txt`、`uncalled.txt` | mainとの判定と生成Cの比較、`main` を空にした数え方 |
| `loopfuzz.txt`、`swapfuzz.txt`、`contradict.txt`、`mutdef.txt`、`mutate-shapes.txt` | 乱数 |
| `lost.jsonl` | 乱数で、mainが受理して候補が断った234件 |
| `oneside-*.txt` | いつも同じ側に決まる条件を持つ関数の数 |
| `times.md`、`cost.md` | 集合全体のCHECKの時間と、7つの入力の命令数 |

判定の一貫性（`cycle13-consistency` の functions、callers、lines、hosts）は、`4927da4f` の結果と1行も違わない。
この回に、候補の後で足した道具: `cycle13-consistency` の `swapfuzz.py`、`oneside.py`、`times.py`、`slow.py`、`mutdef.py`。固定した集合ではない。

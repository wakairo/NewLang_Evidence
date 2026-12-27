# 旧C17経路の撤去、第17回（#2476、Track P）

- 撤去の実装は Compiler の PR にある。ここには、作った時の道具と結果だけを置く。
- `removed-tests.txt`：消した試験310件の名前。
- `nonlivetail63.tsv`：`LiveTail` を使わないのに、撤去で生成Cの文字が変わる原本63本。確保を1回ずつ失敗させて動かした回数と、Cの行数。
- `tools/swc.py A B`：追跡している `.nl` 全部で、判定、生成Cの文字、メッセージを、既定、`--check`、`--contracts=assume` の3通りで比べる。Compilerのcheckoutで流す。
- `tools/other.py B`：`LiveTail` を使わない原本で差が出た物を、両方のCで動かして比べる。両方がリンクできない時も「同じ」と数えるので、`nonlivetail63.tsv` は別に、全部がビルドできたことを確かめて作った。
- `tools/pe.py`、`fn.py`、`blank.py`：消す時の道具。`own*.py`、`addrows.py`：`if` の両腕が同じ持ち主を返す形（PR 2575）の調べ。
- `tools/contents.py A B CLANG`：63本を両方のCで動かし、名前が受け取る値、解放の直前のノードの中身、確保の失敗を比べる。GCC 14 と Clang 23 の `-O0`（UBSan）と `-O3`。1,352回で差は0。わざと壊した77個は、77個とも見つけた。
- `tools/reach.py`、`covrun.py`：検査を1つ残すか消すかを決める時に、普通のプログラムがそこを通るかを見る。通らなくても、CHECKの記録を調べる単体試験が使うことがある（`caller_old_copy_link` は、p2208 と p2212 が使っていた。`.nl` の比較では分からず、消してから単体試験で分かった）。
- `tools/cedit.py`、`prune_cmake.py`、`orphans.py`、`names.py`：Cの関数、CMakeの登録、使われない試験のファイルを消す時の道具と、登録の前後の比較。

# p2429/stage-b — #2429 段階B（ノードの形を固定しない）

- 基点: main `edda6c4ccd44c9b7a31e8a0c7f5be98003921ce6`。環境: GCC 14.2.0、`-DNEWLANG_FRONTEND_ONLY=ON`、Debug。
- `results.txt`: 各道具の最後の結果。`ctest-run1.txt`、`ctest-run2.txt`: 全CTestの1周目と2周目の失敗と合計。
- 試験の生成器と評価器の本体は、compiler側の `tests/p2429/nodes.py`。下の道具はこれを使う。
- `tools/nf.py NEWLANGC 始 終 [native]`: 乱数の形とプログラムを、確保失敗つきでnativeと評価器の両方で動かして比べる。
- `tools/neg.py`: 責任を1つ壊した乱数の例。評価器が「壊れている」と確かめたものだけを流し、診断の種類ごとに数える。
- `tools/neg2.py`: 手書きの負例。`None` と分かる腕、不明、終了済み、loopの入口だけ `None`。
- `tools/eq.py`: fieldの順、名前、型名、無関係な宣言だけを変えて、判定が同じかを見る。評価器は要らない。
- `tools/ren.py`: compilerの既存の `.nl` のうちリンクを持つもの全部で、field名だけを変えて判定を比べる。
- `tools/mix.py`: ノードと、普通の値・別のノードへの確保を1つのプログラムに混ぜる。
- `tools/decl.py`、`variants/`: 生成器が作らない宣言（入れ子、リンクだけの内側のstruct、互いに指す2つの型、別の型へのリンク、5本のリンク、`i64`）。
- `tools/lex.py`: `ptr_from_ref` で作る、局所変数のノードのリンク。`{リンク, u8}` の形だけが通る（変更前から）。
- `tools/{cases,cases2,nl,p1393}.py`: 既存の試験の中でPythonが作る例を、いまの判定と比べ、新しく通る例をnativeで動かす。
- `tools/scale.py`: 全部が生きている双方向の鎖の検査時間。`tools/red.py`: 例を小さくする。

# 試験の書き換えで、失った検査範囲が無いか（第16回、#2476、#2558 の5）

- `cover.py BUILD BEFORE AFTER [除くファイル…]`: 前のプログラムが通り、後のプログラムが1本も通らない、コンパイラの行を、関数ごとに出す。
- BUILD の作り方: `cmake -S TREE -B BUILD -DCMAKE_BUILD_TYPE=Debug -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_C_FLAGS="--coverage -O0" -DCMAKE_EXE_LINKER_FLAGS=--coverage` （GCC 14）。約2,800本を2回通して約1分。
- BEFORE と AFTER には、残りの `.nl` も全部入れる。別の試験が通る行は、失ったと数えないため。
- `trial-conv.md`: 試し流し（165本のうち `LiveTail` の148本を第14回の `conv.py` で置き換え、17本は外した）。
- `purposes.py`: `LiveTail` の全プログラムを、前の検査と、 `struct` を宣言した一般の検査で比べる。正しい物は乱数で壊し、一般の検査が通した物を、確保を1つずつ失敗させて動かす。
- `same_run.py`: 専用の経路のCと一般の経路のCで、確保、解放の順番、解放の時のノードの中身を比べる。
- `p2564-*.md`: PR 2564（ `02910586` ）の結果。 `p2564-lines.md` は、専用の出力器を止めた時（ `nl_checked_c_node` の頭に `if (getenv("STOP")) return NL_NODE_C_UNSUPPORTED;` を足した写し）に、誰も通らなくなる行の全部。

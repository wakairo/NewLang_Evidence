# structの欄を読み書きするC側の補助関数を、一覧から作る試し（Compiler #2531、Jojiの提案）

- `fields.py`：一覧（`state.list`）から、Cのヘッダ（`state_fields.h`）とPankの宣言（`state_fields.nl`）を作る。製品用ではなく、案が成り立つかを見るための小さな道具。
- `cases.txt` と `result.txt`：欄の種類と型の食い違い39通り。`sh check.sh` で作り直せる（gcc-14 14.2、clang 18.1）。
- `body.nl`、`use.c`：試作のコンパイラ `a3e7f9f0`（Fの審査前）で通しで動かした例。
  `cat body.nl state_fields.nl > all.nl; newlangc --emit-c-library out all.nl --c-header state_fields.h`、
  その後 `gcc-14 -std=gnu17 -O2 -fsanitize=address,undefined -I. use.c out.c out_extern.c`。
  `u32(16)` を `u32(17)` に変えると、`SPAN-ELEMENT-BOUNDS` で断られる。

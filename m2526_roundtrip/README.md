# Cとの往復の設計表の材料（Compiler #2526 の2）

- `reach.py`：条件の型の表（TSV）から、足す順番ごとに届く件数を出す。`example.tsv` は作り物の例で、実際の題材ではない。
- `header_check/`：手書きのC。Pankのコンパイラの出力ではない。gcc-14（14.2）と clang 18、`-std=gnu17 -O2`。
  - `gen.c`：製品のヘッダを読み込み、宣言の型の食い違いをCコンパイラに見つけさせる形。`-DBIG`（fieldが前に増える）は通り、`-DBADFN`、`-DBADFIELD`、`-DBADCONST` は止まる。`-DREFFIELD` は、同じ大きさの別の型のfieldへ `uint64_t *` を作る形で、gcc-14 は拒否、clang は警告。
  - `alias.c`：それをキャストで黙らせると、gcc-14 でも clang でも `-O0` は2、`-O2` は1になる。
  - `re.c`：glibc では `realloc(p, 0)` は NULL、`malloc(0)` は NULL でない。
- `counts/`：Vが書いた条件の型（Compiler #2526 issuecomment-8080204904）をそのまま写したもの（`reach`＝入る、`stop`＝止まる見込み）と、「渡した物の中を指す番地を返す」を `ret` として分けた版（`*_ret`）。
- `header_check/cond_owner.c`：「成功した時だけ持ち主が移る」を、結果の直和として組む手書きのC。gcc-14 `-O2` で手書きの分岐と同じ仕事になる。clang 18 でも命令数は同じ。
- `probes/`：main fb4fdf46 の `newlangc --check`。`plain.nl` だけ通り、`Allocation`、`HeapArray`、それを含む積を運ぶ直和は `SUM-PAYLOAD-PROFILE` で断られる。
- `header_check/pointer_field_missed.c`：`gen.c` と同じ「大きさと符号」の照合は、ポインタの欄を `u64` と書いた宣言を見逃す（gcc-14、clang 18）。`pointer_field_stopped.c` の `_Generic` の形なら、どちらも止める。

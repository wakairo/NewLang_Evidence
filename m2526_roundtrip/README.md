# Cとの往復の設計表の材料（Compiler #2526 の2）

- `reach.py`：条件の型の表（TSV）から、足す順番ごとに届く件数を出す。`example.tsv` は作り物の例で、実際の題材ではない。
- `header_check/`：手書きのC。Pankのコンパイラの出力ではない。gcc-14（14.2）と clang 18、`-std=gnu17 -O2`。
  - `gen.c`：製品のヘッダを読み込み、宣言の型の食い違いをCコンパイラに見つけさせる形。`-DBIG`（fieldが前に増える）は通り、`-DBADFN`、`-DBADFIELD`、`-DBADCONST` は止まる。`-DREFFIELD` は、同じ大きさの別の型のfieldへ `uint64_t *` を作る形で、gcc-14 は拒否、clang は警告。
  - `alias.c`：それをキャストで黙らせると、gcc-14 でも clang でも `-O0` は2、`-O2` は1になる。
  - `re.c`：glibc では `realloc(p, 0)` は NULL、`malloc(0)` は NULL でない。

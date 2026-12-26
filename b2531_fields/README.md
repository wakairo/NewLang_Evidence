# #2531 structの欄をC側の補助関数で読み書きする費用

試作 `a3e7f9f0`（Fの審査前）で測った。コンパイラは変えていない。

- `product.h`: 製品のstructと、欄を1つ読む・書くだけの `static inline`。`field.nl`: それを使うPank
- `direct.c`: 同じ形のC（`-DHELPERS` で `helpers.c` の関数を呼ぶ）。`host.c`: 呼ぶ側。`run.py`: 測定。`out.txt`: 結果

```
# NLC=試作のnewlangc
for m in check assume; do $NLC --emit-c-library field field.nl --c-header product.h --contracts=$m; mkdir -p $m; mv field.c field.h field_extern.c $m/; cat $m/field.c $m/field_extern.c > $m/one.c; done
python3 run.py gcc-14 clang
```

「同じファイル」は、生成された2つのCをこの順でつないだもの（もしも。コンパイラにその出力は無い）。

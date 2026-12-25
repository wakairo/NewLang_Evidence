# 第12回の候補の測定（#2517、2026-12-25）

候補: `93776a1f4d564c343058021b9157a539a92c59b3`（PR 2521、入口と `copy_elements`）と、それにくり返しの証明を足した `ba224ea385a382fef192023e7c49bf0b73c93239`（PR 2522）。基点は main `4be6b5865c51e4da9712732defc1b66e1b08cb8e`。

| file | 中身 |
| --- | --- |
| `loops-public.*`、`places-public.*`、`shapes-public.*` | くり返しの3つの集合。ba224ea3 |
| `entry-public.md`、`entry-rules.md` | Cからの入口。両方の候補で1文字も違わない |
| `copy-public.*`、`copy-overlap-public.*` | 写す操作。後の方は、`main` を分けた重なりの分。前の方は両方の候補で同じ |
| `hidden-totals.md` | 非公開分の件数と、停止の番号の分布。ba224ea3 |
| `same-output-ba224ea3.txt` | mainと、判定と生成Cをバイト単位で比べた結果 |
| `loopfuzz-seed3.txt`、`loopfuzz-seed4.txt` | loopの乱数。seed 3 は main、`a851b214`、ba224ea3 の比較 |
| `mutate-loops-ba224ea3.txt`、`mutate-copy-93776a1f.txt` | 正しい例を1〜2か所変えた乱数 |
| `cost-*.md` | CHECKの命令数 |

**証拠にならないもの:** `two states that swap` の72対は、安全な側も断られる。ba224ea3 がこの形を正しく調べているかは、この集合では分からない。

# 第19回の仕様の文案（Track M）

main `73012644` に、番号の順に `git apply` で当てる。

- `1-recursion.patch`：A17（再帰）。採用ずみ。再帰のPRと同時にmainへ入れる。
- `2-numbers.patch`：A18（範囲の大きさの上限と、数の関係の下限）。**保留。mainに当てない。** オーナーが2026-12-28に、仕様の約束はまだしないと決めた。実装が通すことは妨げない。後で採る時は、errata の「決定」の欄と DI-063 を埋め、signed の割り算の文をFに見てもらう。
- `ok_binary_known10.nl` は、長さが分かっている配列の二分探索（Fの指摘。まだ動かしていない）。
- `examples/`：`ok_` は受理してほしい例、`bad_` は断るべき対照、`div_` は除数。どれも安全な `div_` のうち 5、6、9、A、B、C を main は断る。
- `check_relations.py`：6ビットの `usize` で、文案の関係を全数で確かめる。
- `bounds.nl`、`bounds.c`：確保とCの入口の境界値。確保は、`calloc` を記録するだけの関数に差し替えて確かめた。

第18回の `cycle18_spec/spec.patch` は、A17 のほかはmainに入った。

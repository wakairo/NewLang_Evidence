# F #2480 — 第4版、`by` の (b)、`join` の照合

- [`MAPPING.md`](MAPPING.md)：第4版の17行と骨子の対応。書いてよい関数の集合Wへの依存。
- `join_exhaustive.py` / `.txt`：Mが投稿したソースから書き直した `join` 、`unlink` 、`insert_after` 、`try_remove` を、ノード1〜5個の、約束を満たす全部の状態と全部の引数で動かす。`x still linked after unlink` の1,207件は、すべて自分だけを指すノード（`join(e, e)` で作れる）。

# B #2480 — 動的に伸び縮みするリスト：所属の `loop` 規則と `try_release` の使い捨て試作

[NewLang_Compiler #2480](https://github.com/wakairo/NewLang_Compiler/issues/2480) のBの欄。基点は main `3205cd0e`。
**Pankのコンパイラの改造ではない。** 小さな別の言葉の検査器（`mini.py`）、独立の実行器とC17出力（`run.py`）。仕様でも製品のコードでもない。

本物のコンパイラの写しでの続きは [compiler/](compiler/README.md) 。以下は、その前の小さな検査器の説明。

## 検査器が持つ状態

ノードの形、個数、順序は持たない。持つのは次だけ。

- どのポインタの値が「この集合の生きたノードを指す」か（コピーは同じ値。見えている値の全部が対象）
- どの2つの値が別のノードと分かっているか
- どの権限（確保、集合）を持っているか

ノードを終えたら、同じ集合・同じ型で、別だと分かっていない値を**全部**失う。残す理由を挙げる向きで書いてある。
`loop` の先頭は、入口の事実から始めて、全 `continue` で成り立つものだけに減らす。

## ファイルと再現（GCC 14.2、Python 3.12）

| | |
| --- | --- |
| `python3 t.py` | 手書きの例。受理した例は、確保を1回ずつ失敗させながら実行器とASan付きnativeを比べる → `out/samples.txt` |
| `python3 v.py V2480 good` 、`bad 0` 、`bad 1` | Track Vの固定試料（Evidence `37b97c8dfb9b` の `v2480/`）と、同じ意味の誤り → `out/v-good.txt` 、`out/v-faults.txt` |
| `python3 mform.py V2480` | Mの完成形の関数を写したもの。`m2` は、Mの第2版が挙げる「別だ」の事実だけに絞った検査 |
| `python3 fcases.py` | Fの反例1〜7。規則を外した検査器で受理させ、ASanで走らせる → `out/f-cases.txt` |
| `python3 fuzz.py 秒 種` 、`fuzz_native.py 0 3` | 乱数。`fuzz_native.py` は `fuzz.py` が残した例をCで照合 |
| `python3 bench.py V2480` | 費用 → `out/cost.txt` |
| `pank/*.nl` | 今の `newlangc`（main `3205cd0e`）での停止位置 |

`fuzz.py` は時間で止まるので、本数は機械によって変わる。

## 限界

- 貸出（`ref`）、sumや配列の中のリンク、再帰（拒否する）、`Replaceable` は無い。
- フィールドを指すポインタは、反例3のためのu32の読取りだけ。乱数には入っていない。
- `v-faults.txt` の誤りの入れ方はBの読み。公式の分類はVが決める。
- 乱数は、`carry_dis` と `cap` という2種の壊し方を見つけられなかった。どちらも `fcases.py` の手書きの例では見つかる。乱数の違反0は、証明ではない。

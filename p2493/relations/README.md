# 値どうしの関係（#2493、第10回）

コンパイラを使わない評価器で照合する乱数。受理したのに範囲外、負の差、0で割る計算が出たら誤受理。

| 道具 | 何を作るか | 使い方 |
| --- | --- | --- |
| `armfuzz.py` | 腕、loop、match、関数の中で確認や計算をしてから合流する | `python3 armfuzz.py COMPILER 本数 種 [比較先]` |
| `relfuzz.py` | `6 - off` を積、直和、合流、loopの結果で運ぶ | 同じ |
| `callfuzz.py` | 関数の結果。早い `return`、違う値で2回、2段の呼出し | 同じ |
| `scale.py` | 合流の段数を延ばした時の時間と受理 | `python3 scale.py BUILD…`（`$W/BUILD/newlangc`） |
| `mutants.py` | 守りを1つ外した版を作り、試験と乱数が気付くか | pathは作業環境のもの。書き換えて使う |

`leak*.nl` は main `5c5ecc33` と `5aaca263` が受理する、範囲外を読むプログラム。修正は PR #2504。

0件を根拠にする前に、main `5aaca263` を同じ種で流し、誤受理が出ることを確かめる（armfuzz 種7 の4万本で5、callfuzz 種1 の4千本で3）。

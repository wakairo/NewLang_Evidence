# fieldの直接読みと、確保を選ぶ関数の修復（#2506、第11回、PR #2512）

`loop` の関係は第12回へ送った。作りかけは `loop-next/`。

| 道具 | 何をするか | 使い方 |
| --- | --- | --- |
| `loopfuzz.py` | 長さを知らない関数の中で、条件、loop、fieldの書換えを混ぜる。受理した関数を、コンパイラを使わない評価器で400通りの入力にかける。CHECKが受理してC17で止まる数（`NOT-EMITTED`）も数える | `python3 loopfuzz.py COMPILER 本数 種 [比較先]`。`NEAR=1` は正しい形に近い例を増やす。`OUT=` は出力先 |
| `emitcmp.py` | 2つのcompilerで、CHECKとC17の終了コードを並べる | `python3 emitcmp.py A B FILE…` |
| `cost.py` | 入れ子の `if`、何度も呼ぶ関数、断るプログラムのCHECK時間 | `python3 cost.py 比較先 COMPILER [名前の一部]` |
| `chooser/arg.py` | 確保を選ぶ関数を、引数、入れ子、struct、`match` などに直接書く形 | ASanつきのcompilerを渡す |
| `chooser/world.py` | 引数の中の `if`、`match`、`loop`、貸出し、確保。mainにも同じ欠陥があるかを見る | 同じ |
| `chooser/rnd.py` | 選ぶ関数を乱数で入れ子にする | `python3 rnd.py 種 本数 COMPILER` |
| `chooser/mutants-kept.py` | 残した守りを1つずつ外した版を作る | pathは作業環境のもの |

- 結果は `logs/kept-83200cf7.txt`。誤受理0。
- `examples/endless-in-match.nl`: `match` の腕に、抜けない `loop` を置くと、CHECKは受理しC17は出せない。main 077e340f も同じ。乱数の `NOT-EMITTED` で最後に残るのは、縮めた範囲では全部この形。
- `examples/lost-*.nl`: 前の版が断った2本。今は受理する。
- 教訓1: 矛盾する腕で「合う事実を順に残す」と、結果が事実の順番に左右される。CHECKとC17の前の証明は順番が違うので、CHECKだけが受理する例ができた。証明に使った事実だけを見る形に直して消えた。
- 教訓2: `main` から具体的な数で呼ぶ例では、定義の誤受理が呼出しの検査に隠れる。負例は、関数を呼ばない `main` と組にする。

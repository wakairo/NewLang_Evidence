# Pankらしい書き方の検討（#2572、第17回）

コンパイラは main `a5341244`。既にある `full-move/pico/` の道具と試験を使う。

| 場所 | 中身 |
| --- | --- |
| `guide/` | AIの試験（#2568）へ渡す短い手引き `GUIDE.md`。**使う版は #2568 に書いた commit。** 例と診断の照合は `check.py` |
| `doc/` | 文書 `docs/Pankish_Style.md`（NewLang_Compiler）の照合。`check.py` は例と誤りの CHECK（結果 `check.txt`）、`native.py` は1章と2章の例の実行（結果 `native.txt`） |
| `pico/` | picohttpparserの解析を「切って、部分を渡す」形にした `p3.nl`。`run.sh` は上流の試験と元のCとの比較、`count.py` は組の数と、働かない早い `return`、`speed.sh` は速さ |
| `cursor/` | オーナーの助言（2026-12-27）の「先頭、範囲、その中の位置」を持つ `struct` と関数群。`a.nl` 入力は隣、`b.nl` Cの `struct`、`c.nl` 入力を持つ、`d.nl` 切って渡す。`wrong/` は誤りの例、答えは `wrong.txt` |
| `never/` | 「ここには来ない」の宣言（オーナーの問い、2026-12-27）。仕様の仮の文 `UNREACHABLE_DRAFT.md`、その例の照合 `draft.py`、来ないと示せる枝を数える `dead.py`（計測用の差分 `dead.patch`。受理は変えない。試験2,871本で終了コードと出力が同じ）、P2の10の枝を `assert` にした時の速さと、植えた誤り `stop.py` |
| `two/` | 入力を2つ使う仕事を3つの形で。`swap.py` は取り違えを1つずつ入れる |

- `pico/run.sh`：gcc 14 は `-O3` と ASan・UBSan、Clang は `-O3` で、上流の7つと、解析682,048回、復号約75万回が一致した。**Clang の ASan はこの環境に部品が無く、流していない。**
- 途中で当たった実装の漏れ（#2557 の G7 として既知、issuecomment-8096127706）：`Option<u8>::Some(u8(c))`（`c` は `i32` か `u32`、範囲は確かめ済み）は CHECK を通り、Cの生成で `V1-BACKEND-UNSUPPORTED` になる。`let y = u8(c);` と先に名前を付ければ通る。

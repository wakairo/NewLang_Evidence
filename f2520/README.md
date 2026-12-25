# #2520：埋めない確保の文（§3.2d）と、棚卸しへの反例

- `pairs.py`：`HeapPrefix` の、断るべき形と通すべき形の対（16組、29本）。**未実装なので、まだどの版でも意味のある結果は出ていない。** 実装された版に流す。`!!!` は誤受理、`?` は正しい形の拒否。
- `today-*.nl`：main `4be6b586` の `--check` の結果。
  - `today-block-once` 受理、同じ本体をくり返す `today-loop-same-body` 拒否：貸出のブロックは「1回だけ動く」として検査される。`today-block-release` も受理。
  - `today-nested-loans`、`today-same-struct-twice` 受理：同じ持ち主に別の `ref` から届く形は、今も書ける。
  - `today-body-alone` 受理、`today-body-called` 拒否：関数の本体は、呼出しごとの検査があって初めて安全。
  - `today-push-name` 受理、`today-store-name` 拒否：核の名前を増やすと、既存の関数名とぶつかることがある。
- `realloc0.c`：`realloc(p, 0)` の `NULL` を失敗と読むと二重解放（gcc-14 とglibc、ASan）。
- `pairs.py` の `push-false/ok` は、受理しても安全だが必須ではない（仕様 `b98d2390`）。`count-is-capacity/ok` は、範囲を1回だけ取る形に直した（評価のたびに長さが別の値になるため）。
- `assert/`：`assert` の事実が、別の枝、`loop` の別の枝、矛盾、書換えの後、利用者が定義した `assert` へ漏れないか。main `4be6b586` では `arms`（両方の枝で約束）だけ受理、ほかは拒否。`unchecked assert` の実装にも同じ形を流す。
- `ints.py`：整数の3つ（#2520、§§5.5a、5.6）の対23組。答えは全部の `u8` の値で決める。未実装なので、結果はまだ無い。

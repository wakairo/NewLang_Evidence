# #2520：埋めない確保の文（§3.2d）と、棚卸しへの反例

- `pairs.py`：`HeapPrefix` の、断るべき形と通すべき形の対（16組、29本）。**未実装なので、まだどの版でも意味のある結果は出ていない。** 実装された版に流す。`!!!` は誤受理、`?` は正しい形の拒否。
- `today-*.nl`：main `4be6b586` の `--check` の結果。
  - `today-block-once` 受理、同じ本体をくり返す `today-loop-same-body` 拒否：貸出のブロックは「1回だけ動く」として検査される。`today-block-release` も受理。
  - `today-nested-loans`、`today-same-struct-twice` 受理：同じ持ち主に別の `ref` から届く形は、今も書ける。
  - `today-body-alone` 受理、`today-body-called` 拒否：関数の本体は、呼出しごとの検査があって初めて安全。
  - `today-push-name` 受理、`today-store-name` 拒否：核の名前を増やすと、既存の関数名とぶつかることがある。
- `realloc0.c`：`realloc(p, 0)` の `NULL` を失敗と読むと二重解放（gcc-14 とglibc、ASan）。

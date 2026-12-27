# §18.1e：両腕が違う持ち主を選ぶ形（2026-12-27、main ba1dbf77）
- `DRAFT_18_1e.md`：文案（未採用。採否はJoji）。
- `other_owner.py`：Tの道具の写し（`gcc-14` を呼ぶよう変え、`-Werror` を `-Wall` にした）。結果は `other_owner_result.md`。
- `more.py`、`m2.py`〜`m5.py`：Mの例。`cd` でここに入り `python3 X.py <newlangc>`。結果は同名の `.tsv`。
- `known_condition.py`：条件が定数でも、選んだ後に元のポインタを使えないことを見る（main ce8024e5。断る）。いつも片方を返す関数の後では使える（今の仕様のまま）。
- `../../cycle18_spec/spec.patch`：採用の文（§18.1e、§34.2、DI-036。main ce8024e5 に当たる）。
- `cycle.py`、`cycle.tsv`：互いを指す2つのノードから選ぶ例。正しい例は、答えの値も `assert` で確かめる。

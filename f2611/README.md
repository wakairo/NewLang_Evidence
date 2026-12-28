# 消えた注意（`UNENTERED-ARM`）の分類（第21回、Track F。#2615 の5節、#2611）
題材はTの `cycle20-summary/corpus.py` の `mix`（種 60000000〜）、`refs`、`refs-big`。Tの `archive` を `/tmp/tm` に取り出して使う。
- `notes33.py`、`notest1.py`：3つの版の注意の差を集める（後者は PR 2612 の前の main `b82b021c` が基準）
- `truth33.py`、`trutht1.py`：注意が「来ない」と言う側に、来れば止まる `assert` を入れ、Tの解釈器で動かす
- `arm33.py`：同じ側に必ず誤る式を入れ、注意が戻るかを見る（戻れば、証明無しで通る所は黙っていない）
- `min777.nl`：証明の無い割り算が、注意無しで通る最小の例（受理は正しい）

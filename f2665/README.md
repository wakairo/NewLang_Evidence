# 第33回、選ばれた持ち主を1つの値として運ぶ規則の負例（#2665、F）

2027-01-01、候補を見る前に固定。元のmainは `a674fc06`。

- `chosen.py 出力先`：負例と、同じ形の安全な対照、589本（`set.tar.xz` が固定した物）。名前は「族/何をする/選択の場所/間に置く物」。`own`＝`ptr`＋`Allocation`＋`LifetimeDomain`、`own2`＝Domainを外で共有する形とリンク、`heap`＝`HeapArray`
- `label.py newlangc`：印の確かめ。条件を定数4通りにして、良は全部通り、悪は断られることを見る
- `run.py newlangc…`：両方の入口（`--check` とCのライブラリ）で比べ、受理した物を、条件4通り×確保の失敗12通りで ASan＋UBSan＋漏れの数えで動かす。生成Cの解放は `free` への関数ポインタなので、漏れは malloc／calloc／free を包んで数える

名前に `D` が付く対照は、仕様では正しいが、仕様の下限の外かDeferredなので、断られてもよい。
- `shared-domain-passes.nl` と `own-domain-refused.nl`：同じ選択で、Domainを外で共有すると通り、所有者の中に持つと断られる対（main `a674fc06`）

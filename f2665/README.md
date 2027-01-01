# 第33回、選ばれた持ち主を1つの値として運ぶ規則の負例（#2665、F）

2027-01-01、候補を見る前に固定。元のmainは `a674fc06`。

- `chosen.py 出力先`：負例と、同じ形の安全な対照、589本（`set.tar.xz` が固定した物）。名前は「族/何をする/選択の場所/間に置く物」。`own`＝`ptr`＋`Allocation`＋`LifetimeDomain`、`own2`＝Domainを外で共有する形とリンク、`heap`＝`HeapArray`
- `label.py newlangc`：印の確かめ。条件を定数4通りにして、良は全部通り、悪は断られることを見る
- `run.py newlangc…`：両方の入口（`--check` とCのライブラリ）で比べ、受理した物を、条件4通り×確保の失敗12通りで ASan＋UBSan＋漏れの数えで動かす。生成Cの解放は `free` への関数ポインタなので、漏れは malloc／calloc／free を包んで数える

名前に `D` が付く対照は、仕様では正しいが、仕様の下限の外かDeferredなので、断られてもよい。
- `shared-domain-passes.nl` と `own-domain-refused.nl`：同じ選択で、Domainを外で共有すると通り、所有者の中に持つと断られる対（main `a674fc06`）

## 要約だけで決める時の負例（`told33.py`、#2596）

`python3 told33.py newlangc…` で、要約の三分類の表の行ごとに、負例と、同じ形の安全な対照を流す。番号は行（0は「まだ分からない」の行）。受理した物は `run.py` と同じ条件とsanitizerで動かす。
`TOLD_ARM=1` を付けると、選ぶ関数を1つの腕だけにする。合流が無いので、今のmainでも印の正しさを見られる（対照は全部通り、負例は全部 `SPAN-ELEMENT-BOUNDS`）。

`audit_same.py 基準 候補 間引き [only]`：`--audit-summaries` の終了と中身を2つの版で比べる（PR 2668）。`-DNEWLANG_SUMMARY_RETURN=always` の組み立てでも流す。

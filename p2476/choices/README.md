# 選択の数と検査の時間（#2476、2026-12-25）

基点は main `5c5ecc33`。候補は `../before-cycle9/owner-exit-probe.patch` をそのまま当てた試作で、mainには入れない。どちらも GCC 14、`-O2`。

- `choices.py BASE CANDIDATE [N,N,...]`：どちらの確保を返すかの選択を増やし、`--check` と生成の終了コード、診断、3回のうち最短の時間を出す。`choices.txt` は結果（左2つが基点、右2つが候補）。
- `helper-internal.nl`：基点のmainが内部エラーで断る、正しいプログラム。`35c23a28` と `19ef2688` でも同じ。

# 関数の要約を影で比べる（#2596 段A、Track P、第20回、2026-12-28 JST）

対象は NewLang_Compiler の PR 2602（commit `bac820e9`）。結果の文は #2596 issuecomment-8137004013。
パス（`/home/user/w/…`、`/tmp/…`）は作業環境の物なので、使う時に直す。

- `audit96.py NEWLANGC LIST OUT`：一覧の全部で `--audit-summaries` を流し、理由ごとに数える。main の `--check` と合否、診断も比べる。結果は `public.txt`（公開26,354本）と `track-t-set.txt`（Tの集合23,607本）。
- `cmp96b.py`：普段の出力（C、終了コード、診断）を main と比べる。
- `relfuzz.py NEWLANGC SEED COUNT`：数の関数を乱数で作り、要約の関係を、別に書いた解釈器の答えと照らす。最後の回は `relfuzz.txt`。
- `mutants.py`、`run_mut.sh`：欠陥を1つずつ入れた19の版を作って流す（先頭は元のまま）。結果は `mutants.txt`。「借りている間の変更を断らない」は `denied` に出る。
- `record_check.py`：Fの `record.py` の表と比べる。`effect_lines.py`、`nc.sh`：Tの `effects.py` へ渡す形に直す。
- `time.py`、`mem.py`：時間とメモリ。

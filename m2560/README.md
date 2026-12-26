# 第16回（#2560、Track M）

- `sum_ref/spec.patch`：借りた直和を受ける普通の関数（C15）の文案。main `56c8f060` に当たる。未採用。`probes/results.tsv` は、今のmainの `newlangc --check` の終了コードと診断の1行目。
- `loop_carry/`：持ち主を回す形と、入れ子のくり返しの例。
- `BORROWED_STRUCT.md`：v0.1の設計課題。
- `errata_a8.patch`：errataの文書のA8を「反映済み」に直す。
- `grow/`：伸びる配列の2案の文案と例。
- `ask/`：オーナーへ見せる例と、payload の `ref` がいつまで生きているかの例。Fの審査（#2560 issuecomment-8096144896）を、2つの文案に反映済み。

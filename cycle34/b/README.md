# 保証の記録と、変更で失効した根拠（第34回、#2677、Track B）

- `assurance.patch`：コンパイラの変更（main `5b1a13b0` の上）。`newlangc --assurance SOURCE` を足す。受理、診断、生成Cは変えない。commitは2つ。2つ目は `--emit-c-library OUTPUT SOURCE --c-map` を足し、`OUTPUT_map.jsonl` に、生成Cの関数、変数、型の欄、文の範囲が、元のソースのどれかを書く。
- `assurance.py record NEWLANGC SOURCE.nl [--contracts check|assume] [--contract FILE]... > RECORD.json`：1つの版の記録。
- `assurance.py diff OLD.json NEWLANGC NEW.nl [...] [--proofs PROOFS.json] [--json]`：新しい記録を作り、古い記録と比べる。`--json` は全部の行、無しは人向け。
- `assurance.py pin RECORD.json FUNCTION GUARANTEE`：ほかの道具や文章の証明が、どの行の、どの版に対する物かを書く（`PROOFS.json` の `of`）。
- `--c`（`--c-header H` と一緒に使える）：記録の各行に、生成Cの関数名と行の範囲を付ける。`c` の欄に、元の名前と生成Cの名前の対応を入れる。
- `--contract FILE` は、Cの側の約束を書いたファイル。渡さないと、Cとの境に頼る行は全部「不明」になる。
- `fixed.py`：先に答えを決めた場合。`check.py`：プログラムを自動で変え、続いてはいけない行を、別の読み方で求めて比べる。`mutants.py`：道具を1か所ずつ壊し、気付くかを見る。結果は `check-results.txt`。`cmap.py`：対応の出力を確かめる（生成Cが同じか、名前と場所が合うか）。
- 答え：`continues`、`reestablished`、`expired`、`unknown`。無くなった行は `lost`。

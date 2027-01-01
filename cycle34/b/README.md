# 保証の記録と、変更で失効した根拠（第34回、#2677、Track B）

- `assurance.patch`：コンパイラの変更（main `c62b9eaf` の上）。`newlangc --assurance SOURCE` を足す。受理、診断、生成Cは変えない。commitは4つ。2つ目は `--emit-c-library OUTPUT SOURCE --c-map` を足し、`OUTPUT_map.jsonl` に、生成Cの関数、変数、型の欄、文の範囲が、元のソースのどれかを書く。
- `assurance.py record NEWLANGC SOURCE.nl [--contracts check|assume] [--contract FILE]... > RECORD.json`：1つの版の記録。
- `assurance.py diff OLD.json NEWLANGC NEW.nl [...] [--proofs PROOFS.json] [--json]`：新しい記録を作り、古い記録と比べる。`--json` は全部の行、無しは人向け。
- `assurance.py pin RECORD.json FUNCTION GUARANTEE --proof FILE...`：ほかの道具や文章の証明が、どの行の、どの版に対する物かを書く。出力は `PROOFS.json`（一覧）の1件。証明のファイルのSHA-256も入る。`FILE` は `PROOFS.json` と同じ場所に置く。ファイルの中身が変わるか、無くなれば「失効」、ファイルを挙げていなければ「不明」。
- `--cc "gcc-14 -O2"`：Cのコンパイラの版と指定も記録し、変われば全部の行を続けない。渡さなければ、Cのコンパイラの変更には気付かない。
- `--c`（`--c-header H` と一緒に使える）：記録の各行に、生成Cの関数名と行の範囲を付ける。`c` の欄に、元の名前と生成Cの名前の対応を入れる。
- `--contract FILE` は、Cの側の約束を書いたファイル。渡さないと、Cとの境に頼る行と、Cと同じ実行で動きうる `assert`、`unchecked` は「不明」になる。その中の `#include` の先は見ない。
- `fixed.py`：先に答えを決めた場合。`check.py`：プログラムを自動で変え、続いてはいけない行を、別の読み方で求めて比べる。`mutants.py`：道具を1か所ずつ壊し、気付くかを見る。結果は `check-results.txt`。`cmap.py`：対応の出力を確かめる（生成Cが同じか、名前と場所が合うか）。
- `--c-map` の `local` が `null` の行は、コンパイラが自分で作った値で、元のソースに名前が無い。
- 答え：`continues`、`reestablished`、`expired`、`unknown`。無くなった行は `lost`。

## 「続く」の決め方

行が「続く」のは、次の3つが全部同じ時だけ。1つでも違えば続かない。

1. 自分の文、型、呼ぶ関数の要約（要約で決まらない時は本体）、コンパイラ、設定のSHA-256。
2. 呼ぶ関数と、挙げた前提。改名は、同じ文の関数どうしで対応づける。
3. 前提のうち、人が引き受けた物が、全部「続く」。

- 人が引き受ける行（`assert`、`unchecked`）は、同じ実行で動きうる関数の文の全部に頼る。`export` が1つでもつながっていれば、Cがどの順に呼ぶかは分からないので、入口から動く関数の全部になる。`assume` では、それらの `assert` が静的な行の前提にもなる。
- 局所の名前は番号に直して比べる。どの字句が局所かはコンパイラが構文から出し、同じ語が別の意味でも出てくる時は、直さずに文のまま比べる。

限界：型の改名は、全部の行を失効させる。`unchecked` が1つあると、同じ実行で動く関数の全部が、どの変更でも失効する。

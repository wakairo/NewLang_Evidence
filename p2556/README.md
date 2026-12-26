# p2556：配列の要素の欄（Track P、第16回）

候補は NewLang_Compiler の branch `claude/project-thread-rlupfl`。基点は main 56c8f060。

- `fuzz.py COMPILER FROM TO [EVERY]`：要素への `ref` を、欄、関数渡し、くり返し、分かれ道で使う乱数のプログラムを作る。最後に「4より小さい」と証明できた値だけが通る添字を1つ置く。模型が4以上と計算したのに受理したら `UNSOUND` と出す。`EVERY` を付けると、その間隔でGCC 14とClang（-O3、ASan・UBSan）で動かし、残った値を模型と比べる。
- 検査は `go` を呼ばない形で行う。呼ぶ形にすると、`main` の定数の添字がそのまま伝わり、事実の残し過ぎが見えない。最初の版はこれで何も見つけられなかった。
- 力の確かめ：呼出しの後に候補を忘れない版は6,000本で1件、同じ要素に届く別の引数を見ない版は12件見つかる。弱めなので、手書きの対（compilerの `tests/p2556/errors.py`）と一緒に使う。
- `public-compare.txt`：`p2545/same.py` で公開の17,590本を前後で比べた結果。

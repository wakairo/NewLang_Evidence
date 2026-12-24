# 積型を作る関数の内部エラー（#2476）

候補は `68e4bad`、基点は main `19ef2688`。GCC 14 Debug。

- `shapes.py BIN...`：fieldの数1〜3、型4種、返す型、置き場所（`main`、呼ばれる関数、引数、書込み、複製）の1,848形。`shapes.txt` は基点と候補の結果。組は、`--check` と生成の終了コードと診断を、基点、候補の順に並べたもの。
- `wide.py BIN SEED N`：fieldを1〜4に増やし、入れ子、別の積、書込み、`if`、`return` を混ぜた乱数の形。呼ばれる関数は実行して、手で追った値のassertと比べる。`wrong` は値を1つ変えた対照。`wide-seed3.txt` は600回分。
- `ctest.log.gz`：候補の全試験。

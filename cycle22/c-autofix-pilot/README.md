# 第22回、自動修正の試作

Compiler `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` の実診断を使い、`SOURCE-DOT-RESERVED` の位置にある平文の局所フィールドアクセス1箇所で試した。`field-fix.py` は診断の座標を照合し、`.` から `@` に変えた暫定の別ファイルを `--check` で調べる。成功した時だけ指定先を新規作成する。

| 入力 | 観測 |
| --- | --- |
| `plain-field.nl` | 1文字の変更でCHECK、C17、strict GCC native が成功。実行が期待値2を確認 |
| `array-dot-len.nl` と `struct-dot-len.nl` | `len` の文脈の曖昧さを残して、修正候補を発行しない |
| `extra-error.nl` | フィールドだけを直すと残るエラーを再検査で検出。結果のファイルは発行しない |
| `assign.nl` | 対象の診断が出ないため修正候補を発行しない |

一つの診断、ASCIIの該当行、単純な識別子の組、修正後の意図を実行で照合できる最小対照が試作の範囲。Compilerへの組込みと編集可能な形の拡張は、診断の文面と元の契約を根拠に別途審査する。

~~~sh
python3 field-fix.py /path/to/newlangc plain-field.nl result.nl
/path/to/newlangc --emit-c17-to result.c result.nl
gcc-14 -std=c17 -pedantic-errors -O2 result.c -o result-native
./result-native
~~~

[診断の基線](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171371419)

# #2455 (swap, take, break の枝の解放, loop の入口)

NewLang_Compiler の branch claude/project-thread-b7jkoj。GCC 14.2.0、Debug。基準は main edda6c4c。

- tools/bulk2.py BIN START N: 乱数の例を作り、独立した評価器と、値・要求・解放の順を比べる。`tests/p2455/forms.py` を使う。1例の時間は長さのほぼ2乗。
- tools/neg.py START END: 上の例から責任を1つ壊し、誤って受理しないことを確かめる。
- tools/ins.py: 標準入力の各 .nl の、文の区切りごとに無関係な loop を1つ足して、出る診断を数える。P14-LOOP-STATE の条件はこれで見つけた。
- tools/iso.py, iso2.py: 1つの形だけを持つ小さい例。
- tools/mini.py BIN SEED CODE: 乱数の例を、同じ診断が出る範囲で縮める。
- tools/*.sh: 手で書いた例。t.sh を先に読む。
- samples/: 停止の最小例。j_dd と j_ddo（slot を IF の結果にする）、s14（配列全体の swap）、p2（保存した pointer と loop の native）、unrelated-loop-internal（無関係な loop を足すと P3-INTERNAL になる、main からある問題）は未対応のまま。
- bulk-120.log, ctest-summary.txt: 結果。

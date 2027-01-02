# 保証の記録の審査（#2677、第34回、Track F）

対象は `bb4f2eae` の `cycle34/b`。

- `break34.py DIR_OF_ASSURANCE NEWLANGC OUTDIR`：古い根拠を「続く」と言ってはいけない変更と、前提の一覧に出るべき物。「崩れた例」が0なら合格。
- `words.py`：局所の名前にも使える、言語の言葉を出す（作業場所のパスが書いてある）。
- `fix.diff`：直し方が足りるかを見ただけの差分。採る必要はない。

- `meaning36.py ASSURANCE_DIR NEWLANGC`：欄の意味だけを替えた時に、読む関数の「答え」と人の証明が残ってしまう形（12組、対照3組）。Evidence `4a515df2` の版は9組を見落とす。`meaning36.patch`（1行）を当てると0。

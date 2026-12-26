# 第14回 Track R の測定の結果

- 候補：NewLang_Compiler `50f36df82aec8a2f4707e0ca8494dc44681b7c7d`。測った原本：このbranchの `a84941a431cc3a7d68398c2fac3fc13a39e97c5f`。1回目の固定は `f485f4d2b12d53de7c2b6bbc6eaa25dd08993b2f`。このcommitは結果を足しただけで、原本は変えていない。
- `report.md`：issue #2537 に書いた報告。`result-first.json`：1回の測定の、件ごとの生の結果（時間は並列で測った値なので、報告では使っていない）。
- `measure2.py`：使った道具。`../measure.py` から、候補のヘッダの渡し方と `OUT_extern.c` に合わせて4行変えた。原本の場所はこの環境の絶対パスになっている。
- `pointer_sign_probe.py`：測定の後の、BX03 b の追試。固定した原本の外。使い方は `python3 -I pointer_sign_probe.py NEWLANGC 空の作業場所`。

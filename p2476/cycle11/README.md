# 返す確保の選択と、「解放した所で選択を終える」試作（#2476、第11回、2026-12-25）

候補は Compiler の branch `claude/project-thread-90ny58` の `721e414`（基点は main `077e340f`）。GCC 14。道具の中の `/tmp/...` は実行した時の置き場所で、使う時に直す。

## 1. 内部エラーの修復（候補）

- `ctest-summary.txt`、`ctest.log.gz`：一般利用者で流した全CTest。1周目に落ちた27件のうち26件は前回の出力先との重なりで、流し直して合格。残る `p1544_native` はLLVM 23のClangで直接流して合格。`p694_named_output` は別に流して合格。
- `ownfuzz.py COMPILER SEED N`：乱数の所有の選択を、全部の組を実行する評価器と比べる。
- `wrapmain.py TREE BIN...`：全 `.nl` の `main` の中身を関数へ移して呼ぶ。`w11.py BIN`（`shapes_c.py` を使う）：残る11件を包んだ形。
- `abl.sh`：守りを1つずつ外した版を作る。
- `cmp11.py`：残る11件を古い読み方と普通の読み方で生成し、確保と解放の順を比べる。

## 2. 試作（mainには入れない）

**追記（2026-12-25、第12回）：このpatchには誤受理の穴がある（範囲の中の道が16本を超えると、残りを調べずに終える）。直した版は `../cycle12/`。**

- `prototype-end-at-release.patch`：`721e414` に当てる。環境変数 `NLPROTO` が 0=なし、1=試作、2=比べずに解放だけで終える誤った版。`NLSTAT` で、調べた道・部分の試行・終えた選択・学習の回数を出す。
- `choices_plain.py`（`choices-plain.txt`）、`flat.py`（`flat.txt`）：選択を1・2・4・8回。後者は正しい形と、漏れ・二重解放などの対。
- `pairs.py`（`pairs.txt`、`pairs-other-way.txt`）：古いリンクや別名が残る例と、残らない例の対。各行の右3列は `NLPROTO` 0、1、2。
- `flatfuzz.py`：1つの関数の中で選択を続ける乱数の例。`sweep2.py`：既存の全 `.nl` を試作のありとなしで比べる。

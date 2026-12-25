# F #2495：経路をまとめる条件と、範囲の事実が消える条件の対

Pの候補（#2493、#2492）を見る前に固定した。基線は main `32df9c81`。条件の文は #2495 のコメント。

- `pth.py`：呼出しの後で経路をまとめる形の対。`REP=回数` で同じ呼出しをくり返す。
- `rng.py`：範囲の事実が消える形の対。`SZ=要素数`（既定4）。`witness` は、`bad` の読取りの直前に `assert` を置いた版で、実行すると止まる。`bad` が本当に範囲外であることの確認に使う。和と差の3組は、`witness` も桁あふれの前提で拒否される。span の3組に `witness` は無い。
- `lib.py` の先頭で、compiler（Release と ASan/UBSan）と `trace.c` の場所を指定する。`/tmp/w` に置いて使う。`t1.py` は `pth.py` が読む。

- `rng2.py`、`pth2.py`：Pの実装前の表と予測、Cの規則3つを読んだ後に足した対。候補の差分はまだ無い時点。
- `ext.py`：仕様の拡張案（#2491 の問3）の反例に近い形を、今の main で試す。

## 候補の審査（2026-12-24、2回目）

対象は #2492 の `2427b5af`、#2493 の `7b3d1db`（`c9bf65c` も src の差分は同じ）、2つを合わせた版。

- `tgt.py` `emitr.py` `lim2.py` `lim3.py`：#2492 の差分から狙った対、受理した例のnative実行、上限と配列の大きさの前後。
- `leak.py`：1本にまとめた呼出しの中の、片方の道だけの確認や値の由来が漏れないか。`REL=1`（範囲の数字に出ない関係）、`ONLY=正規表現`、`LIM=`（確保失敗の数）。
- `opt.py`：呼ぶ側のOptionを関数が書き換える形。引数は build の名前（`/tmp/<名前>/newlangc`）。
- `rep.py`：同じ呼出しをくり返す乱数。全部の道をPythonで実行して答えを決める。`HARD=1 SEC=秒 J=並列 python3 rep.py 開始 終了 新 旧`。使った種は 0〜、1000〜、10000〜、100000〜、200000〜、300000〜、400000〜、500000〜。
- `cmp93.py`：`../f2467` の生成器で新旧を比べる。`deep.py`：関数の段の深さと時間。
- `knot.nl`：**文字の上だけで2つを合わせた版が誤って受理する例**（3 - 99 を認める）。`knot.patch` を当てると拒否する。
- 検出力の確かめ方：`PathSites sites = {.closing = true}` にすると最初からまとめる。その上で `same_world` を常に真にすると、`rep.py` は約65件中19件を誤受理として見つけた。

## 範囲の引数（2026-12-24、候補が出る前）

- `spanarg.py`：重なりの対15組と観測1組。`FORM=now`（今書ける形。配列の `ref` を受けて本体で `array_span`）、`FORM=new`（span の引数。候補が出たら使う）。`COMPILER=` に newlangc。
- `payarg.py`：直和の中身から借りたものを渡したまま親を置き換える道。`PAY=u8`（今動く形）、`PAY=arr`（配列。今は `Option<Array>` 自体が未対応）。
- `spanjoin.py`：選んだ範囲、loop が運ぶ範囲。
- 使ったcompiler：PR #2500 の `6ecb120c`。

## 第10回の準備（2026-12-25、候補が出る前）

- `ovl.py`：`ref` と範囲が同じ配列を指す負例を、呼び方ごとに（直接、Option、中間の関数、分岐、loop、subspan、2回目の呼出し、行の範囲）。本体で値を書いてから読むので、本体だけの検査では受理される形。`COMPILER=` に newlangc。
- `rel.py`：値どうしの関係を、field・Option・直和・分岐・loop・書換えで運ぶ乱数。`SEC=秒 python3 rel.py 開始 終了 compiler [旧compiler]`。`FORM=span` で範囲の引数の形。使った種：main 0〜8000、試作 20000〜28000。
- `spanarg-guard.py`：Track Pが足した版（パスだけ直した）。
- 使ったcompiler：main 相当の `6ecb120c`、Track Pの試作（Evidence `371a8553` の `span.patch`）。

## mainの誤受理の点検（2026-12-25、main `5aaca263`）

- `arm.py`：片方の腕でだけ本当な事実（比較、余り、割り算、値の範囲）を、`if`・`match`・`loop` の `break`・呼出しを通して合流させる乱数。`SEC=秒 python3 arm.py 開始 終了 newlangc…`。使った種：0〜6000、10000〜24000（`match`・`loop`・`subspan` を足す前の版）、30000〜40000（今の版）。
- `arm-leak/`：mainが誤って受理する例。`p1` はTrack P、残りはTrack F。`trial.patch` は「使う所までに必ず計算した値だけを全体の事実へ足す」条件を試した使い捨ての差分で、採用する直しではない。

## PR 2504（直し、`58cf238b`）の審査（2026-12-25）

- `arm2.py`：`arm.py` に、呼ばれた関数の早い `return` と、`loop` の本体の中で `break`・`continue` で抜ける形を足した版。使った種：50000〜58000、60000〜66000、70000〜84000。
- `arm-leak/mutants.sh`：直しを1つずつ弱めた5つの版を作る。`cr*.nl` と `br1.nl` は危険な例、`ok1.nl` は受理が正しい例。

## PR 2505（範囲の引数、`add807da`）の審査（2026-12-25）

- `alias.py`：重なりうる仮引数（配列の `ref`、要素の `ref`、範囲3つ、`Option` の範囲）へ乱数で読み書きする本体。書いた値を後で添字に使い、答えはPythonが決める。受理した例は、呼出しの後の配列の中身をnativeで照合する。`NAT=1 SEC=秒 J=並列 python3 alias.py 開始 終了 newlangc`。使った種：0〜4000、10000〜40000（危険な例だけ、弱めた版で）、50000〜60000。
- `span-review/shapes.py`：手で書いた対（`Option` を `if` などで作る形、行、長さの取り違え）。`mutants1.sh`・`mutants2.sh`：弱めた版（`mutants1.sh` の `empty-first` は組み立てられない）。`first-only_bad.nl`・`start-zero_bad.nl`：今の試験に足りない負例。`zero-array.nl`・`e+o.nl`：断られる正しい例。
- `all.sh`：統合版の審査で一度に流す入口。`bash all.sh newlangc 未使用の種`（約3分）。誤って受理した例だけを出す。PR 2505 で種200000を使った。
- `span-review/none_empty.py`：`None` と長さ0の範囲の対。`none-twice.nl`：断られる正しい例。`empty-keeps.nl`：呼ぶ側の事実が余分に消える例。`trap.patch`・`trap.py`：再検査を省いた所で、省かずに調べ、食い違えば止まる版。

## 関係を運ぶ候補の審査（2026-12-25、`287614a8`）

- `relation-review/carry.py`：1つの関係 `x = 8 - off` を、写し、fieldの書換え、直和、合流、loop、関数の戻りに混ぜて運ぶ乱数。判定はPython。`SEC= J= python3 carry.py 開始 終了 newlangc…`、終了を開始+1にすると例を表示。`FORM=span`（長さが `len(s)`）、`BOX=1`（定数・余り・商を混ぜる）。使った種 0〜53621、130000〜約135000、300000〜約314000、340000〜約353000、400000〜約416000。
- `relation-review/cp.py`：写した後に元や写しを書き換える23組。
- `relation-review/mutants.sh`、`detect.py`：守りを弱めた版（`/tmp/r4` が元のworktree。`tests-on-mutants.sh` は付いている試験を弱めた版で流す）と、乱数の検出力。`arm2.py` と `cp.py` を同じ場所に置いて使う。
- `arm-leak/loop_other_break.nl`：危険な例。「loopの本体の値を外で使わない」守りを外した版だけが受理する。乱数ではこの形は出ない。
- `rep.py` の種 600000〜 も使用。
- `all.sh` の使った種：300000〜、320000〜（統合版 `476b753a`、`646175cd`）。次は 500000〜。
- `relation-review/forms/`：関係を運ぶ13通りの書き方（`_ok`／`_BAD`）。`uncalled-overlap_bad.nl`：呼ばれない関数で2つの範囲が重なる形。`all_nl.sh`：mainの `.nl` 全部を2つのcompilerで比べる（中のパスを書き換えて使う）。

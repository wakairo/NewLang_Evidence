# 第17回のTrack F（NewLang_Compiler #2570）の道具

どれも答えは `interp.py`（コンパイラを使わず、小さいPankを構文から直に実行する）が出す。`!!!` が危険な受理。

- `interp.py`：数の全型、if、loop、span、関数呼出し、シフト、変換。範囲外、あふれ、0での割り算を「危険」と返す。
- `rangerand.py 開始 終了 main 候補`：PR 2566 が広げる範囲の計算を狙う乱数。`RUN=n` で n本に1本をCでも動かす。使った種は 0〜3000、100000〜116000。
- `len2.py newlangc…`：`len(A)` を比べて `len(B)` を使う総当たり。
- `sh2.py newlangc…`：左シフトの結果と `!=` の範囲の総当たり。

道具の力：PR 2566 の守りを1つずつ外した5つの版（範囲の下限、`!=`、`len` の同じ物の判定、捨てる桁の確認、ずらす数の範囲）を、全部見つける。
- `swapmodel.py 本数 [種]`：A10「持ち主の入替え」（#2560）の文を、くり返し、腕の合流、値の事実、2段の呼出し、別名、範囲の仮引数、`try_resize` の成否を含む模型で試す。文を「仮引数の重なりを考えない」と読んだ時だけ穴が出る。使った種は 0〜6万、100万・200万・300万・400万から各10万。
- `ownerif.py main 候補`、`ownerfn.py`、`ownerend.py`、`ownerctx.py`：両腕が同じ持ち主を返す `if`（PR 2575）。腕の中の書き込み、関数と `ref`・`span`、腕の中で節を作る・終わらせる・解放する形、置き場所。`source_if` の `arm_frame_with_field` を外した版は、`ownerif.py` で2,784本、`ownerend.py` で4本見つかる。
- `nl/break-owner.nl`：mainにある、CHECKを通りCにならない形（くり返しの `break` で持ち主を渡す）。
- `reuse.py newlangc [--write]`：検査の答えの使い回し（#2567 のイ）で取り違える反例、34組×3つの置き方。答えは `reuse.tsv`（main a5341244 に、参照の候補の一覧の直しを足した版の答え）。素の a5341244 は「約束が1回目だけの時の候補の一覧」の3つで食い違う（約束の漏れ）。
- `assumejoin.py 元の写し newlangc`：約束つきの `ref` と、要らない `ref` を合流などで混ぜる。`../f2558/unref.py` の土台を使う。
- `doubtrand.py`、`doubtreach.py`、`doubtguard.patch`、`nl/doubt-*.nl`：#2565 の守り2か所（決まらなかった事実を足して探し直す）を外すと答えが変わるプログラム。差が出た腕は、どれも実行では入らない。使った種は 0〜1万。

## unreachable/（仕様の文案 `unreachable` の審査、main a5341244 に計測を足した版）

- `dead-body.patch`：作者の `dead.patch` に、関数の本体と腕の位置の出力を足した物。`DEAD_ARMS=1` で出る。受理は変えない。
- `alive.py`：定義の検査で「来ない」と示せた腕に `assert(false);` を差し込んで動かし、来たら `!!!`。
- `deadrand.py`：書込みと読出しと比較の乱数。引数が重ならない呼出し（種1000〜6000）は、示せた2,561本で来た例0。重なる呼出し（`alias`、種100000〜103000）は1,524本に加えて19本で来た。19本とも、呼出しごとの検査では「来る」と出ている。
- `pool.py`：手元の `.nl` に同じことをする。公開の集合は501本、乱数の集合は99本で来た例0。
- `nl/alias.nl`：来ないと示せた腕に来る最小の例。`nl/callee-assert.nl`：呼んだ先の `assert` で来ないと示せる例（`--contracts=assume` では来る）。`nl/need.nl`：文案の `need` と同じ形。
- `nl/sub-after-assert.nl`：`assert` で前提を満たした引き算の結果から「来ない」と示せる例（`--contracts=assume` で `f(2, 5)` は99を返す）。`nl/alias-node.nl`、`nl/alias-field.nl`：節と、仮引数から取った欄の `ref` を通した重なり。どちらも来る。
- `REVIEW.md` は第1版（c4bef3fa）、`REVIEW2.md` は第2版（89831aa4）の審査。

## pad.py（PR 2566 の 685520fe、上限を上げた変更）

`pad.py newlangc 関数の数 置き場 [本数]`：関係の無い関数を前と後ろに足し、判定とCの動きが変わらないかを見る。

## contrary.py（PR 2566 の aa256ea8）

`contrary.py 開始 終了 newlangc…`：計算から決まる範囲と、比較の向きが食い違う腕を狙う乱数。答えは、同時に作ったPythonの実行が17×17の入力で出す。使った種は 0〜3000、10000〜100000。種2158は、main が受理し aa256ea8 が断る1本（必ず偽の `assert` を持つ関数の呼出し）。

## 統合版1（PR 2579、a5229d62）

- `shared-seal.patch`：1ce8a1a3 に当てる計測。`SHOWSHARE=1` で、共有した出口の状態の指紋を取り、共有の後と捨てる時に照らす（変わったら `SHARED-CHANGED`）。`SEALTEST=1` で、封印の後の世界の1バイトを順に変え、照合が見つけるかを見る（見つけなければ `SEAL-MISS`）。
- `shared.py newlangc 置き場…`：上の計測を置き場の全部で動かす。20,389本のうち共有したのは7,633本、変わったのは0。

## 2回目のmergeの候補（PR 2575、2578、2577、2566 の続き、2580）

| ファイル | 中身 |
| --- | --- |
| `keepfuzz.py`、`keepcases.py`、`keepheap.py` | 書いていない欄の事実（#2569）。乱数、手書きの別名の例、`HeapArray` の別名 |
| `exitfuzz.py` | 関数の出口・腕・くり返しの合流。`0a88f9bd` の誤受理を8万本で79本見つける（`keepfuzz.py` は見逃した） |
| `rawrand.py`、`rawcases.py` | 生のバイトの操作（#2576）。`RUN=1` でCの答えも比べる |
| `loopown.py`、`owncases.py` | 持ち主をくり返しで運ぶ形、`addr`（#2557） |
| `lost2577.nl` | PR 2577 で失う正しい例の最小形（来ない腕） |

使った種: exitfuzz 0〜81000・90000〜92500、rawrand 0〜34000・100000〜206000・300000〜320000、loopown 0〜90000・100000〜107000・200000〜230000、keepfuzz 700000〜732000。
| `rawinternal.nl`、`rawinternal.patch` | 来ない腕の `copy_raw_bytes` の内部エラー（`5c43733c`。`f134f9d2` で直った）と、直しの案 |
| `rawcall.nl`、`rawcall.patch` | 関数は通るのに、呼出しで断られる `storage_read_byte`（`f134f9d2` に残る）と、直しの案 |

`rawrand.py` は、後から Storage をくり返しの変数で運ぶ形を足した。前の種の結果を作り直す時は、commit 309d44d25 の後の版（`git log` を見る）を使う。
続きの種: rawrand 320000〜370000・400000〜460000・500000〜560000・600001〜605000・700000〜730000、exitfuzz 100000〜152000、loopown 110000〜120000・240000〜250000、keepfuzz 740000〜756000。

`loopown.py` の弱い所: 2つの持ち主を入れ替えて次の回へ渡しても困らない形しか作らない。片方の相手（`Allocation` と `Storage`）を別に持つ形は、コンパイラの `tests/p2557/leaves.py` が見る（PR 2581）。

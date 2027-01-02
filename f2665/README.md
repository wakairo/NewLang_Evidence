# 第33回、選ばれた持ち主を1つの値として運ぶ規則の負例（#2665、F）

2027-01-01、候補を見る前に固定。元のmainは `a674fc06`。

- `chosen.py 出力先`：負例と、同じ形の安全な対照、589本（`set.tar.xz` が固定した物）。名前は「族/何をする/選択の場所/間に置く物」。`own`＝`ptr`＋`Allocation`＋`LifetimeDomain`、`own2`＝Domainを外で共有する形とリンク、`heap`＝`HeapArray`
- `label.py newlangc`：印の確かめ。条件を定数4通りにして、良は全部通り、悪は断られることを見る
- `run.py newlangc…`：両方の入口（`--check` とCのライブラリ）で比べ、受理した物を、条件4通り×確保の失敗12通りで ASan＋UBSan＋漏れの数えで動かす。生成Cの解放は `free` への関数ポインタなので、漏れは malloc／calloc／free を包んで数える

名前に `D` が付く対照は、仕様では正しいが、仕様の下限の外かDeferredなので、断られてもよい。
- `shared-domain-passes.nl` と `own-domain-refused.nl`：同じ選択で、Domainを外で共有すると通り、所有者の中に持つと断られる対（main `a674fc06`）

## 要約だけで決める時の負例（`told33.py`、#2596）

`python3 told33.py newlangc…` で、要約の三分類の表の行ごとに、負例と、同じ形の安全な対照を流す。番号は行（0は「まだ分からない」の行）。受理した物は `run.py` と同じ条件とsanitizerで動かす。
`TOLD_ARM=1` を付けると、選ぶ関数を1つの腕だけにする。合流が無いので、今のmainでも印の正しさを見られる（対照は全部通り、負例は全部 `SPAN-ELEMENT-BOUNDS`）。

`audit_same.py 基準 候補 間引き [only]`：`--audit-summaries` の終了と中身を2つの版で比べる（PR 2668）。`-DNEWLANG_SUMMARY_RETURN=always` の組み立てでも流す。

## §18.1eの線を外した時の反例（`lift33.py`、次の回の候補）

`python3 lift33.py newlangc…`：腕の中で作った物、変えた物、組み直した物、return、match、リンク、部品の取り違えの負例38本と対照19本。
`lift.patch`：Pの候補 `4935b13b` で線を外す手元の差分（測るためだけ。C側の確かめを1つ止めているので、mainに入れない）。
- `remade-slot-no-c.nl`：`4935b13b` で、検査は通るがCを作れない。
- `option-ptr-in-arm-bad-c.nl`：main `a674fc06` で受理され、組めないCが出る（`Option<ptr<…>>` の型の宣言が無い）。

`sel69.py`：PR 2669 の新しい道（1人のまま戻す、直和で運ぶ、match の合流、余分な欄、重ねた選択、リンク）の負例と対照。`match-changed-no-c.nl`：main では通り、`f395ef15` でCが作れなくなる形。

`origin.py newlangc`：要約の「引数のどれかの写し」の印を、生成したCの答えと比べる。`origin_call.py newlangc…`：その印から呼ぶ側が作る事実の負例33本と対照17本。くり返しの先頭で印を消す守りを外すと、`ずらす` の形で誤受理になる。
- 第35回の段2・段3の準備：`premheap35.py`（HeapArray と Storage の深い呼出し、`stage35.py` の集合 `heap:種:本数`）、`refusal35.py`（本体の断りを、意味・値・記憶・形に分ける。元の一覧は `codes35.py` が作る `codes35.tsv`）、`ordinary35.py`（段0b）、`internal35.nl`（main の `P3-INTERNAL` の再現）。
- `line35.py 基準 候補 集合…`：段3の合格の線を当てる（書換え、動かす、対の例）。
- 第35回の後半：`carry35.py`（隣の数が変わった積の渡り道、#2693）、`delay35.py`・`lenshift35.py`（何周も遅れて外れる数と長さ）、`outer35.py`（外のDomain）、`nestkey35.py 前 後`（入れ子の乱数で、受理・診断・生成Cを比べる）、`heaploop35.py`、`ending35.py`・`endhand35.py`（終える権利の仮引数）、`guards35.py`・`guardtest35.py`（守りの棚卸し）、`mutheap35.py`（PR 2692 の守りを外す。場所は中で決め打ち）、`shrink35.py`（2つの版の違いを残して縮める）、`lost35c.nl`。
- `cand35.py newlangc…`｜`show 番号`：第36回の行8-2（呼んだ後の link は、前の値か、置いた値）の先の準備。候補の1つだけが悪い形の悪332本、良196本。`CAND_ARM=true|false` で、片方の腕だけにした版を流す（印の確かめ）。main相当（PR 2692）で誤受理0。
- `cand36.py newlangc…`｜`show 番号`：`cand35.py` の続き。再帰で置く（N、今は定義が断られる）、2段目の link（O）、呼ぶ側で確保した新しい物を置く（P）、前の link が `None`（R）、2つの変数から選んだ `ptr`（Q、P02）。`CAND_ARM` も同じ。
- `own36.py 基準 [本体なし…]`｜`show 番号`：持ち主と `LifetimeDomain` の関数の要約の、悪い例の軸（712本、悪418本）。同じ呼ぶ側に、型が同じで中身だけ違う関数を差し込む。`!!!` は誤受理、`***` は本体なしだけの受理。
- `ownrand36.py 種 本数 基準 [本体なし…]`｜`show 種`：`own36.py` と同じ形の乱数。正解は、条件が真と偽の2通りを Python でまねて動かして付ける。32,000本で約10秒。
- `ownhole36.py 基準 [本体なし…]`：Pの設計（OWNER_WORDS.md）の欄の一覧に無い所の例。持ち主でない `ptr` が結果に混ざる（I）、借りた `ptr` を選んで返す（J）、責務でない根を終える（H）、返した場所の大きさ（G）、2人を返す（P）。

## 1つの関数の中で、替えた後にもう一度たどる形（#2697、PR 2699）

| 道具 | 何を見るか | main `5c39e197` の誤受理 | PR 2699 `84e94279` |
|---|---|---|---|
| `chase36.py 種 本数 newlangc…` | 乱数、正解つき（種 2000000、2100000、2200000、2300000 から各12,000本） | 16本 | 0本 |
| `chasetab36.py [-nN] newlangc…` | 替える所×替える物×道×後でする事×状態の表、61,992本（悪24,807） | 1,015本 | 0本 |
| `LOOPS=1 chasetab36.py …` | くり返しの中で、使ってから替える、31,680本（悪14,540） | 313本 | 0本 |
| `aliastab36.py [-nN] newlangc…` | 別の仮引数、選んだ `ptr`、呼んだ先で替える、248,597本（悪138,882） | 11本に1本で28本 | 0本 |
| `runtab36.py N chase\|alias newlangc…` | 正しい本を、作ったCまで動かす | | 止まる物0本 |

`show 番号` で1本を表示する。`VAR=REF` は `q` を `ref<write,N>` で受ける。`VAR=SUM` は型が書けない（`SUM-CONTAINMENT-CYCLE`）ので使わない。

## 持ち主の先行着手（#2596、P本線の `02ab526a`）

- `reborn2_36.py 種 本数 newlangc…`｜`show 種`：受け取った場所を終えて作り直す関数の乱数。Domain を2つ受け取り、終える、作る、使う Domain を混ぜる。`ONE=1` で Domain を1つにする（腕の合流とくり返しが通る形）。
- `sumown36.py [-v] newlangc…`：2つの変種がどちらも持ち主を運ぶ直和の、手で作った47本（悪29本）。くり返し、入れ直し、早い return、前の ptr。
- `sumloop2_36.py 種 本数 newlangc…`｜`show 種`：くり返しで、持ち主を運ぶ変種 A、B と運ばない C を取り替える乱数（付け替え、終える、忘れる、数や中身を替える、break、前の ptr）。main `7d3e04ad` はほとんどが内部エラー、`1d2f003f` は内部エラー0、誤受理0。

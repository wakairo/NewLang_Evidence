## Track / scope

- Track: P（#2557、第17回の1本目の候補。mergeは第17回）
- Authority / decision:
  - https://github.com/wakairo/NewLang_Compiler/issues/2557
  - https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8100566557 （A1の裁定）
- Change summary and stop condition: 仕様（Minus 0.7）に書けると定めた形で断られていた物を通し、仕様で書けない名前を断ります。上限と入口の診断を具体的にします。仕様は変えません。

| commit | 行 | 直した後 |
|---|---|---|
| 1 | G7 | 変換の結果から `struct` や直和を作っても、Cになる |
| 2 | 入口、上限 | `main` が `unit` 以外を返す時は、Cを出す段で `main` の名前を指して案内する。どの上限を超えたかを言う（10種類）。`--check` の受理は変えない |
| 3、5 | R03、C13 | 比較の相手の範囲を使う。`len(s)` を2回書いても同じ値と見る |
| 4 | R4、R5、R9 | `uN << usize`、`mN` の単項 `-`、`usize` と `mN` の変換 |
| 6 | A1 | 整数型と `byte` の綴りを、値、引数、関数などの名前にできない（§21.8）。欄と直和の選択肢の名前は今までどおり使える |

E1の4件、仕様外の形、拡張は入れていません。R10、R8、`consume_array` は見積もりだけです（ https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8100549217 ）。

## Historical design audit (§4.2)

- [x] I checked Design Decision Procedure and the Design-Intent Ledger, **or** this is a faithful implementation/mechanical change and N/A is justified below.（現行の仕様どおりにする修復なので N/A）
- [x] Relevant old proposals/prototypes/old Drafts were compared, **or** searched scope and evidence limitations are stated.
- [x] The decision is explicit (KEEP / INTENTIONALLY REPLACE / DEFER / N/A) with reasons.
- [x] Source compatibility and future no-foreclosure risks were assessed, **or** N/A is justified.
- [x] The Ledger is updated when necessary, **or** the reason no entry is needed is stated.

- Historical design audit: N/A。設計の判断は変えません。
- Ledger IDs / earlier evidence: 台帳の探索はしていません。差分の表は #2548 issuecomment-8092309367。
- Decision and rationale: N/A
- Compatibility / no-foreclosure: A1で、`byte` や `u16` を変数や関数の名前にしていたプログラムは断られます。公開の17,590本では、mainが受理する19本が当たります。型の綴りを名前に使っているためで、どれも仕様では書けない物です。
- Ledger update: 不要
- Known uncertainty: 下の「まだ確かめていないこと」

## Validation / review

- Tests / CI evidence:

**影響する範囲**：`integer_guard.c`（比較から範囲を読む所。加減乗、変換、添字の判定が通る）、`semantic_check.c` と `parser.c`（演算子、名前、診断）、`main.c`（入口の案内）、Cを出す所（変換と新しい演算）。

**選んだ試験の根拠**：診断の番号や名前は多くの古い試験が見ているので、関係する物だけを選ばず、`rollback` を除く全部を流しました。

| 確かめたこと | 結果 |
|---|---|
| CTest（`rollback` を除く1,617件、GCC） | 1,616件が通過（流している間に直した試験2件は、直した後に流し直した）。残りの1件 `p694_named_output` は、手元が管理者の権限で動くために落ちる物で、基点でも同じ |
| 足した試験 `tests/p2557/` の5つ | 全部通過。A1の前の版では、うち4つをClangのASanとUBSanでも通した |
| 追跡中の `.nl` 2,889本の終了コードと診断 | 変わるのは3本だけ（下の表の、生成した物） |
| 公開の17,590本（基点 main `a5341244`、受理7,485本） | A1のほかに失う受理は0。増える受理は5（R4、R5、R9の形）。A1で断るのは19本 |
| 同じ集合の、受理の時間の合計 | 288.6秒から296.3秒（A1で断る19本を含む比較） |

**CHECKは通りCにならない形（一覧の58本と、一覧の外の192/1,480本は別の集計）**

| 集計 | main `a5341244` | このPRの `3a81021b` |
|---|---:|---:|
| 一覧（101本）の中で、Cにならない物 | 58 | 58 |
| 一覧の外（腕の中で、変換か呼出しの結果から `struct`、`Option`、直和を作る形）1,480本の中 | 192 | 0（1,480本とも、動かした値が合う） |

58本の中身は変わりません。`LiveTail`（仕様に無い型。#2476 の撤去の対象）が52本、`unit` 以外を返す `main` が4本、くり返しが `unit` を運ぶ形が1本、くり返しの中のくり返しが1本です。このPRは、`main` の4本の診断だけを直します。数え方は、Tの公開の道具 `cycle15-gaps/left.py` と `cycle16-sets/arms.py`（NewLang_Evidence の `track-t-memo`）を、2つのコンパイラに流したものです。

**失う受理**

- `p2287` の `conversion-registered-name` は、受理（値13）から `P10-RESERVED-NAME` に変わります。§21.8「次の正確な綴りを ordinary lexical namespace に宣言・束縛として導入する source は、導入位置で拒否する」（一覧に `u8`、`usize`、`byte` などがある）によります。
- 公開の17,590本で失う19本も、同じ文によります。
- `3a81021b` は、このほかに1種類の受理を失っていました（Tが発見）。`let v = y / u8(16); if (y < v) { let z = x / v; … }` のように、実際には通らない腕の中の割り算です。公開の集合には、この形が1本もありません。
- `aa256ea` で直しました。原因は、比較の相手の範囲と、計算から決まる範囲が食い違うと、道から得た「0でない」まで捨てていたことです。Tの `joins.py` の70,000本（種171の30,000本、種9と77の各20,000本）を main と比べ、失う受理0、増える受理68、誤受理0です。この形の試験7本を `tests/p2557/compare.py` に足しました。
- 名前の予約（上の2行）のほかに、失う受理は今のところ見つかっていません。

**`3a81021b` の後に足した commit**

| commit | 中身 | 確かめたこと |
|---|---|---|
| `685520f` | 上限の引上げ（#2567 のア）。このPRの修正とは別の話で、統合版1のために同じbranchに置いた | #2567 に記載 |
| `aa256ea` | 上の、失っていた受理の直し | `685520f` と比べ、公開の17,590本で失う受理0。受理は96本増え、全部を Clang の ASan と UBSan つきで動かして正常に終わった。`.nl` 2,889本は、判定も生成Cも同じ |
| `f7e6218` | 古くなった期待1行（Cの判定ずみ）。`tests/p2476/specialized/programs.tsv` の `D-zero-Continue` は、`turn < usize(0)` の腕の `turn + usize(1)` で断る期待だったが、`aa256ea` で受理するので、動かして確かめる側へ移した | この版で、`rollback` を除く全CTest 1,618件を流し、失敗は `p694_named_output`（手元の権限が原因、mainでも同じ）だけ |

**既存の試験の変更（A1、Cの裁定どおり）**

ただの名前の付け替え。終了コードと診断は前と同じです。

| ファイル | 前 | 後 |
|---|---|---|
| `tests/p2349/` の `loop-call-sum`、`loop-copy-sum`、`loop-fault`、`loop-match-after-loan`、`loop-match-edges` と `run.py` | `byte` | `picked` |
| `tests/generated/p2349/` の4本（中身のハッシュが名前なので、ファイル名も変わる。`48e09d91b95b`、`a9a03be1d1d2`、`daf6d0aaf904`、`e6d0c6ee4626` が `b20abea0abb2`、`72dbb74e0fb0`、`c48738a58403`、`7d6435d7d561` に） | `byte` | `picked` |
| `tests/p2492/adler32.nl` | `i1` から `i15` | `at1` から `at15` |
| `tests/p2543/unused.py` | 関数 `u0`、`u1`、… | `unused0`、`unused1`、… |
| `tests/p2429/nodes.py`（乱数の生成器。番号が8や16になると当たる） | `u番号`、`m番号` | `slot番号`、`life番号` |

期待を `P10-RESERVED-NAME` に替え、元の目的は予約されていない名前の例を足して残した物。

| 例 | 前の期待 | 足した例 |
|---|---|---|
| `p2119` の `shadowed_producer` | `P3-NOT-CALLABLE` | `shadowed_function` |
| `p2155` の `byte-shadowed` | `P3-NOT-CALLABLE` | `function-shadowed` |
| `p2287` の `shadowed-numeric-type`、`shadowed-named-widening` | `P3-NOT-CALLABLE` | `shadowed-conversion` |
| `p2287` の `conversion-registered-name` | 受理して13 | `registered-function-name` |
| `ci/minimum/corpus.tsv` の3本（`baeded6d2b15`、`c92dc45d259d`、`6a52276ded64`） | `P3-NOT-CALLABLE` | 上の例から生成した同じ形 |

`tests/p2227` は変えていません。型の宣言の診断（`AVS-DECL-REGISTRATION`）は前と同じです。

**まだ確かめていないこと**：手元で `rollback` の全件は流していません。

- Independent Coordination disposition: 未。FとTの審査もまだです。
- Known deferred follow-up: R10、R8、`consume_array`、R3

https://claude.ai/code/session_014VLHC1NgVHe4W5dZJHG3VZ


---
_Generated by [Claude Code](https://claude.ai/code)_

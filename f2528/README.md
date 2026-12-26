# f2528：第13回の審査（Track F）

基点は main `fb4fdf46`。候補の前に固定した。どの道具も `!!!` が誤受理。mainは全部0。

1本目（#2524、判定の一貫性）
- `callpairs.py newlangc…`：定義の検査が呼出しに先送りしている約束（別の場所、生きているポインタ、支配するdomain、対応するAllocation）と、呼出しの後に忘れるべき事実の対。6つの入口（check、c17、lib、libcheck、beside、alone。aloneは入口のない単位）で流す。答えは手で書いた。`show 名前/none|before|after/direct|wrap|wrap2|arm|loop/0|1` で1本を出す。before・after は、mainが呼出しで断る正しいくり返し（B04）を本体に足した形。
  - 検出力：「呼出しで精度不足になったら、定義の結果を信じる」ように変えた版（README末尾の差分）で、1つの入口あたり23件の誤受理を出す。
  - `span-span` と `struct-inside` の good は、この呼出しでは安全でも、ほかの引数では危険なので、定義が断るのが正しい。
- `conv.py newlangc…`：関係を1〜3本つないで整数の変換の前提を示す形（j）。答えは式。

2本目（#2525、くり返し）
- `loops13.py newlangc…`：a、c、d、e、f、g、h の18の形 × 16の置き場所 × 1か所の変更。答えは `../f2516/interp.py` が全部の入力で決める。
- `bounds.py 開始 終了 newlangc…`：u8の状態2つを運ぶ乱数のくり返し。到達できる状態を全部数え上げて答えを決め、定数を1つ動かして「初めて危険になる値」と「その1つ手前」を出す。使った種 0〜400、1000〜6000。答えは別に書いた模擬実行で、1,500本を各400回動かして照合した（安全なのに落ちる例 0、危険907のうち900は実際に落ちる入力を発見）。
- `adler.py newlangc…`：広い型の剰余（独立原本C04）。答えは式。

弱めた版（`src/semantic_check.c` の `run_body` の `failure:` の直後）
```c
if (caller->status == NL_CHECK_OK && body.status == NL_CHECK_ANALYSIS_PRECISION_LIMIT && function->result が unit)
    return true;
```

## 1本目の候補 PR 2530（`9d76b3da`、`4927da4f`）の審査
- `structs.py 開始 終了 newlangc`（`SEC=秒`）：structの配列の要素へ、2つの参照・範囲越しに書く乱数。答えはPython、受理した物は動かして最後の値も照合する。使った種 0〜9000、20000〜27104。検出力：可能な要素の最初の1つだけ忘れない版（`retained_array_change`）と、合流で最初の腕の値だけを取る版（`join_copy_tree`）を見つける。
- `bytes.nl`・`bytes.c`：`byte` と `u8` の変換を全256値で、Cから呼んで確かめる。

## 2本を合わせた候補 PR 2532（`4d83a10d`）の審査
- `loopmut13.py 開始 終了 newlangc [比べるnewlangc]`（`SEC=秒`、`PRINT=1`、`LATE=1`）：`../f2516/loopmut.py` の乱数を、`loops13.py` の形と、出口の後で計算する値・助けの関係が続けて要る形から始める。使った種 0〜1727、100000〜161279、800000〜820383。
- `late.py newlangc…`：計算されなかった値（余り、商、差）の性質を、早く抜けた出口や別の腕の証明が使わないか。192本。
- `mutdeck.py make 束 開始 終了` / `run 束 newlangc…`：危険な例の束を1度だけ作り、守りを外した版に流す。使った種 700000〜725092。
- 使った種の追加：`bounds.py` 7000〜7600、8000〜8300。`structs.py` 30000〜36832。`../f2495` の `arm2.py`・`rel.py`・`alias.py` 620000〜。`../f2514/copyrand.py` 215000〜217499。
- 道具の誤り（直した）：`structs.py` は、`ref` と `span` を1つずつ取る形で、2つが同じ配列を指す場合も定義の危険に数えていた。これは呼出しごとに確かめる約束。
- `interp.py` の入力は小さい数だけなので、`usize` の掛け算の桁あふれは `loopmut*.py` では見えない。`bounds.py`（u8）が見る。

守りを1つ外した版（`src/integer_guard.c`）と、見つけた道具：
| 外した所 | 見つけた道具 |
| --- | --- |
| `entry_keeps`、`nl_loop_relations_close`、`wanted->exit` の矛盾の条件、`linear_join` の両方、`prove_relation` のやり直し、`linear_evaluated` の `normal_arms` | `mutdeck.py` |
| `linear_evaluated` の `branch_value_prefix` | `late.py`（6本）。乱数の束は見つけない |
| `linear_goal` の `times` | `bounds.py`。乱数の束は見つけない |
| `other_arm_ends` | ここの道具は見つけない。候補の `tests/p2525` の `wrapped-one-too-far` が見つける |

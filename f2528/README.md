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

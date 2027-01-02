# 古い専用のCの道を消す変更（#2596 の4番、Track P、2027-01-02）

**独立Rは、ここを読まないでください。**

mainに入れていない候補です。入口は #2596 の投稿、親は main `7d3e04ad`（#2697 の直しの後）。

- `candidate.bundle`：commitそのもの。取り出し方は `git fetch candidate.bundle cand-old-route cand-old-route-with-owners`（`7d3e04ad` を持つ写しの中で）。
  - `cand-old-route`（`3ce007f3`）：4つのcommit。1 `--experimental-c17-u8-export` を消す、2 古い専用のCの道と、そこだけの試験を消す、3 `loan_read_ptr(p)` の案内（行33）と `P193-CALL-ROOT` の種類、4 固定Arrayの要素の `ref`（行35）。
  - `cand-old-route-with-owners`（`62e3832c`）：その上に、P本線の `1d2f003f` の3つ（`3aa2fdb5`、`428002b0`、`421859c3`）を載せた物。重なりは手で直した。
- `removed_tests.tsv`：消した試験765本と、同じ事を見る試験の対応。列は、消した試験、見ていた事、行の数、`tests/p2596/kept.tsv` の行、ほかの試験。
- `changed_diagnostics.tsv`：main `7d3e04ad` と比べて、診断のコードか文が変わるプログラム。列は、種類（`code` か `text`）、前、後、場所。`repo:` はリポジトリ、`corpus:` はTの公開の集合（名前は中身のMD5）。
- `corpus/`：上の表の `corpus:` の本文。
- `tools/`：使った道具。
  - `cmp.py 前 後 一覧`：終了コード、診断、作るCを比べる。
  - `cost.py 前 後 一覧 本数 check|c`：時間とメモリ。交互に3回ずつ流し、短い方を採る。
  - `tracev.py 前 後 一覧`：作ったCを動かし、数の変数に入った値を順に比べる。`part` は「片方の値の列が、もう片方に順に含まれる」。番地は `P` と書く。
  - `elem.py`、`elem2.py`：配列の要素の `ref` を、`Option` や `struct` や数を返す関数へ渡す形を並べる（行35）。
  - `pe.py`、`auto.py`、`clean.py`、`newdead.py`、`rmfn.py`、`rmfield.py`：決まった値になる式を畳み、届かない関数と欄を消す。C専用の簡単な物で、ほかの版には合わせていない。
  - `table2.py`、`genkept.py`、`addkept.py`、`revalue.py`：対応表と `tests/p2596/kept.tsv` を作った道具。作業中のファイルに頼るので、そのままでは動かない。作り方の記録。
  - `unused.py`：どの試験も読まないファイルを数える。

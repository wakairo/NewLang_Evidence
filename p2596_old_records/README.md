# `tests/` の、どの試験も読まない記録を消す変更と、#2701 の候補（Track P、2027-01-02）

**独立Rは、ここを読まないでください。**

どれもmainに入れていません。入口は #2596 と #2701 の投稿、親は main `7d3e04ad`。

- `candidates.bundle`：commitそのもの。`7d3e04ad` を持つ写しの中で `git fetch candidates.bundle cand-places cand-old-records`。
  - `cand-places`（`102c667a`）：順1の PR 2705（`24d8c33e`）の上の9つ。値の出る所の全部にCを出す直し、`if` で選んだ `ptr`、要素の案内、#2696 の見張り。第36回の順3のPRに入れる。終わりの2つは、Fが可とした `c8a2959a` の後に足した物：`50704b2e`（語Aが深い持ち主の鎖も受理するので、見張りの期待を広げる。試験だけ）、`102c667a`（Clangで組むと大きくなるスタックを減らす。判定とCは同じ）。
  - `cand-old-records`（`54e8daa0`）：`24d8c33e` の上に、読まれない記録4,766個を消すcommitと、文書2つに行き先を書くcommit。順4で、その時のmainの上に載せ直す。
- `records.tar.xz`：消す物のうち、issueか文書がパスで名指ししている506個（58 MB）。残りは、mainの履歴の `7d3e04ad` から `git show 7d3e04ad:<パス>` で読める。
- `named.tsv`：その506個の、パス、大きさ、名指ししている所（5つまで）、所の数。
- `deleted.tsv`：消す全部の、パスと大きさ。
- `tools/`
  - `unused.py`：最初の数え方。**抜けがあった**（CMakeの段で読む物、Pythonの `import`、CIだけが使う物を数えていない）。
  - `del3.py`：直した数え方。組み立てと全件の試験を `strace` で記録して開いた物を残し、残る物から名前と `import` でたどれる物も残す。
  - `noc.py`：受理されてCが出ない物を、Fの表から数える。

# `tests/` の、どの試験も読まない記録を消す変更と、#2701 の候補（Track P、2027-01-02）

**独立Rは、ここを読まないでください。**

どれもmainに入れていません。入口は #2596 と #2701 の投稿、親は main `7d3e04ad`。

- `candidates.bundle`：commitそのもの。`7d3e04ad` を持つ写しの中で `git fetch candidates.bundle cand-2701 cand-2701-with-owners cand-old-records`。
  - `cand-2701`（`798f7c6e`）：古い道を消す `3ce007f3` の上に、#2701 の4つ。枝 `claude/project-thread-rlupfl` の先頭と同じ。
  - `cand-2701-with-owners`：その中身に、P本線の4つ（`1e629612` まで）を重ねた物。
  - `cand-old-records`：`cand-2701` の上に、読まれない記録4,766個を消すcommit 1つ。
- `records.tar.xz`：消す物のうち、issueか文書がパスで名指ししている506個（58 MB）。残りは、mainの履歴の `7d3e04ad` から `git show 7d3e04ad:<パス>` で読める。
- `named.tsv`：その506個の、パス、大きさ、名指ししている所（5つまで）、所の数。
- `deleted.tsv`：消す全部の、パスと大きさ。
- `tools/`
  - `unused.py`：最初の数え方。**抜けがあった**（CMakeの段で読む物、Pythonの `import`、CIだけが使う物を数えていない）。
  - `del3.py`：直した数え方。組み立てと全件の試験を `strace` で記録して開いた物を残し、残る物から名前と `import` でたどれる物も残す。
  - `noc.py`：受理されてCが出ない物を、Fの表から数える。

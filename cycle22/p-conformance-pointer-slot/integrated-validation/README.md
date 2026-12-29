# 第22回 Track P 現mainとの統合候補

C/Pが検査中の候補 `9ffe9e0f87f94a2bcde508070204bd481ef2001e`、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`。親は #2626 取り込み済みmain `7fcdefc393f3ddc76bc125aaade49e68fec38e52`。固定候補 `c222b1a9a62d7f00013fcd9ea4a7540673b68c24` を適用した。統合の対象は固定候補の1コミット。

元基点→固定候補と現main→統合候補の `git diff --binary` がバイト一致した。元基点→現mainと固定候補→統合候補の差分もバイト一致し、いずれも #2626 の `src/diagnose_syntax.c`、`src/parser.c`、`tests/p2584/run.py` の変更だけ。確認に使った差分のSHA-256は `diff.sha256` にある。`git diff --check` と作業ツリーのcleanを確認した。

## Releaseの確認

GCC 14.2.0によるフロントエンドのみのReleaseビルド。`newlangc` のSHA-256は `release.sha256` にある。上位の `inputs/` にある固定17形はCHECKとC17の両入口で9受理・8拒否。先頭診断、拒否時の名前付き出力の保持、GCC 14.2.0とClang 23.1.3によるO0・O2・ASan+UBSanの54ネイティブ実行がすべて固定候補の結果と一致した。受理した9件の生成Cもバイト一致した。局所貸出し、リンクfield、#2626の診断に関する焦点CTest 4件が成功した。

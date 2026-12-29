# 第24回 · ループの選択と到達不能の注意

基点は `a7d6f11abb83f458a0806242932b3217d4a47478`、tree `a8bbd7effde4d5082b8dd3b602319426a3ecf2b0`。GCC 14.2、Release、frontend-only。同じ基点の静的ライブラリに、`ordinary-reading.patch` を適用した `src/main.c` だけをリンクして通常ループ経路を選んだ。Compilerの配布候補にはこの実験差分を含めない。差分は呼出し元の読みに `ordinary` を指定する2か所。

## A #2628

- 不変な外側の走査 `may_specialize` と、実検査で特殊ループが観測された時の `all->specialized` は別の判定。今回の読み切替は後者を変更しない。前者の走査を通り抜けた後で後者が取消しを駆動する対照は引き続き未確認。 [Aの追跡](https://github.com/wakairo/NewLang_Compiler/issues/2628)
- `tests/p1123/sources` の15本とS30原本を比較。両版とも12本はCHECKとC17生成、GCCの厳格なC17 O0/O2実行まで成功。4本の先頭診断は一致。S30のC17も一致。生の生成Cが変わる正例は8本。6本は終了時の旧値・新値・外側と兄弟の値をassertで明示し、両版・O0/O2の24実行に合格した。
- `tests/p1107/sources/02-inline.nl` の単一 `break` は両版が通り、`recovered=153`、`active_old=78`、`active_now=153`、`spare_now=203` の実行時確認も各版O0/O2で成功。`tests/p1355` の2本は両版で通り、生成Cは別。`tests/p1236/sources` の5本は両版が型で拒否したため代替を判定する正例に数えない。
- 通常経路を使った有限の代替が成立した。従来の精密な各経路について全対応範囲の実発行、受理、エラー時の保存、費用の同等性は未確定。現行の守りを保ち、退役は保留する。

再現時は基点から2本を同じ構成でビルドし、片方にだけ添付patchを当てる。S30原本は [恒久試験の固定版](https://github.com/wakairo/NewLang_Compiler/blob/06161e2d914439e0815e26f96915b0d5562b0a36/tests/p2596/S30.pank)。両方で `--check`、`--emit-c17-to`、`gcc-14 -std=c17 -pedantic-errors -O0` と `-O2` を使い、`postconditions.tsv` の行は原本の最終 `return unit` の直前に同じ値のassertを置く。`preferred_attempts` は別途 #2631 のトレースで得た定義試行の行数で、実際の特殊経路の回数は表さない。

## B #2611

公開された `h1(a: usize)` 原本を通常CHECKに通し、`export(c)` だけを足す版をC17に出力した。両入口の注意は空。C17を厳格なO0/O2で実行し、引数 `0` と `5` がともに `1` を返すことを確認した。先頭の `break` より後の除算が実行されない形で、注意が消える既知の差が残る。 [Fが固定した原本](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8161018146)

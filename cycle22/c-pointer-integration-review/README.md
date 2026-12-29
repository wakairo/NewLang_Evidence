# 現 main 上の局所ptrスロット候補をCが照合

Compiler `9ffe9e0f87f94a2bcde508070204bd481ef2001e`、親 `7fcdefc393f3ddc76bc125aaade49e68fec38e52`、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`。固定 GCC 14.2 Release frontend-only バイナリの SHA-256 `9ec5c0b9dd16fbf58eff741f6753e1a3788e551fee2ae83fec39dfa0fbf7f136` を検証して使用した。

- 固定の局所ptr形6本と最初の適合対照の `local-ptr-loan-write.nl` を、通常のCHECKとC17に渡した。正例5本は両入口を通り、GCC 14.2・Clang 23.1.3の厳格C17 `-O2` 実行で全assertが成立。元のptrが指す11、スロットの書換え後に指す22、複数回の置換で取り出した値、既存の読取りを含む。
- 配列長と実フィールドの正しい2つの綴りは両入口を通り、両Cコンパイラで実行成功。曖昧な `.len` の2対照は `SOURCE-DOT-RESERVED` を保ち、実フィールドと借りたspanのそれぞれの案内を出す。
- ptr対象を合流させる対照、格納型の違う対照、owner入り積の組み直しcontinue、§18.1cの非Copy payloadは、両入口で以前と同じ番号の診断を出す。拒否6例で指定済みC出力を全て保持した。期待する負例と未実装に由来する精度・適合上の拒否を区別する。

全13件は [両入口・実行の一覧](results/summary.tsv)。上記はCの焦点検査であり、Pの全件・Tの公開原本・F独立審査には別の証拠を使う。

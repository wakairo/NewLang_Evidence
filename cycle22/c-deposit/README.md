# §18.1c の型と実旧値を分けた対照

Compiler `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` の GCC 14.2 Release frontend-only を使用。実行ファイルSHA-256 `f1106c27ecebea8aea411636e7c5c007b4891cf70d8d3409d1f2cf5ba8af04b9`。

- `canonical-helper.nl` は現行 §18.1c の `Node`・`Owner`・`Holding`・`deposit` をそのまま置き、空のエントリを足した。CHECKも通常C17も `Holding` 宣言の `SUM-PAYLOAD-PROFILE`（exit 3）。helper内の本体検査やcalleeの引き渡しへ到達しない。別の対照では Domain と整数だけの所有者でも同じ型の完成で拒否された。
- `copy-sum.nl` は全体がCopyの対応する型とmatchが通ることを確認する。CHECKとC17はともにexit 0。
- `copy-helper.nl` は同じCopy型に対して借りた保管先への `replace` と実旧値の返却を二回実行した。CHECKと通常C17はexit 0。厳格なC17の GCC 14.2 と Clang 23.1.3 の `-O2` ネイティブで、初回のEmpty、2回目に置換された1、最終値2の自己検査をすべて満たした。Copy値でこの操作が動いても、非Copyの元の責務、旧occurrence、すべてのfailure worldの検証を証明するものではない。

```bash
/path/to/newlangc --check canonical-helper.nl
/path/to/newlangc --emit-c17-to canonical-helper.c canonical-helper.nl
/path/to/newlangc --check copy-helper.nl
/path/to/newlangc --emit-c17-to copy-helper.c copy-helper.nl
gcc-14 -std=c17 -pedantic-errors -O2 copy-helper.c -o copy-helper-check
./copy-helper-check
```

# 第31回 Track P タグの異なる所有者継続のC17

[#2655](https://github.com/wakairo/NewLang_Compiler/issues/2655) の候補は `2828c70e61a0b930c3cf9180978dbd3b8b7587ee` / tree `4e9c7ef3c16974afb841a9620a78cbfa2e31db98` / 親 `b67fca302913ac68b6d51c344dd220582a242f50`。比較基線と拒否時の生Cは [#2654の固定記録](https://github.com/wakairo/NewLang_Evidence/tree/a820766f82c217cba83f75e0937c04574dcaeb37/cycle31/p-2654) にある。

## 候補が確認する内容

既知のSealedを選ぶ経路では、古いwrapperとconstructorの履歴を保ち、同じ実payloadの責務を新しい結果wrapperへ移す。反対側の実経路に既に付いている非所有の空タグだけを結果の可能性へ加える。Sealedの実Allocation、root、Domainは選んだ側の元を保つ。反対経路に空タグの証拠があり、選択された側の古いwrapperが終了し、Sealed payloadが元と対応していることを通常C17の計画でも照合する。

[照合ログ](observed/checked-tag-witness.txt) では両経路が別の実payloadを保存する。実腕1はタグ2と1を元から持ち、実payload 14を保持。実腕2は元の既知タグ2でwrapper 31を終了し、実payload 29を同じIDのまま新wrapper 36へ移す。空タグ1は反対腕から認証する。後続の各計画で、空タグでは解放せず、Sealedタグでは実payloadに対応した領域を読み、その実Allocationを一度解放する。

C生成器は関数の宣言と定義ごとに局所symbolを出力順に一対一で採番する。参照と宣言は同じ写像を使う。タグ、演算、外部名、文字列、領域操作は従来の生成器から出る。認証済みの全経路で生成したC17の全バイトが一致した場合に公開する。二経路と非計装版の [生成C](observed/common.c) のSHA-256は `3d5e38c6af4ea9f43da99706ee1f117a1bb885dd147e06d01dfe2446b7d4ffef`。

## 実行と拒否

[実測表](observed/native.tsv) の16実行は全て終了0。#2654原本と#2655の対照を、GCC 14.2とClang 23.1.3 ASanで、通常時と三件の確保失敗注入で照合した。#2655で右項の確保成功は `A1:1 A2:1 A3:2x1 F3 F2 F1`、失敗は `A1:1 A2:1 N3:2x1 F1 F2`。外側MATCHの既存確保に失敗したケースは `A1:1 N2:1 F1` で、右項は呼ばれない。

[同一タグ・異なる処理の対照](observed/changed-arm.diff) は、二番目の計画のSealed腕の戻り値だけを計装で0にした。タグと解放先は同じ。C17は終了4であり、[指定出力](observed/changed-arm-named-output.txt) は入力前のまま保持した。計装は候補に含まれない。異なる二つの空タグを持つ [別入力](inputs/distinct-empty-tags.nl) は両入口の精度拒否が残る。Cライブラリと実験用u8 exportも #2654 の追補どおり、所有者の試験形はP13、通常のCopy値対照は成功。 [入口個票](observed/entry-boundaries.tsv)

CLIコーパスは3,054/3,054、`tests/p2557/holding.py` はGCCとClang ASanで全通過。Clang ASanでビルドしたコンパイラ自身も両入口を通過し、リーク報告なし。独立審査とCompiler採用はCの記録で追う。

## 再現

通常の候補ビルドではGCC14.2 Debug、`-DNEWLANG_FRONTEND_ONLY=ON` を使った。

```bash
newlangc --check inputs/owner-effectful-c17.nl
newlangc --emit-c17-to /tmp/p2655-owner.c inputs/owner-effectful-c17.nl
gcc-14 -std=c17 -O2 -Wall -Wextra -Werror -pedantic /tmp/p2655-owner.c /path/to/NewLang_Compiler/tests/p2507/trace.c -Wl,--wrap=malloc,--wrap=calloc,--wrap=free -o /tmp/p2655-owner
P2507_FAIL=3 /tmp/p2655-owner
```

二経路の照合と拒否の計装を再実行する場合は、候補の別checkoutに [観測差分](observe.patch) を適用してビルドし、その `newlangc` を使う。

```bash
mkdir -p /tmp/p2655-good /tmp/p2655-different
P2655_C17_PATH_DIR=/tmp/p2655-good newlangc --emit-c17-to /tmp/p2655-good/named.c inputs/owner-effectful-c17.nl
cmp /tmp/p2655-good/path-{0,1}.c
printf 'prior C17 output\n' > /tmp/p2655-different/named.c
P2655_C17_PATH_DIR=/tmp/p2655-different P2655_MUTATE_SEALED=1 newlangc --emit-c17-to /tmp/p2655-different/named.c inputs/owner-effectful-c17.nl
cat /tmp/p2655-different/named.c
diff -u /tmp/p2655-different/path-{0,1}.c
```

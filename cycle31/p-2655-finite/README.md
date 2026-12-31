# 第31回 Track P 有限タグ集合を持つ所有者の継続

[#2655](https://github.com/wakairo/NewLang_Compiler/issues/2655) の後続候補は `b1f5a0e0ab635b464162fb4955cc33c92a7f7ab2` / tree `6fd9ecead7556f48530516a41a1171f16810a9f6`。親 `2828c70e61a0b930c3cf9180978dbd3b8b7587ee` の挙動は [前の固定記録](https://github.com/wakairo/NewLang_Evidence/tree/36ea0d2c7c59ec3455da17e9185bc31198e7ab20/cycle31/p-2655) にある。

## 何を確認するか

`both-paths.nl` は前の公開 `distinct-empty-tags.nl` の原文。二つの元が確保に失敗した場合はそれぞれVacantとDeniedになり、後続の `close_letter` はVacantで0、Deniedで1、Sealedで実領域の値を返す。前候補では、二つの独立な無責務引数が異なるタグを持つ定義検査で、どちらの結果にもownerがないため、通常CHECKと名前付きC17が `P13-JOIN-PRECISION` だった。

定義検査では異なる無責務タグの退出を既存の経路検査に渡す。実行時の選択では、各腕の既存 `nl_custody_sum_cases` が認証した有限タグ集合を使う。両腕に共通する所有タグに対して、無責務タグ集合の和を結果に保持する。現在の腕の元を付け替えず、元のwrapperを終了して同じ実payloadを新wrapperへ移す。他方の腕から加えるタグにCopy payloadがあるときは、そのタグの認証済みの値だけを移す。

[検証ログ](observed/checked-tag-witness.txt) では、実腕1はSealedタグ3・Vacantマスク0x1から集合0x3へ、実payload 14をそのまま渡した。実腕2はSealedタグ3・Deniedマスク0x2から集合0x3へ、実payload 29をそのまま渡した。両経路と通常ビルドが生成した [C17](observed/common.c) のSHA-256は `c68fbaa8db1152c83751607b8d041a5c74c7b98e65faef4301879b220aa3708e`。生成CのVacantとDeniedは別のcaseで0と1を返し、Sealedだけが渡された実領域を読んで、その実Allocationを一度解放する。

## 実行と拒否

GCC 14.2とClang 23.1.3 ASanで [22実行](observed/native.tsv) は全て終了0。確保を個別に失敗させ、Vacantは0、Deniedは1を期待値としてassertした。DeniedをCopy payload付きにした対照も1を返す。二つの実元がともに確保失敗して、右項だけ成功した場合は一時領域を一度解放する。右項の確保も失敗した場合は解放を呼ばず、両条件で選ばれたタグの値を返す。成功時の列は `A1:1 A2:1 A3:2x1 F3 F2 F1`、右項だけ失敗した列は `A1:1 A2:1 N3:2x1 F1 F2`。

閉じなかった元が一方の腕に残る対照は両入口 `P6-AVAILABILITY-JOIN` となり、指定出力を保全する。計装でSealedタグと解放操作を保ったまま片方の戻り処理だけを0に変えた [負対照](observed/changed-arm.diff) は、C17終了4で [既存出力](observed/changed-arm-named-output.txt) を保全した。計装は候補に含まれない。

通常のCLIコーパスは3,054/3,054、holdingはGCCとClang ASanで通過。同じ候補をClang ASanでビルドし、通常CHECKと名前付きC17の両入口でリーク報告なし。Cライブラリと実験用u8 exportの従来の精度拒否はholdingで確認済み。Compilerの採否と独立審査はTrack Cが扱う。

## 再現

候補の通常ビルドで試験する。`trace-multiple.c` はCompilerの `tests/p2507/trace.c` に、拒否する確保番号をコンマ区切りで受け取る処理を加えた公開計装。

```bash
newlangc --check inputs/both-paths.nl
newlangc --emit-c17-to /tmp/p2655-finite.c inputs/denied-one.nl
gcc-14 -std=c17 -O2 -Wall -Wextra -Werror -pedantic /tmp/p2655-finite.c trace-multiple.c -Wl,--wrap=malloc,--wrap=calloc,--wrap=free -o /tmp/p2655-finite
P2507_FAIL=1,2 /tmp/p2655-finite
```

候補の別checkoutに [観測差分](observe.patch) を適用してビルドすると、照合済みの経路ごとのC17とタグ・payloadの記録を取得できる。

```bash
mkdir -p /tmp/p2655-finite-equal /tmp/p2655-finite-different
P2655_C17_PATH_DIR=/tmp/p2655-finite-equal newlangc --emit-c17-to /tmp/p2655-finite-equal/named.c inputs/both-paths.nl
cmp /tmp/p2655-finite-equal/path-{0,1}.c
printf 'prior C17 output\n' > /tmp/p2655-finite-different/named.c
P2655_C17_PATH_DIR=/tmp/p2655-finite-different P2655_MUTATE_SEALED=1 newlangc --emit-c17-to /tmp/p2655-finite-different/named.c inputs/both-paths.nl
cat /tmp/p2655-finite-different/named.c
```

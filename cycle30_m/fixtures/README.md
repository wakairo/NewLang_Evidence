# 3条件の通常入口とnative対照

[公開 z1/z2](https://github.com/wakairo/NewLang_Evidence/tree/53031c9993a4e2c066d68d4d1a3f7508026743b1/advisor-probes/compiler-e165edcd/facts) に、need=false版と失敗／不要を個別に判定する負例を追加した。固定 e165edcd のRelease CLI SHA-256 a218db3355bbdfefe431e777daac8bdd2235792fbfe889c03ba85d0d7c3e995b で確かめた。正例2本はCHECK/C17とも終了0。厳格C17を生成し、GCC 14.2のC17から、検証用の確保ラッパーとリンクして実行した。

| 条件 | 予定 | 実際 |
| --- | --- | --- |
| 成功 | 元4・新8を発行し、元が先に、新が後に終了 | [2発行・2解放](success.native.txt) |
| 確保失敗 | 元4を発行、次の確保が失敗、元だけ終了 | [2試行・1解放](failure.native.txt) |
| 伸長不要 | 元4だけを発行・終了 | [1発行・1解放](unneeded.native.txt) |

ラッパーは最大2確保まで、実確保の識別・サイズ・解放順を観測し、不明な解放／解放漏れがあれば実行を止める。本例はゼロ配列の確保・読み取りを扱う。典型的な伸長処理の内容保存・コピーは検証していない。元を4とした条件で、失敗または不要の腕だけに添字6を入れた二つの負対照と元のz2は、CHECK/C17とも3 SPAN-ELEMENT-BOUNDS、既存出力を保持した。

この試料は本体入りの通常コンパイラの対照。同じ三経路を本体無しでどう判定するかは [射影の設計](../CONDITIONAL-FACTS.md) を参照。

## 再現

固定CLIのパスを指定し、このディレクトリで実行する。

    result_dir=$(mktemp -d)
    newlangc=/path/to/fixed/newlangc
    "$newlangc" --check need.nl
    "$newlangc" --emit-c17-to "$result_dir/need.c" need.nl
    "$newlangc" --check no-need.nl
    "$newlangc" --emit-c17-to "$result_dir/no-need.c" no-need.nl
    gcc-14 -std=c17 -pedantic-errors -Wall -Wextra -Werror -O2 -Dmain=m30_generated_main -c "$result_dir/need.c" -o "$result_dir/need.o"
    gcc-14 -std=c17 -pedantic-errors -Wall -Wextra -Werror -O2 -Dmain=m30_generated_main -c "$result_dir/no-need.c" -o "$result_dir/no-need.o"
    gcc-14 -std=c17 -pedantic-errors -Wall -Wextra -Werror -O2 "$result_dir/need.o" allocator.c -Wl,--wrap=calloc,--wrap=free -o "$result_dir/need"
    gcc-14 -std=c17 -pedantic-errors -Wall -Wextra -Werror -O2 "$result_dir/no-need.o" allocator.c -Wl,--wrap=calloc,--wrap=free -o "$result_dir/no-need"
    PANK_TEST_FAIL_SECOND=0 "$result_dir/need"
    PANK_TEST_FAIL_SECOND=1 "$result_dir/need"
    PANK_TEST_FAIL_SECOND=0 "$result_dir/no-need"

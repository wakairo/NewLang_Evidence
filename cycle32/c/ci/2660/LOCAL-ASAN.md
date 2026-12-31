# 本線Draft #2660 の独立ASan再実行

GitHubで固定したHEAD `b51abef678038a5425225b9af8ea62fb36c1c83d`、tree `33abc30c753c5aaab17644d3661d3fcbcdf530e0` を独立checkoutに取得。GCC 14 Debug、frontendのみ、`NEWLANG_SANITIZER=address` で `newlangc` をビルドした。下記の各スイートは同じ実行物に対してexit 0。局所の再実行であり、独立F/Rと自然PRのFullは別の採用条件。

| スイート | 結果 |
| --- | --- |
| `tests/p2557/holding.py` | success |
| `tests/p2557/owner_continue.py` | success |
| `tests/p2557/ordinary.py` | success |

実行形式は `python3 -B <suite> <build>/newlangc gcc-14 address`。直後の末尾消費・Copy束縛、名前解決の負例、単一ループの既存対照を含む。Draftが未対応とする別関数での所有値の受渡しはこの結果から成功とは判定しない。 [候補PR](https://github.com/wakairo/NewLang_Compiler/pull/2660) · [独立Fの照会](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8248707828)

## P REPAIR FIRST · 通常 join と同じ loop への退出を旧版で判別

旧公開 `b4c759a8cb9e9c1afc862bc78943ca018a62ad35`、compiler SHA-256 `de4b7b36087280c90712ec76d4b17fed77e717bdd39223232e217d2fc1980f2c` で自作入力を測定しました。

| 対照 | CHECK / C17 | 最初の結果 |
| --- | --- | --- |
| 同じ反復で、read loan 後の独立 Copy sum の腕がすべて正常 | 0/0、strict GCC O0/O2 通過 | 成功113／短入力229 |
| 同じ取得と照合で、一腕を同じ loop の単独 break に変更 `372916b7…` | 3/3、stdout 0 | `RESULT-MATCH-PROFILE` · requires normal arms |
| 同じ取得と照合で、一腕を有限の continue／短入力 break に変更 `e98c3c5d…` | 3/3、stdout 0 | 同じ all-normal 判定 |
| 名義4 variant、2つの実 carry、通常 join・break・continue `8bd989ab1737ba68d59c7d66c2e21f97c844de26231ea9b4e9cfef9a2a8d168b` | 3/3、stdout 0 | 最初の同じ loop 制御腕で同じ診断 |
| まだ loan 内で外側へ break／continue の arity・型違い／捕獲した元の occurrence が変わる Continue | CHECK 3 | `P14-CONTROL-CONTEXT`／`P14-CONTINUE-ARITY`・`P14-CONTINUE-TYPE`／`P14-ITERATION-ESCAPE` |

既存の `source_control` は実 operand と同じ loop の投影を検査してから edge を発行します。現在は `function_match` がその edge を一律退けます。修復では実 edge を通常結果と混ぜず、既存の loop/arm の検証で型・対象・post-state を照合します。C17 では通常の C の switch が loop の break を捕まえないことも実値で確認します。正例は各腕の実到達と短入力時の read ゼロ、負例は元の診断責務と出力保全を確認します。独立 g9e の再測定は独立 R が行います。

[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2349#issuecomment-7868142236) · [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2349#issuecomment-7868081277)

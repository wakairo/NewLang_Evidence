## P REPAIR FIRST · 旧HEADで局所配置と貸出終了後の判定を分離

| 旧 pin の対照 | CHECK / C17 | 最初に止まる責務 |
| --- | --- | --- |
| 自作 `local-array-materialization.nl` `580fd0ed10aaafceace25e4df468f1232ae99de60c089a41e7c68081f47ca16d` | 実 main `a8ea3f7`・旧 `d3c7cda`・`f91e385` で 3/3 `P3-INTERNAL` | 貸出・走査・sum・match を全て外しても、引数なしの実 `u8` call の局所 Array 束縛で再現。未呼出し定義および by-value formal は 0/0、strict O0/O2。実 call の旧 Copy 記録は固定 aggregate を受け、2個の u8 child を前提にする。 |
| 自作 `retained-post-loan-match.nl` `bf6c4fddd0ed447a3d842078b26583d7a4f231f641b3f3c9e7ce71ff47393287` | `f91e385` で 3/3、二つ目の match に `RESULT-MATCH-PROFILE` | Array は caller から値渡し。反復の本体で既存の Array read loan と実 child の Copy match を通過。閉じた loan の通常 Copy 結果を**同じ活動中反復**で照合すると、入口が現在の Array read loan を要求する。未呼出し定義でも再現。 |
| 自作 `retained-post-loan-scalar.nl` `eb9b87b845a1f55368de334445cf9083226d7682db6ae2885b114234c8b35384` | 同じ `f91e385` で 0/0、strict O0/O2 native | 同じ Array formal・添字・loan・走査で、貸出の結果を scalar にすると通過。成功113、短入力229。 |
| 案A独自 `read-result-then-match-in-loop.nl` と反復外対照 | 同じ `f91e385` の実 scanner call 位置で 3/3 と、反復外は 0/0、strict O0/O2 native | actual Array child をそのまま Copy して loan の外で照合。案Aの脱出腕対照は同じコードでも「requires normal arms」、今回の入口対照は「needs an unloaned function body or an eligible fixed Array read loan」。 |

局所 Array の既存不足は今回の修復から分離。修復するのは、既存 ordinary loop で、貸出が続いている場合と既に閉じた場合に、同じ実 Copy package・正常腕・entry/backedge を正しく照合する規則です。範囲、mode、逃避、腕から別の出口へ移る境界は引き続き検査します。独立固定 `g9e` の共有所見は scanner 呼出しでの CHECK 3。上表はその公開症状を持つ P／案Aの判別対照であり、固定原本の再測定は独立 R から得ます。

[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2349#issuecomment-7867710779) · [F/C の判別](https://github.com/wakairo/NewLang_Compiler/issues/2349#issuecomment-7867685427)

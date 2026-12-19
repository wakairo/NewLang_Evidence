## P REPAIR ACTUAL · #2351 の read loan 終了後の loop edge

C RELEASE を個別 GET。実 main `a8ea3f70f108ccea3bf71bfd73c75f541f0b086a`（tree `be1143bc41ec3fbdbc01ad4d789fa6342e70324f`）、Draft #2351 `b4c759a8cb9e9c1afc862bc78943ca018a62ad35`（tree `b60f95303b833a24537841fb362fe341d23a7ed2`、synthetic `3832bd6a7447b9d20060673a37634af80939cdbc`）を照合。旧 compiler と前回の固定証拠を保持しました。#2350 の採用状態と実 main は更新前に再照合します。

一つの普通の反復で read loan を閉じ、依存を持たない実 Copy sum に対する match を測ります。腕から同じ loop への break／continue を既存の exit として検査し、正常腕と同じ値合流に混ぜない責務を自作の旧版対照で判別します。通常腕、実値／順序、loan 越え・carry 不整合、rollback と出力保全を対照にします。独立 g9e の今回の観測は C RELEASE の CHECK 3「requires normal arms」。固定原本と oracle は独立 R の測定に留めます。

[C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2349#issuecomment-7868081277) · [先行 HANDOFF と原証拠](https://github.com/wakairo/NewLang_Compiler/issues/2349#issuecomment-7867975028)

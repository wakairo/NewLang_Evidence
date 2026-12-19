## P REPAIR ACTUAL · #2350 Required Clang の旧 Bool 期待

C 追記を個別 GET。同じ sole P として Draft #2350 の公開 HEAD `64c6c071eaecac9833606ff5c180d032f23134cd` を固定しました。開始時の保護 main は `2b76722a28d3096c0b178501625d3331ccc14634`、#2348 は取得時点で未採用です。#2349 の公開 `d3c7cdae8041b7a84fea6c2d298ab35a44f5f09a` と私有作業域は保全。

`if(true){unit}else{unit}` の原文と旧期待を固定し、公開 source-fragment の実 CHECK、周辺の真偽値・IF の拒否対照、通常 C17/native を切り分けます。Pank Minus 0.7 §§6.2・27.4 に照らして更新対象を確定し、公開前に #2348 採用と実 main を再確認します。[C 修復追記](https://github.com/wakairo/NewLang_Compiler/issues/2344#issuecomment-7867014061)

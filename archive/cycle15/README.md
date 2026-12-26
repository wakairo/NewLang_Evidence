# 第15回の証拠の索引（2026-12-26 JST）

基点は main `3ec29202`。採用は1本：main `56c8f0607c5c0cd19a53a72749c784f874a6c010`（PR #2551、候補 `26e6c8cb9917fd65ee07adc47cc69a6734a15cf9`。#2552 と #2553 を含む）。結論と残件は [締めの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8094487325) 、mergeの前の記録は [PR #2551](https://github.com/wakairo/NewLang_Compiler/pull/2551#issuecomment-8094477242) 。

## 何を知る前に試料を固定したか

| 試料 | 固定した人と時点 | 結果 |
| --- | --- | --- |
| 独立原本（#2550）正しい82本、悪い30本 | R。11:37:54Z、commit `7574c3b9aef021d06830217a1cb32e02d7f9afc6`、候補のPRより前 | [結果](https://github.com/wakairo/NewLang_Compiler/issues/2550#issuecomment-8094418938) 、[原本](https://github.com/wakairo/NewLang_Evidence/tree/52952056b5a5913ace94e6b5dc00c9768576256f) 。割れた組が4つ残った。**原本の全体が公開済みなので、もう隠した試料としては使えない** |
| 集合（#2548） | T。候補より先 | [結果](https://github.com/wakairo/NewLang_Compiler/issues/2548#issuecomment-8094119968) |
| 審査の基準（#2548） | F。候補より先。足した集合は結果の中に「候補の後」と書いてある | [結果](https://github.com/wakairo/NewLang_Compiler/issues/2548#issuecomment-8094232708) |
| 再監査の採点の基準（#2547） | V。実際の変更での測定（まだ0件）より先 | [基準](https://github.com/wakairo/NewLang_Compiler/issues/2547#issuecomment-8092389488) |

## この場所の物

- `c-probes/m1〜m3.nl`：Rが見つけた割れの最小形。`m1` と `m3` は断られ、終わりだけ `break` の `m2` は通る（`3ec29202` と `26e6c8cb` で同じ）。
- `c-probes/flipped74.txt`、`flip.sh`：拒否から受理へ変わった74本と、ASan・UBSanで動かす手順。71本が正常に終わり、3本（`zero-step`）は自分の文のとおり終わらない。
- そのほかの `.nl`：中を見ないCの型と、`usize` だけの短いプログラムの再現。`p1`、`p2` はCの書き損じ（足し算の前提が無い）で、証拠に数えない。

## 所在

| Track | commit |
| --- | --- |
| P #2544 | [024dae2c](https://github.com/wakairo/NewLang_Evidence/tree/024dae2c7f99dc823d7c7772ddde9fec2979cdb0/p2544) |
| P #2545 | [141b18d0](https://github.com/wakairo/NewLang_Evidence/tree/141b18d0ee5e95383d81960bc4208591c86ba33f/p2545) |
| F #2548 | [194ddd2d](https://github.com/wakairo/NewLang_Evidence/tree/194ddd2d4f11a1876d1ae693498bf10014ced42e/f2548) |
| T #2548 結果 | [b69669fc](https://github.com/wakairo/NewLang_Evidence/tree/b69669fc3c5060a5eb0a12dfb96c98a34197bb88/archive/cycle15-results) |
| M #2546 errata | [36173bc6](https://github.com/wakairo/NewLang_Evidence/tree/36173bc69a1e0dd4c408dd4fe0d7fc4ac82dc2a4/m2546_errata) |
| V #2547 再監査 | [f5d2a286](https://github.com/wakairo/NewLang_Evidence/tree/f5d2a28683c562ab92b30ee02e48cb99a5ee533f/v2547) |
| 完全移行 #2549 | [0791d99a](https://github.com/wakairo/NewLang_Evidence/tree/0791d99a13ba6e8ec3f757d4a1bb4b6417a6d34e/full-move) |

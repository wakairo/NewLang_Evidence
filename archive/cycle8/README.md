# 第8回の証拠の索引（2026-12-24）

基点は main `3205cd0e`、採用は `95b2d561`（main `35c23a28`、PR #2485）。branchは進むので、commitで固定する。

## 何を知る前に試料を固定したか

| 試料 | 固定した人と時点 | 結果 |
| --- | --- | --- |
| 独立原本12件（#2477） | R。04:58Z、Pの最初の公開より前 | [FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2477#issuecomment-8021216632) → [採用版](https://github.com/wakairo/NewLang_Compiler/issues/2477#issuecomment-8033535472) 。原本はRの環境に保管 |
| 独立原本8件（#2466） | R。第7回 | [FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8009229141) → 同上 |
| 乱数集合3,200件（#2481） | T。測定前にSHA-256で固定。半分は非公開 | `track-t-memo` の `archive/cycle8-next-set` |
| Fの乱数と狙った例（#2467） | F。候補の公開後に作成 | 誤受理1件（`b026fb8a`）→ 採用版で解消 |
| 普通のCの関数40と不具合18（#2478） | V。測定前に選び方と判定を固定 | 書ける 7/40 |

**初回の失敗も残す：** 候補 `b026fb8a` は、解放後の使用を1件受理したので不採用。[停止所見](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8031883280)

## 所在

| Track | commit |
| --- | --- |
| P #2475 | [5c43eafb](https://github.com/wakairo/NewLang_Evidence/tree/5c43eafb9fe0d30b1a53445a736a81ef0606782c/p2475) |
| P #2476 | [bc9c27e4](https://github.com/wakairo/NewLang_Evidence/tree/bc9c27e43f097436a5b215bddbc71eb7c20a9740/p2476) |
| P #2479 | [752a5c7e](https://github.com/wakairo/NewLang_Evidence/tree/752a5c7e8f4947c980cc762874773b1eaa8b6c7e/p2479) |
| F #2467、#2480 | [f12c622c](https://github.com/wakairo/NewLang_Evidence/tree/f12c622ccf77ba9caf5aec905f5293943cd8fe42) |
| B #2480 | [9883d2e1](https://github.com/wakairo/NewLang_Evidence/tree/9883d2e117e6cdaf4f090548b4e0ee9ed0db1a0c/b2480) |
| B #2474 | [acdd4ad2](https://github.com/wakairo/NewLang_Evidence/tree/acdd4ad20b5bed92e585cdf34cfff5690e45e55a/b2474) |
| T #2481 | [50d18591](https://github.com/wakairo/NewLang_Evidence/tree/50d18591523295f65c51eeab32fc60ccfa4002b1/archive/cycle8-next-set) |
| C：失われた163行の復元 | `restored-163/` |
| C：書込みと合流の確認例、助言者146件の結果 | `c-probes/` |

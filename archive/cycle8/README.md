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

## 一組で残す事例：集合が見落とし、差分を読む判断が採用を変えた

| 事実 | 記録 |
| --- | --- |
| 候補 `b026fb8a` は、全CTest、必須CI、Tの3,200件（半分は非公開）、乱数の大半で誤受理0だった | [Tの測定](https://github.com/wakairo/NewLang_Compiler/issues/2481#issuecomment-8031877228) |
| 独立のFが差分を読み、`return` を64回より多く通ると解放後の使用を受理する例を作った | [停止所見](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8031883280) |
| Cは採用を止め、上限を増やすのではなく、番号の表を無くす直しを求めた | [裁定](https://github.com/wakairo/NewLang_Compiler/issues/2475#issuecomment-8032190333) |
| 直した `95b2d561` で、Tの3,200件の判定は1件も変わらなかった | [Tの再測定](https://github.com/wakairo/NewLang_Compiler/issues/2481#issuecomment-8033031903) |
| Fの例は拒否になり、境目の36件も全部拒否 | [Fの再確認](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8033344012) |

**読み取れること：** 乱数の集合は、形の組み合わせと退行を見張る。固定の上限を使い切った後は、狙わないと当たらない。だから「判定の差が0」は、直ったことの証拠にも、危険が無かったことの証拠にもならない。採用を変えたのは、実装を読む独立の判断だった。

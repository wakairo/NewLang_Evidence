# 第11回の証拠の索引（2026-12-25 JST）

基点は main `077e340f`。採用は2本：main `c28d3087`（PR #2512、候補 `83200cf7`。`w@field` の直接読みと内部エラーの修復）と、main `4be6b586`（PR #2511、候補 `e77ffc07`。実行時の長さのバッファ `HeapArray`）。branchは進むので、commitで固定する。

## 何を知る前に試料を固定したか

| 試料 | 固定した人と時点 | 結果（候補 `e77ffc07`） |
| --- | --- | --- |
| 独立原本42件（#2510） | R。06:07:44Z、候補の公開より前。SHA-256で固定。第2版3件は 06:09:45Z | [基線](https://github.com/wakairo/NewLang_Compiler/issues/2510#issuecomment-8058020908) 7/26 → [候補](https://github.com/wakairo/NewLang_Compiler/issues/2510#issuecomment-8063630430) 17/26（第2版で20/26）、誤受理0/16。[原本と期待値](https://github.com/wakairo/NewLang_Evidence/tree/592e2acd183c64f05540dba76f0650606a1db7ec/archive/cycle11-r-originals)は公開済みで、42件・第2版3件・一式のSHA-256は固定時の値と一致。**もう隠した試料としては使えない** |
| field 486対、loop 904対と960対、HeapArray 568対と規則26組（#2509） | T。loopの960対だけは、誤受理が見つかった後に足した。半分は非公開 | [1本目](https://github.com/wakairo/NewLang_Compiler/issues/2509#issuecomment-8062469854)、[2本目](https://github.com/wakairo/NewLang_Compiler/issues/2509#issuecomment-8063490040)。採用した版は誤受理0、mainからの減少0 |
| z32とz39の契約、誤り17個（#2496） | V。候補より先 | [8 → 10/40](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8063221400)、判定は2つとも「得失あり」 |

## 一組で残す事例：止めた版 `a851b214`（くり返しの長さの関係）

必須でない検査まで含め、作った側の乱数16万本と公開の集合では誤受理0だった。Cが差分を読んで手で書いた例で、誤受理が見つかった（`c-probes/pr2512/bad_arm_one_bad.nl`）。

| 見え方 | 実際 |
| --- | --- |
| 乱数16万本、集合904対で誤受理0 | `loop` を `if` の腕の中に置く形が、生成器にも集合にも無かった。足した960対では64件 |
| 負例は「止まった」 | 関数の定義は受理され、具体的な呼出しで初めて断られていた。`main` を空にして数えると見える |
| C17で止まるから安全 | CHECKは誤って受理していた。2回目の証明は守りの2枚目で、1枚目の代わりではない |

Fの乱数28,879本も、既知の穴を見つけなかった。**数える道具が欠陥の形を含まなければ、0は何も言わない。**

`c-probes/pr2512/`：`bad_` は危険な例、`ok_` は正しい例、`w_` は書換えと矛盾した腕。採用した版では、`ok_` のうち関係が要るものは断られる（第12回）。`pr2511/forms*.py` は50形の表（正誤と呼出し）。`forms1.py` の `alias_write` は書き方の誤り、`forms2.py` の `field_used` は正しい例なのに危険と書いた誤りで、数からは直してある。`a187*.nl` は、約束を `assert` で書く形。

## 保証の判断が変わった順番（第8回〜第11回）

| 回 | 採用の時に分かっていたこと | 後で分かったこと | 訂正 |
| --- | --- | --- | --- |
| 8 | 全CTest、必須CI、乱数、隠した600件で誤受理0 | 固定の上限を使い切った後に誤受理。Fが実装を読んで発見（採用の前） | 上限を超える試験を足した |
| 9 | 2本を別々に合格 | 合わせると誤受理。Fが統合差分で発見（採用の前） | 統合差分の独立審査 |
| 9 → 10 | 「誤受理0」で採用 | 腕の中だけの事実を外で使っていた。採用の後、提言の追試で発見 | PR #2504 で直し、「0」を訂正。このmergeで、Cは自分の条件を1つ満たす前にmergeした |
| 11 | merge直前に、条件と証拠を1件に記録（[1本目](https://github.com/wakairo/NewLang_Compiler/pull/2512#issuecomment-8062719671)、[2本目](https://github.com/wakairo/NewLang_Compiler/pull/2511#issuecomment-8063702248)） | 採用の前に、誤受理2種類とコンパイラの異常終了1つを発見 | 直すか、外した |

## 確保の失敗の再現

`r-alloc-failures/`：Rの測定器は公開されていないので、Cが公開された原本だけから別に書いた。`e77ffc07` で、受理20件（最初の版17、第2版3）、失敗の位置は延べ28か所で、Rの報告と同じ。O0・O2・ASan/UBSanの全部で、漏れ、二重解放、確保していない領域の解放は0。解放の順は見ていない。

## 所在

| Track | commit |
| --- | --- |
| P #2506（作りかけの `loop` は `p2506/loop-next`） | [bb895e78](https://github.com/wakairo/NewLang_Evidence/tree/bb895e783b1908c1c90af0e9db04ae28e038e8da/p2506) |
| P #2476 | [21dda02c](https://github.com/wakairo/NewLang_Evidence/tree/21dda02cff4a5fbb82f65151e9b1eb71a54ee61e/p2476/cycle11) |
| P #2507 | [502d30be](https://github.com/wakairo/NewLang_Evidence/tree/502d30be2bb6b254a9b220d718b5926464cb888f/p2507) |
| F #2508 | [5116c8e9](https://github.com/wakairo/NewLang_Evidence/tree/5116c8e9cb4cf2c522b62dc0f42199cfd38e3d0e/f2508) |
| T #2509 | [d7311e4a](https://github.com/wakairo/NewLang_Evidence/tree/d7311e4a84fd9c36c3b7a67c1e98df779a4af6c1/archive) の `cycle11-*` |
| V #2496 | [6738ca5e](https://github.com/wakairo/NewLang_Evidence/tree/6738ca5edcb5d67d5bfd2c0c348e6010489d9c6d/v2496/cycle11) |
| M #2491 | [b030761f](https://github.com/wakairo/NewLang_Evidence/tree/b030761fe8551918948b8899795d935affbe9974/m2491_heap_array_spec) |
| R #2510 | [592e2acd](https://github.com/wakairo/NewLang_Evidence/tree/592e2acd183c64f05540dba76f0650606a1db7ec/archive/cycle11-r-originals) |
| 価値の予備検証の入口 | [#2513](https://github.com/wakairo/NewLang_Compiler/issues/2513) |
| 普通の不具合の核を差し替える検証 | [e4dc1dd9](https://github.com/wakairo/NewLang_Evidence/tree/e4dc1dd99d02209676286234707f0e51760f375c/core-swap) |

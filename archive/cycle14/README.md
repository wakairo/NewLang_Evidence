# 第14回の証拠の索引（2026-12-26 JST）

基点は main `926f45df`。採用は1本：main `cafbdc70270fc15d5b23adc52ff404b2e913a62a`（PR #2541、候補 `e0939c0ed062a4ec5dd326bd1bf4575bb8d1841a`。#2539 と #2540 を含む）。結論と残件は [締めの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8088757892) 、mergeの前の記録は [PR #2541](https://github.com/wakairo/NewLang_Compiler/pull/2541#issuecomment-8088748588) 。

候補は3つあります。`50f36df8`（2本を合わせた物。F・T・R・V・手元の全件はこれ）、`0e2f0629`（ヘッダとの照合だけを直した）、`e0939c0e`（仕様の1行と試験1つ）。CHECKと `OUT.c` は3つとも同じです。

## 何を知る前に試料を固定したか

| 試料 | 固定した人と時点 | 結果（候補 `50f36df8`） |
| --- | --- | --- |
| 独立原本（#2537）良い例101、悪い例140、ヘッダ18 | R。候補を見る前 | [原本と結果](https://github.com/wakairo/NewLang_Evidence/tree/f781b503278848736185b7e16c746ead8ce6ed8b)。誤受理0、ヘッダは17/18。**公開済みなので、もう隠した試料としては使えない** |
| 持ち主とCを呼ぶ形の集合（#2535） | T。07:17Z。候補より先（1形だけ、候補の公開後、中身を見る前に直した）。半分は非公開 | [結果](https://github.com/wakairo/NewLang_Compiler/issues/2535#issuecomment-8088578542) |
| 審査の基準と反例（#2535） | F。候補より先。乱数と中継の例は候補の後 | [結果](https://github.com/wakairo/NewLang_Compiler/issues/2535#issuecomment-8088159246) |
| 40関数、約束の表、上流の変更（#2536） | V。40関数は前の回から固定 | [結果](https://github.com/wakairo/NewLang_Compiler/issues/2536#issuecomment-8088284540) |

ヘッダの18/18は、R の BX03 b を見て直した後の数です。独立の証拠には数えません。

## この場所の物

- `spec/`：採用した仕様の文と、`926f45df` からのpatch。
- `c-probes/extern-c/`、`c-probes/owner-sums/`：Cが手で書いた例。`bad_` は断られるべき例。`extern-c` の悪い例の一部は、範囲の長さが分からないという別の理由で止まる。その分は証拠に数えない。
- `c-probes/header_matrix.py`：ヘッダとの照合の810通り。`0e2f0629` と同じ `src` で、期待と違う物は0。

## 所在

| Track | commit |
| --- | --- |
| P 1本目 #2531 | [c952acb5](https://github.com/wakairo/NewLang_Evidence/tree/c952acb5201e07e91a88d8a9bb87538e9c22eefe/p2531) |
| P 棚卸し #2476 | [9ea7a086](https://github.com/wakairo/NewLang_Evidence/tree/9ea7a0867c84e1ff16a9483faf211afc16c1f178/p2476_cycle14) |
| F #2535 | [c89325af](https://github.com/wakairo/NewLang_Evidence/tree/c89325af72088e89a6a0340865e0cff7e506e25d/f2535) |
| T #2535 結果 | [1dba8e1d](https://github.com/wakairo/NewLang_Evidence/tree/1dba8e1d797cdb7cafc4948bd4ff8028bc814d50/archive/cycle14-results) |
| T #2535 必須CIへの提案 | [479989ff](https://github.com/wakairo/NewLang_Evidence/tree/479989ff50591b59fcac1d04b0e4135480a80f4f/archive/cycle14-required-ci) |
| V #2536 後から入った不具合 | [f5f02d65](https://github.com/wakairo/NewLang_Evidence/tree/f5f02d65b017d6cbb4786cecb0bbda30885719e9/v2536/later) |
| V #2536 実験の手順 | [6971154b](https://github.com/wakairo/NewLang_Evidence/tree/6971154b288d7d542f2162b496c866f230a1b7fd/v2536/plan) |
| B #2534 | [c7643c3a](https://github.com/wakairo/NewLang_Evidence/tree/c7643c3ad9a6b4419f40421f3aef542989ef8f4d/b2534) |

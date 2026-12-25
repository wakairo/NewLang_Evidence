# 第10回の証拠の索引（2026-12-25 JST）

基点は main `5c5ecc33`、採用は main `077e340f`（PR #2505、`646175cd`）。途中で PR #2501（main `5aaca263`、分解で名前を変える書き方）と PR #2504（main `dde9e8ea`、mainの誤受理の直し）を入れた。branchは進むので、commitで固定する。

## 何を知る前に試料を固定したか

| 試料 | 固定した人と時点 | 結果 |
| --- | --- | --- |
| 独立原本31件（#2502） | R。02:15:57Z、候補の公開より前。SHA-256で固定 | [基線](https://github.com/wakairo/NewLang_Compiler/issues/2502#issuecomment-8053188200) 2/24 → [候補](https://github.com/wakairo/NewLang_Compiler/issues/2502#issuecomment-8055875169) 21/24、誤受理0/7。[原本と期待値](https://github.com/wakairo/NewLang_Evidence/tree/9920cfa543f7c578869ff154e0d601ebd9fdc98b/archive/cycle10-r-originals)は公開済み。**もう隠した試料としては使えない** |
| spanの引数400対、関係13形、規模（#2503） | T。候補の公開前に固定、spanは半分が非公開 | [測定](https://github.com/wakairo/NewLang_Compiler/issues/2503#issuecomment-8056315440) 誤受理0、mainからの減少0。69対は正しい側が仕様に反していたので除外 |
| `adler32` の契約（#2496） | V。Pより先に固定 | [8/40](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8055717430)、判定は「得失あり」 |

## 一組で残す事例：前のサイクルの「誤受理0」は誤りだった

| 版 | 起きたこと |
| --- | --- |
| `32df9c81`、`19ef2688` | 誤受理なし |
| `5c5ecc33`（PR #2500、第9回の採用） | **誤って受理。** 通らなかった腕の中だけで正しい事実（比較、割り算と余りの定義、範囲）を、腕の外でも使った。第9回の試験・乱数・独立原本は、どれも見つけなかった |
| `dde9e8ea`（PR #2504） | 直した。「使う所へ来る全部の実行で評価した値か」を1か所で確かめる |
| `077e340f`（PR #2505） | 同じ確認を残したまま、腕の中の事実を合流まで運ぶ |

**読み取れること：** 「乱数で誤受理0」は、その乱数が欠陥を見つけられる時だけ意味がある。守りを1つ外した版で試験が落ちるかを、報告の前に確かめる。今回も、`loop` の守りを外した版は、4種の乱数約2万件をすり抜けた（途中で抜ける `loop` に絞ると5,000件中422件）。

`c-probes/`：Cが手で書いた例。`arm-leak` は腕の漏れ、`spans` は範囲の引数、`relations` は値どうしの関係。`b_` は危険な例、`g_` は正しい例。`g_before`・`g_callnone`・`g_nocall` は正しいが今は断られるので、対になる `b_call*` は証拠にならない。

## 所在

| Track | commit |
| --- | --- |
| P #2492 | [32b67a47](https://github.com/wakairo/NewLang_Evidence/tree/32b67a47765b21bae11b61b8d43ad6948464a643/p2492/span-param) |
| P #2493 | [8b18647e](https://github.com/wakairo/NewLang_Evidence/tree/8b18647e856759e5a3efe53b7d0c13a1a4707973/p2493/relations) |
| F #2495 | [7b6f0e7a](https://github.com/wakairo/NewLang_Evidence/tree/7b6f0e7a1fe25c207acc95d0239cd2ee2c8d4317/f2495) |
| T #2503 | [5b2743cf](https://github.com/wakairo/NewLang_Evidence/tree/5b2743cfc73fc5434d5c29ac2703316981d4559d/archive/cycle10-span-args) と、同じcommitの `archive/cycle10-scale`、[205958cc](https://github.com/wakairo/NewLang_Evidence/tree/205958cc58eb04ccaf07f8d4259aa81447f5ea23/archive/cycle10-arm-facts) |
| V #2496 | [704dc6bc](https://github.com/wakairo/NewLang_Evidence/tree/704dc6bcbe9023541bad4fb2e5388a90ad0c4dd7/v2496)。読解の予備は [`reading/`](https://github.com/wakairo/NewLang_Evidence/tree/46af7f42f5672dbbedb16dd8c9e757fcd05f09f6/v2496/reading) で、未実行 |
| R #2502 | [9920cfa5](https://github.com/wakairo/NewLang_Evidence/tree/9920cfa543f7c578869ff154e0d601ebd9fdc98b/archive/cycle10-r-originals) |
| M #2491 | branch `track-m-memo`（acd79990） |
| C | `c-probes/` |

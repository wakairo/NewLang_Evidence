# 第9回の証拠の索引（2026-12-24〜25 JST）

基点は main `32df9c81`（言語実装は `35c23a28` と同じ）、採用は `6ecb120c`（main `5c5ecc33`、PR #2500）。途中で PR #2497（main `19ef2688`）も入れた。branchは進むので、commitで固定する。

## 何を知る前に試料を固定したか

| 試料 | 固定した人と時点 | 結果 |
| --- | --- | --- |
| 独立原本30件（#2490、`R-2490-v1`） | R。12-24 14:32Z、Pの最初の公開より前。SHA-256で固定 | [基線](https://github.com/wakairo/NewLang_Compiler/issues/2490#issuecomment-8036490565) 11/20 → [候補](https://github.com/wakairo/NewLang_Compiler/issues/2490#issuecomment-8048324959) 17/20、誤受理0/10。原本はRの環境に保管 |
| 乱数集合3,200件（#2494） | T。Pの公開前に固定、半分は非公開 | [基線](https://github.com/wakairo/NewLang_Compiler/issues/2494#issuecomment-8040531104) → [候補](https://github.com/wakairo/NewLang_Compiler/issues/2494#issuecomment-8049147166) |
| 規模の指標（#2494） | T。提言の入力204件を追試してから固定 | 同上 |
| 普通のCの関数40と核18（#2496） | V。第8回に固定。測り直しの規則と予測は、候補を測る前に固定 | [7/40 のまま、誤拒否 6/18 → 2/18](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8048287954) |
| Fの条件（#2495） | F。候補を見る前に、経路をまとめてよい条件を書いた | [候補の審査](https://github.com/wakairo/NewLang_Compiler/issues/2495#issuecomment-8047886275) |

RとTの測定は `bffee6af` で行った。`6ecb120c` との差は `tests/p2493/run.py` だけで、`src/` は同じ。

## 一組で残す事例：それぞれ正しい2本を合わせると、誤りを受理した

| 事実 | 記録 |
| --- | --- |
| #2492 と #2493 は、単独ではどちらもFの審査に合格した | [Fの審査](https://github.com/wakairo/NewLang_Compiler/issues/2495#issuecomment-8047886275) |
| Fは差分を読み、合わせた時だけ `3 - 99` を受理する例を作った | `c-probes/knot.nl` |
| 片方は「経路ごとに確かめた計算」を戻った後に読み、もう片方は経路を1本にまとめて、確かめた経路の一部を捨てていた | 同上 |
| 守り（`paths_closed`）を足し、外すと落ちる試験を入れた | `c-probes/knot.patch`、main の `tests/p2493` |

**読み取れること：** 単独の合格は、合成の合格を意味しない。事実を増やす変更と、経路を減らす変更は、互いの前提を壊しやすい。合わせた差分を、独立の人が読む。

## 所在

| Track | commit |
| --- | --- |
| P #2492 | [371a8553](https://github.com/wakairo/NewLang_Evidence/tree/371a8553875187745ca665eed9ad7d08a2288fbf/p2492)（`span-param/` は、次のサイクルへ送った途中の試作） |
| P #2493 | [9048150d](https://github.com/wakairo/NewLang_Evidence/tree/9048150db349aa3d1484b1120686379901aadfe6/p2493) |
| P #2476 | [6e62d722](https://github.com/wakairo/NewLang_Evidence/tree/6e62d722ea2f68074d289f466c5399360a2fdab2/p2476) |
| F #2495 | [3acf57fa](https://github.com/wakairo/NewLang_Evidence/tree/3acf57fa4c1a915b39711c244eb433b298a14806/f2495) |
| T #2494 | [ef4e80ea](https://github.com/wakairo/NewLang_Evidence/tree/ef4e80ea46a4eaf46a5d4f7a8a70ed83d9e65ce6/archive/cycle9-next-set) と、同じcommitの `archive/cycle9-scale` |
| V #2496 | [7a90dfe1](https://github.com/wakairo/NewLang_Evidence/tree/7a90dfe131cbb2c7ece5c62da4d6d07055f1a2be/v2496) |
| M #2491 | branch `track-m-memo` |
| C：合成の誤受理と、全 `.nl` の前後比較 | `c-probes/` |

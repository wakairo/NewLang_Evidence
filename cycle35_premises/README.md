# 関数の前提の記録（#2596、第35回）

**独立Rは、ここを読まないでください。**

| ファイル | 中身 |
|---|---|
| `stage0.mbox` | 段0（PR 2685、mainに入った）の3つのcommit。main `f0115b33` に `git am` で当たる |
| `readonly-owner.patch` | 上のうち、#2684 の直しだけ |
| `stage1.mbox` | 段1：監査が、定義の前提を記録し、呼出しごとに聞く。main `755ffe8b` に当たる。普段の検査は変わらない |
| `stage2.mbox` | 段2：呼び先の前提を、呼ぶ側の前提へ運ぶ。`stage1.mbox` の上に当たる。普段の検査は変わらない |
| `STAGE2.md` | 段2の決まり、自分で確かめる所、増えた出力、切る番号25〜34 |
| `ordinary.mbox` | 段0b（2つのcommit。errata の `PR XXXX` は、PRの番号が決まったら埋める）：`Array<Option<u8>,4>` の専用の道を外す。`unit` を返さない `main` は、実行するプログラムのCを断る。`stage2.mbox` の上に当たる |
| `PREMISES.md` | 前提の一覧の行、記録する所の番号、FのL1〜L22の対応 |
| `noline.py` | 受理したプログラムの、ソースに書いた呼出しの全部に、監査の行があるかを数える（Tの `calls.py` の読み方を使う） |
| `only-summaries.patch` | 本体を開けない版（調べる時だけ）。`stage1.mbox` の上に当たる |
| `premise_lists.py` | Tの `calls.py` が「要約だけで決まる」と言う呼出しの全部に、前提の一覧があるかを数える。人の約束は、`relies_on` を最後までたどって分ける |

## 監査の出力の読み方

`newlangc --audit-summaries FILE.nl` が、1行に1つのJSONを出します。

- `{"function":…,"assumed":[…],"relies_on":[…]}`：定義が当たり前とした事と、その検査が頼った関数。`no name:` は、名前が付かない事。**`relies_on` は、直接の呼び先だけのことがあります**（要約で決まる呼出しは、本体を歩かないため）。2段下の人の約束（Cの関数、`unchecked`、`assert`）や再帰の輪は、`relies_on` を最後までたどって見ます。段2では、監査自身が最後までたどって `rests_on` に出します（`STAGE2.md`）。
- `{"weakened":…,"asks_more":…}`：定義を、書いた前提のほかは何も知らない世界で、もう1度検査した結果。`asks_more` が `null` でなければ、前提が足りないので本体を開く。
- `{"call":…,"by_premises":…,"premises_not_held":[…]}`：その呼出しで、前提を全部聞いた答え。`by_premises` が `null` なら、全部成り立つ。文字があれば、その理由で本体を開く。
- **行が出ない呼出しがあります。** 監査は本体と比べながら歩くので、本体の検査が「証明が足りない」で止まると、その後の呼出しに着きません（Tが、正しい1,541本のうち3本、10か所で見つけた）。普段の検査は要約で決めるので、受理します。段2の `inside` の行は、この呼出しにも出ます。

## 記録を1つずつ切る

```
cmake -S . -B BUILD -DNEWLANG_PREMISE_BREAKABLE=ON
NEWLANG_PREMISE_WITHOUT=7 BUILD/newlangc --audit-summaries FILE.nl
NEWLANG_PREMISE_WITHOUT=7 python3 tests/p2596/premises.py BUILD/newlangc   # 落ちれば、試験が気付く
```

番号は `PREMISES.md` にあります。普通に組むと、切る口はありません。

## 第35回の終わりに（main `5c39e197`）

- 段3はmainに入った（PR 2695）。次の仕事は `LINK_WORD.md` 。
- `old-route/`：古い専用のCの道に頼る物を数える道具。**第36回で道を消す時に使う。**
- `loan-in-callee/`：変数を指す `ptr` を、関数の中で借り直す形の小さい例（#2596 issuecomment-8302048028）。
- `tools/`：`lost.py 旧 新 集合…`（失った受理）、`mut3.py`（段3の守りを1つずつ外す）、`san.py`（sanitizer つきのコンパイラで流す）、`r27d.py`。版と集合の場所は、どれも中に直に書いてある。

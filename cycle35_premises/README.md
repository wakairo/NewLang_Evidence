# 関数の前提の記録（#2596、第35回）

**独立Rは、ここを読まないでください。**

| ファイル | 中身 |
|---|---|
| `stage0.mbox` | 段0（PR 2685）の3つのcommit。main `f0115b33` に `git am` で当たる |
| `readonly-owner.patch` | 上のうち、#2684 の直しだけ |
| `stage1.mbox` | 段1：監査が、定義の前提を記録し、呼出しごとに聞く。`stage0.mbox` の上に当たる。普段の検査は変わらない |
| `PREMISES.md` | 前提の一覧の行、記録する所の番号、FのL1〜L22の対応 |
| `only-summaries.patch` | 本体を開けない版（調べる時だけ）。`stage1.mbox` の上に当たる |
| `premise_lists.py` | Tの `calls.py` が「要約だけで決まる」と言う呼出しの全部に、前提の一覧があるかを数える |

## 監査の出力の読み方

`newlangc --audit-summaries FILE.nl` が、1行に1つのJSONを出します。

- `{"function":…,"assumed":[…],"relies_on":[…]}`：定義が当たり前とした事と、その検査が頼った関数。`no name:` は、名前が付かない事。
- `{"weakened":…,"asks_more":…}`：定義を、書いた前提のほかは何も知らない世界で、もう1度検査した結果。`asks_more` が `null` でなければ、前提が足りないので本体を開く。
- `{"call":…,"by_premises":…,"premises_not_held":[…]}`：その呼出しで、前提を全部聞いた答え。`by_premises` が `null` なら、全部成り立つ。文字があれば、その理由で本体を開く。

## 記録を1つずつ切る

```
cmake -S . -B BUILD -DNEWLANG_PREMISE_BREAKABLE=ON
NEWLANG_PREMISE_WITHOUT=7 BUILD/newlangc --audit-summaries FILE.nl
NEWLANG_PREMISE_WITHOUT=7 python3 tests/p2596/premises.py BUILD/newlangc   # 落ちれば、試験が気付く
```

番号は `PREMISES.md` にあります。普通に組むと、切る口はありません。

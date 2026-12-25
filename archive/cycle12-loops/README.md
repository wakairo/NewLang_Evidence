# くり返しの置き場所と抜け方（第12回、#2517 の2）

固定した時点: 2026-12-25、2本目の候補より前。基点は main 4be6b5865c51e4da9712732defc1b66e1b08cb8e。

1,355対（公開678、非公開677）。1対は、1か所だけ違う安全な例と危険な例。どの関数にも長さ `size` と、`n` から始まる状態 `m` を持つloopがあり、`m` か、loopの結果 `k` を、`size - k`、`s[k]`、`subspan(s, 0, k)` のどれかで使う。

第11回の `loops-*`（904対）と `places-*`（960対）も、そのまま使う。

## 形の表（印は、第11回の集合に無かったもの）
| 軸 | 種類 |
| --- | --- |
| 置き場所 18 | そのまま、`if` の片腕、もう片腕、両腕、`match` の腕、貸出の中、ブロック、腕の中の束縛、2段の `if`、早い `return` の後、`None` の腕（新）、別のloopの後（新）、別のloopの前（新）、早い `return` の前（新）、呼出しの引数（新）、`struct` のfieldの初期化子（新）、局所へ書いて読み直す（新）、2回合流する腕（新） |
| 抜け方 12 | `break` 1つ、2つ、`match` の腕の `break`（新）、`continue` 2つ、3つ（新）、本体の中の `return`、計算した値の `break`（新）、`struct` を返す `break`（新）、本体の先頭での確認（新）、`break` の直前での確認（新）、2つの状態が入れ替わる（新）、添字を状態に写す（新） |
| 事実の出どころ 5 | `if`、早い `return`、`assert`、分岐ごとの確認の合流（新）、局所へ写した値 |
| 持ち主 3 | 引数の `span`、`subspan`、`HeapArray`（新） |
| 使う所 | 後だけ、本体の中と後 |

18 × 12 の216組のうち、211組がある。残りは、貸出の中から `return` する形で、言語が認めない。

## 誤りの種類と、それを見つける力
危険な側は、証明に要る確認を1つだけ飛ばすと受理してしまう形にした。**安全な側を受理するコンパイラが、その確認を外すと、危険な側も受理する。** 安全な側が断られる対は、証拠にならない。右の列は、前回の誤受理がある版 `a851b214` が安全な側を受理した対の数で、「確認を外した版を見つけられる対」の見積もり。確認を外したコンパイラを実際に作って流したものではない。

| 1か所の誤り | 対 | a851b214 が安全な側を受理 |
| --- | ---: | ---: |
| 後の条件が混ざる（asked later） | 413 | 269 |
| bound | 18 | 18 |
| break | 81 | 44 |
| break in the arm | 17 | 16 |
| 確認の後に値が変わる | 106 | 72 |
| check | 32 | 29 |
| computed break | 18 | 6 |
| continue | 123 | 77 |
| first break | 18 | 13 |
| first continue | 35 | 30 |
| first of continue | 18 | 0 |
| inner break | 14 | 12 |
| last break | 52 | 41 |
| 入口の確認が無い | 85 | 57 |
| 入口の片方だけ確認 | 71 | 52 |
| other break | 35 | 22 |
| other start | 18 | 0 |
| return | 30 | 30 |
| second continue | 31 | 29 |
| second of continue | 18 | 0 |
| start | 17 | 15 |
| 別の持ち主の長さ | 91 | 58 |
| third continue | 14 | 12 |

`two states that swap` の3種（other start、first of continue、second of continue）は、`a851b214` が安全な側を1つも受理しない。候補も断るなら、証拠にならない。

**実際に誤る版での確かめ:** `a851b214` は、1,355対のうち15件を誤受理する（どれも asked later、`main` を空にした数）。`measure5.py` では0件に見える。main 4be6b586 は、どちらの数え方でも0件。

## 流し方
- `../cycle11-loops-fields/measure5.py NEWLANGC shapes-public.jsonl OUT.tsv`（約90秒）と、**必ず** `../cycle11-loops-fields/uncalled.py NEWLANGC shapes-public.jsonl`（数秒）。
- `../cycle11-heap-array/mutate6.py NEWLANGC SEED N shapes-public.jsonl`: 受理された例を乱数で変える。
- `baseline-4be6b586-public.*`: mainの結果。安全な側が動くのは175対（公開89、非公開86）。

## 限界
乱数ではなく軸の組合せで、全部の組合せでもない。入れ子のloopは無い。評価器（`../cycle11-heap-array/judge5.py`）と生成器は同じ作者。

隠した分の束のSHA-256: `de36cede703e610e898ee4db4f570de5c9baeca4329b9c83d68d0f6dfd296a5b`

## 候補の後に足した道具（2026-12-25）
`loopfuzz.py SEED COUNT NEWLANGC [...]`: loopを含む関数の乱数。2つの `u8` の65,536通りを全部計算して真偽を決めるので、`judge5.py` と独立に答えが出る。定義だけを見る（呼出しなし）。seed 3 の15,000件で、`a851b214` の誤受理を2件見つける。候補 ba224ea3 の後に作ったので、固定した集合ではない。結果は `../cycle12-results/`。

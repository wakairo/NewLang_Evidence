# 段C（PR 2606）の数を出す組み立てと、測る道具（#2596、#2615、第21回）

## 数を出す組み立て

製品には入れない。差分を当てて組むと、終わりに `COUNTS …` を1行、標準エラーに出す。合否は変えない。

- `counts-stage-c.patch`：PR 2606 の `bcb2ce71` に当てる。
- `counts-main.patch`：main `8df83439` に当てる。要約に関わる数は0になる。

| 欄 | 意味 |
| --- | --- |
| `calls_told` | 要約で進んだ呼出し（捨てた試しの分も含む） |
| `calls_reused` | 覚えた答えで済ませた呼出し |
| `bodies_opened` | 呼出しのために本体を歩き始めた回数。同じ本体を2回見たら2。入口からの分も含む |
| `definition_checks` | 定義の検査を始めた回数 |
| `definitions` | 要約の段で見た定義 |
| `without_summaries` | そのうち、要約のある関数を1つも呼ばない物（要約を使う所が無い） |
| `by_summaries` | 要約だけで通った定義 |
| `back_limit` | 戻った理由：試しに使える量（3万）を超えた |
| `back_premise` | 同：呼出しの前提や効果を、要約の形では当てられない（`SUMMARY-…`） |
| `back_proof` | 同：要約の事実だけでは証明が届かない |
| `back_other` | 同：そのほか（本当の誤りを含む） |
| `discarded` | 広い探し方が要り、試しを全部捨てたプログラムなら1 |
| `specialized` | 特別な経路のくり返しがあり、要約を使わなかったプログラムなら1 |
| `wide` | 広い探し方で通った定義の回数 |

`definitions = without_summaries + by_summaries + back_*`。断る物があると、そこで止まるので、後の定義は数えない。
`discarded` が1の時、`by_summaries` の定義も今の検査で見直している。

## 道具

- `rat.py main,候補 ファイル…`：3回測った速い方の比。`cap.py`：試しに使える量を変えて測る（差分に環境変数を足した版が要る）。`try.py`：試しごとの仕事の量。
- `cmps.py 一覧 出力 main 候補`：合否、注意（順と重複を除く）、生成Cを比べる。一覧は絶対パス。

## `crowded/`：PR 2617 と合わせた所の確かめ

`321afcc1` に当てる差分。`CROWDJ=1` で、注意のための2度目の問いだけを、事実1つで「多すぎる」にする。`CROWDP=1` は、2つの問いが持った事実の数を出す。

- `without-the-fix.patch`：`judged.nl` を「メモリ不足」で断る。
- `with-the-fix.patch`：通り、注意は出ない。
- `counts-fb131b48.patch`：第21回の最後の候補 `fb131b48` に当てる。前と同じ名前の数は、同じ意味。足した数：
  - `by_summaries_wide`：`by_summaries` のうち、要約のまま広い探し方で決まった定義。
  - `entries_by_summaries`、`entries_by_summaries_after`：入口を要約で済ませた数。最初から要約の道で通った物と、本体の道が断った後に通った物。
  - `back_*` は、要約の普通の探し方が断った理由。広い探し方で決まった定義は入らない。`definitions` は、`without_summaries`、`by_summaries`、`back_*` の合計と同じ。
  - 10,981本の検査で、当てる前と後の終了コード、出力、診断が全部同じ。
- 段Cだけの数は、`counts-stage-c.patch` を、段Cがmainに入った版 `456acfdc` に当てて測る。`fb131b48` を `NEWLANG_SUMMARY_ENTRIES=never` で組んでも、段Cの数にはならない。広い探し方（PR 2623）と、断る判断を先に進める変更（PR 2619）が入っているため。

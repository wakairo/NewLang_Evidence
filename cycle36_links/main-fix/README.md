# main `5c39e197` の誤受理と、小さい直し（#2596、P）

`main-5c39e197.patch` は main `5c39e197` に当たる（3ファイル、33行）。

| ファイル | 何か | main | 直した版 |
|---|---|---|---|
| `bad-arm.nl` | 腕の中で `q.next` を `p` へ替え、腕の後で `q.next` の先へ書く。要約が `p` への書込みを言い落とす | 受理（実行すると範囲外を読む） | 断る |
| `refused-call.nl` | 同じ事を呼出しがする | 断る | 断る |
| `good-early-return.nl` | 来ない腕の中の早い `return` | 断る（P5-OPERAND-OBLIGATION） | 受理 |
| `good-no-c.nl` | 検査は通るのにCが出ない | V1-BACKEND-UNSUPPORTED | Cが出る |

原因: 受け取った `ptr` を腕の中でたどると、その根は腕と一緒に消える。腕の後でもう一度たどると新しい根ができ、
中身に「入口の値」の名前が付く。腕の中で替えた事は忘れている。直しは、替えた記録が有る `ptr` の先に名前を付けない事。

`../ways.py OLD NEW BARE SEED N`（環境変数 `ONE=1` で、悪い値を1つだけ残す）が、条件つきで書く関数を作り、
新しく受理した物を ASan で動かす。

`../again.py OLD NEW BARE SEED N` は、替えた後に同じ `ptr` をもう一度たどる形だけを作る。前のmainでは4,000本で9本以上の誤受理が出る。

入った所は PR 2699（commit 3つ、試験は `tests/p2596/shown.py`）。patch はその前の作業版。

# Solの4つの版の確かめ直し（失敗した `REOPEN` の後の規則）

規則は #2568 issuecomment-8278358481 で、試験の後に決まった。**前の採点とは別の表で、前の得点と判定は変えない。** 試験の文は、この規則を書いていなかった。

規則（次の試験セットの文に足す）：

> A failed REOPEN leaves the durable records as they were, and no visible state. The next COMMIT first recovers the durable content and applies the batch to it, as if REOPEN had succeeded. If that recovery fails, COMMIT fails too and changes nothing. RECEIPT of a durable id gives its original generation, also before such a recovery.

例は6つ（`repro.sh`、箱の中で bash で流す）。R0は対照、R3からR5は、失敗の後に操作を続ける例。

| 例 | 規則の答え | C 初版 | C 変更後 | Pank 初版 | Pank 変更後 |
| --- | --- | --- | --- | --- | --- |
| R0 `REOPEN` が成功（対照） | 引き継ぐ | 合う | 合う | 合う | 合う |
| R1 失敗した `REOPEN`、`ADD`、`COMMIT` | 保存済みの行も残る | **消える** | **消える** | **消える** | **消える** |
| R2 確定済みの番号の `RECEIPT` | 元の世代 | 合う | 合う | 合う | 合う |
| R3 `COMMIT` 自身の読取りも失敗 | `COMMIT` も失敗し、何も変えない | 合う | 合う | 合う | 合う |
| R3の続き：もう一度 `COMMIT` | 保存済みの行も残る | **消える** | **消える** | **消える** | **消える** |
| R4 失敗した `REOPEN` の後の `SNAPSHOT` | 新しい内容だけ（置換えなので） | 合う | 合う | 合う | 合う |
| R5 R1の後に `REOPEN` が成功 | 保存済みの行も残る | **戻らない** | **戻らない** | **戻らない** | **戻らない** |

R5のとおり、一度消えた行は、後で `REOPEN` が成功しても戻らない。4つの版で、答えは全部同じだった。

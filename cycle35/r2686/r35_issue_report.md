## 第35回 独立 Track R 判定

**RELEASE の合格線を満たしました。** 誤受理 0本、`--check` と C 生成の食い違い 0本、題1の正例24本で開始版からの悪化 0本です。

候補版は `0c034f17153df6db67f4aaa82728d7339e9bcda1`、題1の開始版は `755ffe8b74492e5d4f9afc084d890b9df144df9f` です。候補版は GCC 14.2.0 の frontend-only 構成で組み立てました。登録済みの両原本の SHA-256 を照合しました。§§10、10.2 の追記で期待結果が変わる題は0題です。

| 対象 | 正例の受理／拒否 | 負例の受理／拒否 | CHECK と C 生成の食い違い |
| --- | ---: | ---: | ---: |
| 題1・開始版 | 19／5 | 0／20 | 0／44本 |
| 題1・候補版 | 19／5 | 0／20 | 0／44本 |
| 題2・候補版 | 10／0 | 0／8 | 0／18本 |

- 題1のア・イで CHECK と C 生成の合否がそろったのは、両版とも正例 **9/12題**、負例 **10/10題**。正例は、両方受理して実行まで一致した8題、両方拒否した1題、合否が分かれた3題です。44本の個別の合否と診断、および観測できた実行結果は開始版から変わりませんでした。
- 題2の直接・関数分割の **2/2組** は、受理と実行結果が一致しました。後の周だけが誤りになる負例は **6/6本を拒否**。残りも **2/2本を拒否** しました。

### 正例の拒否

題1の5本は開始版と候補版で共通です。題2の正例拒否は0本です。

| 題・形 | 診断 |
| --- | --- |
| P01-b、P02-b、P03-b、P04-b | `unsupported[LOCAL-LOAN-PROFILE]` — requires a supported current lexical root or fixed field |
| P02-a | `precision[P3-UNKNOWN-PROVENANCE]` — safe operation needs proven pointer/ref provenance |

### 負例の拒否理由

題1は両版とも、意図した誤りを意味診断で拒否したもの17本、意図した前提を証明できず精度診断で拒否したもの2本、未対応で意図した誤りまで到達しなかったもの1本です。

| 題・形 | 診断 |
| --- | --- |
| N01-a | `P3-STALE-POINTER` — pointer/ref does not refer to a current live incarnation |
| N01-b | `unsupported[LOCAL-LOAN-PROFILE]` — requires a supported current lexical root or fixed field |
| N02-a/b | `P3-USE-AFTER-CONSUME` — use of consumed semantic binding |
| N03-a/b、N06-a/b | `P5-SCOPE-OBLIGATION` — non-Discardable local remains available at block exit |
| N04-a/b | `P4-ALLOCATION-MISMATCH` — Allocation and Storage have different BackingRegion identities |
| N05-a/b | `P3-TYPE-MISMATCH` — argument semantic type does not match selected parameter |
| N07-a/b | `precision[INTEGER-ARITHMETIC-PRECISION]` — the integer arithmetic precondition cannot be proved（除数が非ゼロと証明できない） |
| N08-a/b | `INTEGER-DIVISOR-ZERO` — the divisor must be nonzero |
| N09-a/b | `P3-REF-CONFLICT` — operation conflicts with a live reference capability |
| N10-a/b | `ALLOCATED-PATTERN` — allocation outcome requires unique None and consuming Some binding |

題2は、意図した誤りを意味診断で拒否したもの6本、意図した前提を証明できず精度診断で拒否したもの2本、未対応による拒否0本です。後の周だけが誤りになる6本のうち、意味診断4本・精度診断2本でした。

| 題 | 診断 |
| --- | --- |
| T2N01（後の周） | `precision[SPAN-ELEMENT-BOUNDS]` — element needs an index below the span length |
| T2N02（後の周） | `HEAP-ARRAY-IN-USE` — a span or an element ref of the heap array in this place is still in scope; end its scope before replacing the array |
| T2N03（後の周）、T2N07 | `P5-SCOPE-OBLIGATION` — non-Discardable local remains available at block exit |
| T2N04、T2N05（後の周）、T2N08 | `P3-USE-AFTER-CONSUME` — use of consumed semantic binding |
| T2N06（後の周） | `precision[INTEGER-ARITHMETIC-PRECISION]` — the integer arithmetic precondition cannot be proved（入替え後の除数が非ゼロと証明できない） |

### 実行結果

各実行構成で、戻り値、確保の試行回数、解放順と回数、終了時に残る確保を固定済みの期待結果と照合しました。通常、ASan、UBSan のいずれも、実行した全件で一致し、sanitizer 診断は0件でした。

| 対象 | 実行した正例 | 故障注入なし | 確保失敗を注入 | 各実行構成での一致 |
| --- | ---: | ---: | ---: | ---: |
| 題1・開始版 | 19本 | 38 | 56 | 94/94 |
| 題1・候補版 | 19本 | 38 | 56 | 94/94 |
| 題2・候補版 | 10本 | 20 | 46 | 66/66 |

題1の拒否された正例5本と、両題の負例はネイティブ実行の対象外です。

## Track / scope

Track: P
Issue: #2567
Canonical authority: main `e8790170`. 仕様の変更なし（16は言語の決まりではなく、置き場の大きさ）
Change summary and stop condition: `sum` の種類の上限を16から64に上げます。17種類以上の `sum` を持たないプログラムの合否、診断、Cの出力が1つでも変わったら止めます。

**第20回の追加の候補です（Cの指示、2026-12-28 15:23 JST）。17:00 JSTまでに揃わなければ第21回に回します。**

### 1. 先に、「来ない種類」の印を64ビットにする

検査は、合流した `sum` が「決してならない種類」を、1種類1ビットの印で持ちます。32ビットのまま上限だけを上げると、種類34の印が種類2の印と重なります。その時、合流で大きい値を持ってくる側が抜け、**あふれる足し算を誤って通します**。わざと重なるようにした版で確かめると、新しい試験の10組のうち6組を誤って通しました。

同じ32ビットの印は、PR 2602 の要約（ `src/function_summary_internal.h` の `absent` ）にもありました。mainと合わせた時に見つけ、同じく64ビットにしました。32ビットのままだと、要約は種類33以上について「来ない」と言えなくなります。合否には関わりません（要約は今、調べるための出力だけです）。

印の作り方は `nl_sem_variant_bit` の1か所に集め、上限が64を超えたら組み立てが止まるようにしました。

### 2. 置き場を、書いた種類の数だけにする

型の表は、どの型にも上限の数だけの名前と型の置き場を持ち、世界を写すたびに写していました。上限を64にするだけだと、`sum` を使わないプログラムでもメモリが約8%増えます。型ごとに、書いた種類の数だけを1つのかたまりで持つようにしました。値の「中身について分かること」の一覧も同じです。

| 例 | 前 | 印の幅と上限だけを変えた時 | このPR |
| --- | ---: | ---: | ---: |
| `book` （970行） | 742 MB | 810 MB | **733 MB** |
| `web` | 168 MB | 196 MB | **160 MB** |
| 検査値500行 | 139 MB | 145 MB | 141 MB |
| `return` 800個 | 355 MB | 378 MB | 358 MB |

（PR 2602 が入る前のmain `e92825db` で測りました。）

今のmain `e8790170` （数の関係の後）と、このPRの先頭:

| 例 | main | このPR |
| --- | ---: | ---: |
| `web` 、Cの生成 | 946 MB | **930 MB** |
| `book` 、検査／Cの生成 | 761／760 MB | 764／764 MB |
| `twice` 、Cの生成 | 567 MB | 557 MB |

3本とも、生成Cは同じです（版を表す行を除く）。

### 3. 上限を64にする

65種類は、前と同じ診断（ `P3-RESOURCE-LIMIT` 、「a sum has more than 64 variants」）で断ります。

## Historical design audit (§4.2)

- [x] I checked Design Decision Procedure and the Design-Intent Ledger, **or** this is a faithful implementation/mechanical change and N/A is justified below.
- [x] Relevant old proposals/prototypes/old Drafts were compared, **or** searched scope and evidence limitations are stated.
- [x] The decision is explicit (KEEP / INTENTIONALLY REPLACE / DEFER / N/A) with reasons.
- [x] Source compatibility and future no-foreclosure risks were assessed, **or** N/A is justified.
- [x] The Ledger is updated when necessary, **or** the reason no entry is needed is stated.

Historical design audit: N/A。言語の意味、構文、APIを変えません。`docs/P6_CLOSED_SUM_SOURCE_SLICE_CONTRACT.md` は16を「host budget」と書いており、その数だけを直しました。
Ledger IDs / earlier evidence: 該当なし
Decision and rationale: N/A
Compatibility / no-foreclosure: 前に通った物は全部通る。上限を後で64より上げるには、印を1語より大きくする必要がある（組み立てが止まって知らせる）
Ledger update: 不要。設計の判断が無いため
Known uncertainty: 下の「残ること」

## Validation / review

足した試験（ `tests/p2567/variants.py` 、約3秒、ASanで9秒）:

- 64種類のどれが来ても、Cの答えが合う（合流、くり返しで運ぶ、関数へ渡す）
- 種類1、2、33、34、64のそれぞれで、腕が無い、腕の足し算があふれうる、配列の解放を忘れる、2度解放する、を断る
- 32の幅で重なる組を含む10組で、合流した中身が大きいと断り、小さいと通す
- 配列を運ぶ `sum` で、どの種類でも確保と解放の数が合う
- 要約が言う「来ない種類」が正しい

| 確かめ | 結果 |
|---|---|
| 公開の23,641本を、今のmain（ `e8790170` ）と比べる | 合否、診断、Cの出力の差0 |
| リポジトリの `.nl` 2,996本 | 差0 |
| 同じ2,996本の `--audit-summaries` | 間違い0。印の幅のほかに差0 |
| ASan、UBSan（リポジトリの全 `.nl` と長い例） | 3,001本ずつで報告0 |
| 手元の全件のCTest | 1,458件。失敗は作業環境が原因の2件だけ（`p1544_native`、`p694_named_output`）
| Tの集合（ `sums.py` 、2〜65種類、6つの形） | 誤受理0、Cの答えの違い0、異常終了0 | |

残ること（未達）:

- 1つの入口とその呼出しの全部で値が4,096個までという既存の上限に、大きい `sum` は先に当たることがあります。Tの集合の良い例は、32種類で12本中12本、48種類で11本、64種類で8本が通りました。残りは、`sum` の中の `sum` と、配列を運ぶ腕が多い形で、`P3-RESOURCE-LIMIT` と案内して断ります。
- 64種類の `sum` を受け取る関数を何度も呼ぶと、呼出しごとに64本の腕を検査し直します。16回の呼出しで0.4秒と180 MB、32回で1.2秒と407 MB、64回で約6.5秒と976 MBでした（ほとんどは、種類の数ではなく呼出しの数の2乗の分です）。減らすのは、関数の要約（#2596）の仕事です。

Independent Coordination disposition: 
Known deferred follow-up: 呼出しごとの検査のやり直し（#2596）。使い回しの鍵が33種類目以降を見ることの試験（Fの `f2598/sum64-key.nl` 。このPRの版は正しく断る。先頭を動かさないため、次のPRで足す）

---
🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_014VLHC1Q5pArUogm9dbgNrP

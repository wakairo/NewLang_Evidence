## Track / scope

Track: P
Issue: #2567（第21回の3、線は #2615）
Canonical authority: main `8d58c902`（PR #2606、#2618、#2620 を含む）。仕様の変更なし
Change summary and stop condition: 関数の定義を検査する順だけを変えます。合否か診断が1つでも変わったら止めます。

### 何が遅かったか

数の証明が1度届かないと、呼び先の結果の使い回しを止めて、呼び先を全部、2回開き直していました。安い探し方（広い探し方。使い回しのまま、関係を多く探す）は、最後でした。第20回のL1の17行の関数は、最初の3回が断り、最後の1回が0.6秒で通します。間の2回が5〜6秒です（表は #2567 issuecomment-8151557196）。

### 直し（ `src/semantic_check.c` だけ）

1. **安い探し方を先に、小さい持ち分で試します。** 持ち分は、最初の検査の証明の仕事1に、事実32個を読む分です。使い切れば、問いの途中でも止まります。外れたら、覚えた答えを残さず、mainと同じ順と持ち分へ戻ります。測った中で見つかった証明は、仕事1に20個まででした。
2. **持ち主の誤りの後は、開き直しません。** 使った後の使用、片付け忘れ、腕の合流、くり返しの出口の4種類だけです。この4種類は、来ない腕の中でも今のmainが断るので、関係を知っても合否は変わりません。数の誤りなど、他は全部、今まで通り開き直します。
3. **道ごとの検査は、道が分かれる合流が1つも無ければ省きます。** 同じ検査をもう1度するだけだからです。

### 裁定の文との違い

裁定は「証明が頼る場所に、その呼出しが書くかで切る」でした。その形を先に作り、捨てました。呼び先が `bool` や種類を返し、それで道が決まる時に、今通る物を失います。公開の26,620本では差が0で、小さい例の総当たりで見つかりました。拾うように広げると、L01は今より遅くなりました。題材や名前では見分けていません。

## Historical design audit (§4.2)

- [x] I checked Design Decision Procedure and the Design-Intent Ledger, **or** this is a faithful implementation/mechanical change and N/A is justified below.
- [x] Relevant old proposals/prototypes/old Drafts were compared, **or** searched scope and evidence limitations are stated.
- [x] The decision is explicit (KEEP / INTENTIONALLY REPLACE / DEFER / N/A) with reasons.
- [x] Source compatibility and future no-foreclosure risks were assessed, **or** N/A is justified.
- [x] The Ledger is updated when necessary, **or** the reason no entry is needed is stated.

Historical design audit: N/A。言語の意味、構文、APIを変えず、検査の順だけを変えます。
Ledger IDs / earlier evidence: 該当なし
Decision and rationale: N/A
Compatibility / no-foreclosure: 受理も断る診断も変わらない
Ledger update: 不要。設計の判断が無いため
Known uncertainty: 下の「審査で見てほしい所」

## Validation / review

速さは main `8d58c902` と比べました。1本ずつ流した `--check` の秒で、合否と診断は全部同じです。

| 題材 | 前 | 後 | 最大メモリ（MB） |
| --- | ---: | ---: | --- |
| 第20回 L1（通る） | 20.5 | **14.2** | 1,355 → 1,350 |
| 第19回 L01（通る） | 23.3 | **17.1** | 745 → 739 |
| 第20回 B35（断る） | 19.4 | **7.7** | 1,317 → 1,212 |
| 第18回 B16（断る） | 6.1 | **2.9** | 1,035 → 428 |
| 第19回 N32（断る） | 11.3 | **5.1** | 314 → 293 |
| steps-500-2（通る） | 3.3 | **2.4** | 184 → 174 |
| Tの `limits.words(8, False, 'plain')`（断る） | 5.3 | **4.2** | 183 → 183 |
| 同じ `loop`（断る） | 5.1 | **3.3** | 247 → 246 |
| `mixed-250-1-middle`（断る。線の外） | 0.98 | 1.37 | 29 → 29 |

| 確かめ | 結果 |
| --- | --- |
| 公開の23,641本とリポジトリの例、合わせて26,620本（ `8d58c902` を取り込む前、main `3d03d2dd` と比較） | 合否と診断の差0 |
| 足した試験 `tests/p2567/order.py`（17組と1本） | 6組は、大きい呼び先の本体が要る物（結果が `bool`、数、種類、中身、引数）。開き直しを外した版で落ちる。6組は、呼出しが対象を書き換える物と書き換えない物（直に、欄の `ref`、別の `ref`、欄の入替え、丸ごとの入替え、さらに中の呼出し）。5組は、関係を知ると来ない腕の中に、確かな数の誤りがある物。`4f8f814a` では落ちる |
| Fの `deadarm.py`、6,000本（種を2つ） | 失う物0、診断の差0。`4f8f814a` は、3,000本で95本を失った |
| `tests/p2567/variants.py` に足した6種類 | #2607 で残した `sum64-key` の形。使い回しの鍵が、33種類目より後も見る |
| 全件CTest 1,462件（ `49933f51` 。 `8d58c902` を取り込む前） | 落ちたのは、作業環境のせいで前から落ちる2件（ `p1544_native` 、 `p694_named_output` ） |
| UBSan（最後の版）、ASan（ `d7780fd5` ） | リポジトリの例など3,004本と、 `order.py` 、 `variants.py` 、 `reuse.py` で、報告0。ASanの全件は、 `73cdf4f5` のCI（run 52346514551）が成功。最後の版では流していません |

審査で見てほしい所:

- **広い探し方の印が付く関数が増えます。** 前は2で通っていた関数が、先に広い探し方で通るためです。印は呼ぶ側の検査に効きます。26,620本では差がありませんが、上限の近くは確かめが足りません。
- 開き直さない4種類の選び方。来ない腕の中の例を、4種類、条件4つ、くり返しの内と外で試し、今のmainが全部断ることを確かめました。来ないと分かる仕組みが別にあれば、反例になります。

**訂正**: 前の版（ `4f8f814a` ）は、確かな誤りの後は種類を問わず開き直しませんでした。数の誤りではこれが誤りで、Fの審査が見つけました（issuecomment-8156768221）。「約1,800回のうち救われた物は0」という前の根拠は、公開の集合にこの形が無かっただけです。

目標（各10秒）には、L1とL01がまだ届きません。残りは、使い回しが関数をまたがない分で、入口も要約で済ませる版の仕事です。

Independent Coordination disposition: 
Known deferred follow-up: 上の、L1とL01の残り

---
🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_014VLHC1Q5pArUogm9dbgNrP

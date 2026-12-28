## Track / scope

Track: P
Issue: #2567（第21回の3、線は #2615）
Canonical authority: main `8df83439`。土台は段C（PR #2606）の先頭 `0cfbafd1`。仕様の変更なし
Change summary and stop condition: 関数の定義を検査する順だけを変えます。合否か診断が1つでも変わったら止めます。

**このPRの行き先は、段Cのbranchです。** 段Cと同じ関数を直すためです。段Cがmainに入った後に、行き先をmainへ替えてください。先にこのPRをmergeすると、段Cのbranchに入ります。

### 何が遅かったか

数の証明が1度届かないと、呼び先の結果の使い回しを止めて、呼び先を全部、2回開き直していました。安い探し方（広い探し方。使い回しのまま、関係を多く探す）は、最後でした。第20回のL1の17行の関数は、最初の3回が断り、最後の1回が0.6秒で通します。間の2回が5〜6秒です（表は #2567 issuecomment-8151557196）。

### 直し（ `src/semantic_check.c` だけ）

1. **安い探し方を先にします。** 全部を開き直すのは、それでもだめな時だけです。1つの関数の検査で試す事は減りません。
2. **持ち主の誤りなど、確かに誤りと分かった時は、開き直しません。** 使い回しが落とすのは、数どうしの関係だけだからです。道ごとに違うポインタの誤りは別で、今まで通り開き直します。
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

比べる相手は、土台の `0cfbafd1` です。1本ずつ流した `--check` の秒で、合否と診断は全部同じです。

| 題材 | 前 | 後 | 最大メモリ（MB） |
| --- | ---: | ---: | --- |
| 第20回 L1（通る） | 21.9 | **15.2** | 1,355 → 1,351 |
| 第19回 L01（通る） | 22.7 | **15.7** | 745 → 739 |
| 第20回 B35（断る） | 20.0 | **7.2** | 1,316 → 1,213 |
| 第18回 B16（断る） | 5.6 | **2.6** | 1,035 → 428 |
| 第19回 N32（断る） | 11.3 | **5.0** | 324 → 294 |
| steps-500-2（通る） | 3.2 | **2.4** | 185 → 174 |

| 確かめ | 結果 |
| --- | --- |
| 公開の23,641本とリポジトリの例、合わせて26,620本 | 合否と診断の差0 |
| 足した試験 `tests/p2567/order.py`（12組） | 6組は、大きい呼び先の本体が要る物（結果が `bool`、数、種類、中身、引数）。開き直しを外した版で落ちる。6組は、呼出しが対象を書き換える物と書き換えない物（直に、欄の `ref`、別の `ref`、欄の入替え、丸ごとの入替え、さらに中の呼出し） |
| `tests/p2567/variants.py` に足した6種類 | #2607 で残した `sum64-key` の形。使い回しの鍵が、33種類目より後も見る |
| 全件CTest 1,460件 | 落ちたのは、作業環境のせいで前から落ちる2件（ `p1544_native` 、 `p694_named_output` ） |
| ASan、UBSan | リポジトリの例など3,003本と、足した試験2つと `reuse.py` で、報告0。全件のCTestをASanで流すことはしていません |

審査で見てほしい所:

- **広い探し方の印が付く関数が増えます。** 前は2で通っていた関数が、先に広い探し方で通るためです。印は呼ぶ側の検査に効きます。26,620本では差がありませんが、上限の近くは確かめが足りません。
- 2の「使い回しが落とすのは、数どうしの関係だけ」。26,620本で、確かな誤りの後に開き直した約1,800回のうち、救われた物は0でした。

目標（各10秒）には、L1とL01がまだ届きません。残りは、使い回しが関数をまたがない分で、入口も要約で済ませる版の仕事です。

Independent Coordination disposition: 
Known deferred follow-up: 上の、L1とL01の残り

---
🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_014VLHC1Q5pArUogm9dbgNrP

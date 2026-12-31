# 第32回の関数要約と合流した所有者の事実

対象は `e32956140c001e4dcfa0234479d8ddaab4a70ba9` の既存実装。コンパイラの固定計測と、別プロセスへ保存する有限モデルの計測を以下に記す。比較試験の設計、試験環境、APIは扱わない。

## 一つの事実を使う境界

合流時の結果は、評価済みの選択、実際に通った辺、その辺が運んだ値を一緒に保持する。ペイロードなしの実タグはそれぞれ保持する。所有者がある辺では、実root、対応するAllocationと全範囲のBackingRegion、Domainと世代、完全なpayload、移転、他の生きた責務の終了を一組とする。独立な別責務は別の組に残す。失敗した確保に終了義務は生じない。成功しているのに所有者の対応が不明なら、同じ型や実アドレスから補わない。条件式の書き方はこの組の同一性に使わない。

候補の表現は、入力にある実元、正規producerによる新しい実元、空variantを区別した到達辺の結果。入力の元はformalと具体的なfield/variantの経路で指定し、実callでactualと世代に対応させる。新しい元は静的なallocation箇所の番号だけで済ませず、該当する呼出しで実際に成功したイベントの証拠と一緒に扱う。同じ箇所の反復で異なる値が生じる。部品を腕や別callにまたがって組み替えない。

| 使用箇所 | 保持・確認すること |
| --- | --- |
| 通常CHECKとC17 | 各到達辺で型、資源、貸出し、実終了を照合する。lexical IFの正常結果は共通の実値の置き場所へ移し、早いReturnとcontinueはそれぞれ別の出口にする。C17は動的に選択された値を運び、適格なproducerやcleanupを同じ順序と回数で一度ずつ実行する。 |
| 関数要約 | 実引数、別名、貸出し、値の版、効果の場所・種類・範囲、各退出の型・実タグ・元・責務とcallerのpost-stateを、チェック済みの関数から射影する。callerが観測できない判定に依存する時は、実到達辺の論理和、またはそのどの辺でも成り立つ事実を渡す。 |
| 外部の保証根拠・保証状態 | 義務・対象SHA・実元/世代・使用した証拠・依存先を結び、変更で失効した前提または証拠を区別できる。表現を読めるだけでは、輸出した事実を独立の検証器が確認済みとはしない。 |

まず現在の `custody_owner_outcome` は戻り値の所有元を入力の集合からだけ照合する。このためe7のように、古い元を終えて既存producerが構築した新しい元を返す形がそこで止まる。戻り値が入力のどれかである必要を、非入力のfreshという区別のない許可へ変えると、入力の終了、実新元の有効性、貸出しの非逃避が欠ける。各出口の証拠を追加したときだけ両者を扱える。通常の `FunctionSummary` もraw owner/link引数・返却を除き、`Relation` は比較範囲・結果のCopy・variant等であってこれらのwhole-owner証拠を保存しない。 [所有者退出の実装](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/src/semantic_check.c#L1915-L2000) · [既存要約](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/src/function_summary_internal.h#L1-L125)

## 保存量と検査時間

### 通常コンパイラの固定計測

GCC 14 Release frontend。公開ソースと固定版同梱のp2596回帰を使用。各時間は7起動の中央値、時間にはプロセス起動と全unitの検査を含む。保存量は、`--audit-summaries` に出力した対象定義JSONLの改行を含むバイト数で、独立に読み込める証書の大きさには数えない。対象呼出しの数は監査イベントの数で、同じ構文の別worldからの呼出しを含む。 [個票](observed/summary-audit.tsv) · [手順](summary_audit.py)

| 試料 | 対象定義の出力 | CHECK / 監査 | 対象呼出しの要約回答 |
| --- | ---: | ---: | ---: |
| 入れ子 `ptr` | 412 B | 53.5 / 113.1 ms | 0/184 |
| 2組の独立owner `ptr` | 412 B | 49.3 / 94.0 ms | 0/102 |
| 単一loop内 `ptr` | 587 B | 15.0 / 18.9 ms | 0/26 |
| 単一loop内 HeapArray | 453 B | 9.7 / 9.9 ms | 7/30 |
| HeapArray の外部C経由 | 606 B | 5.6 / 6.2 ms | 16/31 |

`ptr` のloop試料では通常CHECKは受理したがC17も、本体と比較する監査入口も `P13-JOIN-PRECISION` で拒否した。監査の比較は2件、全2件が不明。監査が拒否したこと自体は、仕様上の拒否に分類しない。HeapArrayで回答した7件は `step` のCopy結果の事実、外部C経由の16件は外部Cを包む普通の関数の回答。外部C関数自体の4イベントは要約対象にできない。定義の `answered` を所有元や外部C自体の独立証明へ読み替えない。HeapArrayの `delivery/exchange/mixed/transfer` は全65件比較中、要約単独回答0。既存本番コードは同一単位で集めた処理を使う。新しい本体なしの取込みは今回の成果に数えない。

### 有限モデルの計測

固定した4種の正常な資源・状態遷移について、直接手続の参照と、JSONを改めて読み込んだ2形式の結果を照合した。検査時間はPython 3.12.14、30反復の中央値で、JSONの再読込みと全入力の検査を含む。コンパイラに組み込んだ時の時間やメモリ減少は未測定。 [モデル](summary_model.py) · [全数値](measured-summary-model.tsv)

| 試料 | 状態数 | 状態表 → 条件付きの表現 | 再読込みと検査 | 参照との差 |
| --- | ---: | ---: | ---: | ---: |
| 8段の入れ子 | 256 | 10,242 → 321 B | 318.9 → 54.7 µs | 0 |
| 8条件の相互依存する所有者 | 256 | 9,473 → 256 B | 241.4 → 137.9 µs | 0 |
| 8周の局所終了と同一元の繰返し | 256 | 9,208 → 96 B | 274.1 → 200.4 µs | 0 |
| 外部writeの前後のguard | 4 | 125 → 148 B | 3.9 → 4.2 µs | 0 |

ループモデルは同じcopy幅で8周すべての組合せを調べた有限試料。任意の周回に用いるならentryと全continueで帰納的な不変条件を別途確認する。外部writeの前後を同じ旧版に置き換えた対照は4通り中2通りで誤った。同じ大きさの保存形式でもreadの版と外部効果が必要。小さい外部対照では状態表の方が小さく、語彙を一般化する前に実際の効果に対して割に合うかを見る。

## うまくいかない形と本番採用の条件

- 前後のwriteで値が変わり得る同じplaceに、同じguardの証拠を使い続けると誤る。合流した後に、実行されなかった別worldのownerや長さを差し込む場合も同じ。実際のreadが同じ評価済みCopy値であるか、現行versionであらためて証明する。
- 独立な並びを最適化する前に、二つの利用が同じ場所、元、Loan、Open slot、実値の版に関係しないことを証明する。順序を当てはめた形式では、異なる実引数が同じ元へ別名になり、片方がもう一方のguardの前提を変える時に効果を交換できない。alias・効果の証拠がない時は本体側で照合し、本文もなければ判定不能とする。
- §28.8が許す将来の本体非参照では、guardを表した条件、各成功/失敗の出力、途中効果、異常終了の可能性、輸入側の実引数との対応に足りる証拠を求める。相対名だけ残して古い世代の許可を再利用しない。未知の外部契約、所有者を循環で相互に交換する一般問題、要約の表現力を超える関係は、保留か、同じ版の本体で再照合する。

今回のデータからは、rawの条件付き取得・終了を要約だけで判定する本番経路を採用できる段階に達していない。実装の最小境界は、現在通常CHECKで成立済みの、非循環の具体的なchooser。実引数は適格な既存owner2つとCopy条件、作用は一つの選択と別元終了だけに限定する。各辺のpost-stateを通常判定と同じデータにする。body-onlyとsummary-onlyで同じ試料に対するaccept/refuse/unknownを固定し、特にbody拒否・summary受理0を確認する。次いで、producerのfresh origin、失敗側の実タグ、loop局所終了、実効果の分かる外部境界を一つずつ切り分ける。 [§28.8](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_v0_spec.md#L8375-L8406)

本体を渡さない通常入力の好例・悪例を比較する入口と、bodyのない型・証拠の取込みは今回の固定版にない。所要時間の低下や、本文を切り離した新規受理は本番の結果として報告しない。

## #2657の実装レビュー：二つの正常腕が別の既存ownerを返すIF

固定版の実装を読み、通常CHECKと生成Cの接点を次のように切り分けた。以下は実装案であり、コンパイラ変更を含まない。

| 既存処理 | 再利用できる境界 |
| --- | --- |
| `owner_choice_frame` | entryの複製上で選んだraw grantを移し、相手の `OneBacking` を前スロットで閉じた状態を比較する。live rootの `ptr`・Domainの端末操作には使えない。各腕で `custody_terminal_actual`、 `custody_incoming_owner` と非選択側の `custody_sum_ended/custody_resources_closed` を個別に確認する。 |
| `nl_sem_same_continuation` | entryにあるplace・Domain・BackingRegionを同一のIDとして比較する。まだ別のownerを持つ二つのworldは一致しない。比較専用cloneから、その腕の実結果が運ぶroot・Allocation・Domain・occurrenceの組だけを射影除去し、 `nl_raw_validate` と共通フレームの比較に使う。射影は実際のcleanupを意味しない。 |
| `nl_h_custody_normal_if_edge` | 公開済みHで、IFノード・腕の番号・元post-world・結果を正本と照合する。CHECK構築中に必要な意味上の証明は、公開前の別手順で記録する。 |
| `copy_call_selection` と `copy_call_emit_selection` | 計画側の既存パスは選んだ腕の `variant` とreplayを照合している。二枝の証拠を照合する分岐はここに置ける。生成側は既に条件を一度評価し、両正常腕の実値を同じ型付き `nl_if_value` に代入する。別のタグや合成アドレスの生成は要らない。 |

[端末の照合](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/src/semantic_check.c#L1724-L1833) · [前スロットのフレーム](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/src/semantic_check.c#L13761-L13803) · [同じ継続の比較](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/src/same_continuation.c#L391-L482) · [Hの正常辺の照合](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/src/h_origin_internal.c#L880-L905) · [C17の合流](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/src/c17_copy_call_internal.h#L5286-L5322)

最小形では、合流の結果を、同じ型の一つの不透明なnon-Copy値として発行する。保持するのは正本の選択位置と二つの `(腕、post-world、実結果)`。 `let` や全体移転でこの証拠を一度だけ渡す。共通フレームに偽のrootやAllocationを置かず、片腕の権限を他の腕に流用しない。既存の `payload_bounds` は同じ所有variantに二つの生きた元を持てない。古いポインタへの権限や、異なる腕から選んだptrとDomainの組も発行しない。

最初の消費者は `let k = if …; close(k)` のような正規の直接呼出しに絞る。両枝で正本のpost-worldと実結果を用い、同じcalleeの通常検査を走らせ、選択された元の端末をそれぞれ照合する。消費後もlive loan・arm固有の値や元が外へ残らず、周辺フレームが `nl_sem_same_continuation` で一致する時に限り二枝を閉じる。異なるCopy戻り値は既存の型・範囲の合流を適用する。C17が呼び出す実体は、両方の証拠に適合する一つの通常calleeであることを照合する。独立した次の選択は閉じた共通フレームから始まり、先に閉じた選択との直積が不要になる。ループでも同じ証拠は各周内に閉じ、後退辺へ運ぶのは合流済みフレームと適格なCopy値に限る。

この境界の判定に、IFと消費者の間で行われた任意の変更の証明はない。二つの旧post-worldを無条件に復元すると、書込み、借用、確保・他所有者の終端、条件に使ったplaceの版が失われる。透明な移転を越えて使うには、その変更を両枝へ対応づけ、別名、場所、値の版、効果の完全性を確認する。二つの未消費の選択が同時にliveで、その対応が互いに依存する場合もこの縮約は使えない。まず両腕で同じ助言回帰の実値・確保成否・終了順、次に連続して閉じる独立した複数選択を確かめる。異なる元を合流させる関数の本体なし要約や認めていない資源操作は、この限定案の採用範囲に含めない。

## #2660の実装レビュー：選択するヘルパーと端末を別の関数で呼ぶ場合

対象はDraft #2660の `08b1df483c20cba2f804e1a32edbb559fc9eb011` と公開 `d4_loop_choice_via_helper`、`s5_loop_helper_choice`。どちらも `ch(a,b,p) -> Cabinet` が選んだ実元を返し、その後に別の関数 `close_letter` が受け取る。裁定は変更しない。 [Draft #2660](https://github.com/wakairo/NewLang_Compiler/pull/2660) · [公開原本](https://github.com/wakairo/NewLang_Evidence/tree/acbe556e92a86a170172242c49b6c2cc7a7bcfcc/advisor-probes/compiler-e3295614)

- `custody_call_exits` のoutcome側は、正常tailを単一の `check->context / root.results[0]` として確認し、別worldの扱いは明示Return用。 `join_if_function_exits` から使う既存custody joinは一つの所有者と所有者なしの結果を扱う。同じ実tagに二つの異なる正常出口の実元を載せる能力はない。加えて、calleeの `source_if` は関数出口を処理する前に結果の証拠を必要とするため、出口だけの変更では届かない。 [正常tailとReturnの検査](https://github.com/wakairo/NewLang_Compiler/blob/08b1df483c20cba2f804e1a32edbb559fc9eb011/src/semantic_check.c#L2043-L2089) · [関数出口の処理](https://github.com/wakairo/NewLang_Compiler/blob/08b1df483c20cba2f804e1a32edbb559fc9eb011/src/semantic_check.c#L9865-L9929) · [既存custody join](https://github.com/wakairo/NewLang_Compiler/blob/08b1df483c20cba2f804e1a32edbb559fc9eb011/src/semantic_check.c#L15440-L15677)
- 限定した増分は、非循環の実際のcalleeの正本tail IFだけを対象に、**二つの正常callee出口をCHECKで別々に検証**する。各worldでcalleeのlocalの終了と `nl_sem_function_exit` に相当する貸出し・scopeの退出を確かめる。同じcallsiteと順序付きactual／formalを基準に、返す実packageを一つだけ移し、選ばなかった実元が終了したことを各出口で確かめる。空variantも実結果として運ぶ。正本の腕のコンテキストと、この出口処理を終えたコンテキストを区別する。
- `nl_h_custody_seal_result` は一つのPENDING BODY辺とcall viewと一つのpublished worldの封印。配下の腕の真正性は保持できるが、それだけで親callに関数の二つの正常結果を発行しない。calleeの正本BODYと各実出口を結ぶ別の証拠が要る。単一worldのsealや片方の結果を、二つの実元の証拠として流用しない。 [現行seal](https://github.com/wakairo/NewLang_Compiler/blob/08b1df483c20cba2f804e1a32edbb559fc9eb011/src/h_origin_internal.c#L395-L460)
- 呼出し側の最小境界は、間に効果を挟まない直後の `close_letter`。CHECKは各正常callee出口の実結果を実actualとして、端末の通常検査と全責務の終了を個別に照合し、消費後にだけ共通frameとCopy結果を合流させる。**生成CのABIは、`ch` 一回 → `ch` が返した同じ実値 → `close_letter` 一回**。条件、実引数、確保、終了の実行回数と順序を保つ。既存のローカル `TerminalConsumer` をchooserの本体へ押し込むとABIが変わる。現在のC17計画は一つの正本BODYと同一contextを要求するため、二つの検査証拠に適合する一つの実行本体を発行・検証する接点も追加が必要。 [C17の実呼出し照合](https://github.com/wakairo/NewLang_Compiler/blob/08b1df483c20cba2f804e1a32edbb559fc9eb011/src/c17_copy_call_internal.h#L1970-L2004)

実装上の境界を示した調査記録。関数を越える二腕の証拠を、このDraftで検証済みとしては数えない。

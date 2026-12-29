# 第24回 Track B · 到達しない計算の注意

基点 `a7d6f11abb83f458a0806242932b3217d4a47478`、tree `a8bbd7effde4d5082b8dd3b602319426a3ecf2b0`。固定ソースと公開済みのC／F／Tの測定に、Cが共有した追加の局所観測を照合した。Bによる候補実装、性能測定、追加の実行は未実施。 [限定RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8182516655) · [Cの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/3fae2475534dcecca09f530d23a491c05040edf6/cycle24/c-open-questions)

## `h1` で注意が消えた理由

- `j` は `0`、`n` は `1` で入り、初回の `break n` でループが終了する。`continue` の `j / a` は評価されない。評価する場合に必要な `a != 0` の根拠と、計算へ達しない根拠は別である。基点のCは原本CHECKと `export(c)` 追加版の通常C17生成で注意なし。厳格C17のGCC 14.2 O0/O2で `h1(0)` と `h1(5)` はともに `1`。旧 `b82b021c` には `UNENTERED-ARM` があった。 [仕様 §5.4](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/docs/reference/NewLang_v0_spec.md#L1284-L1296) · [仕様 §19.1](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/docs/reference/NewLang_v0_spec.md#L4945-L4949) · [Fの原本](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8161018146) · [CとFの版間照合](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8175148290)
- `h1` はループ引数が2個。1個の `stutter`、1個の `current`、0個の単一 `break` の形に該当せず、普通の `source_loop` で入口と退出を検査する。原本に呼出し先はない。通常の定義検査は `calls_made` の `CALLS_NONE` から `decide_definition` で本体を検査する。既定の要約経路に入っても、この定義が呼出し先の戻り要約を必要とするわけではない。 [形の選択](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_check.c#L16481-L16523) · [定義検査](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_check.c#L23380-L23465)
- `integer_binary` から `integer_interval_precondition` に入り、線形検査の除算の問いは `1 - divisor <= 0`。`linear_proved` は到達不能を使ったと判定したときに `NLIntegerPath.unentered` を呼ぶ。`note_unentered` は定義内だけで、矛盾を証明できる `IntegerGuardPath` の条件を記録する。計算自体のspanを受け取らない。#2612はガードを特定できない場合に直近の条件を指す処理を外し、その場合は記録せずに戻す。`h1` の旧版と現行の表示差を説明する変更点はここ。固定版でコールバックごとのトレースは採取していない。 [除算の問い](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/integer_guard.c#L4922-L4959) · [通知](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/integer_guard.c#L4814-L4837) · [条件の記録](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_check.c#L3532-L3574) · [#2612の差分](https://github.com/wakairo/NewLang_Compiler/pull/2612/files)
- 採用された定義試行のspanを `place_unentered` が入力ファイルへ戻し、CLIは採用した成功読みの注意だけを描画する。要約を集めるだけの試行では通知先を外し、採らなかった試行からは通知を戻す。Tの固定41,357本では合否・拒否・Cは同じで、13件の注意が消え、そのうち12件を正当な注意と確認した。Fは後の集合で、証明の強化で注意が不要になった39件と、到達不能に頼る `h1` を区別した。集合と時点が異なる。 [試行の保存](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_check.c#L23418-L23450) · [要約収集](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_check.c#L23523-L23552) · [CLI](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/main.c#L7514-L7522) · [Tの比較](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8145428847)
- Cの追加の局所観測では、 `/` は本文の3試行すべてで検査され、初期評価は毎回 `UNPROVEN`。値の `unentered` と右辺の短絡による早期受理はいずれも偽だった。`note_unentered` は初回の1回（`loop=1, found=NULL`）で、その後に本文を2回再試行した。見えた通知に位置を付けるだけでは捨てた試行の注意が漏れ得る。最終試行の区間・線形・除外のどの判定が受理を支えたかは未確定。 [本文の再試行](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_check.c#L16660-L16758)

## 最小の案

1. `integer_binary` が持つ `operator_span` を算術の既存の `NLIntegerPath.unentered` まで診断用の任意の値として渡す。`note_unentered` は今と同じガードを探し、帰属できれば既存の `UNENTERED-ARM`。ガードが見つからない場合、確定した到達不能通知と有効な演算位置の両方が揃えば、`/` の位置でその計算が評価されないため前提の証明が不要だったことを述べる。上限での打切り、到達性不明、演算位置なしの場合は記録しない。初単位は二項の通常算術に限定できる。 [演算位置](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_check.c#L5707-L5744) · [通知の型](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/integer_guard_internal.h#L192-L206)
2. 注意の種別と位置をキーにして、現行の定義単位の重複排除、別名の別worldでの共通化、座標の補正、採用した読みの描画に乗せる。通常ループでは入口の事実を弱めて本文を再試行するため、新しい計算位置の候補は破棄した本文と一緒に戻し、閉じた本文のものを使う。同一位置に到達する検査が残るときは、関数全体で到達しないとの文を出さない。1回の呼出しやC出力用のreplayで得た事実を定義の注意へ持ち上げない。32件の上限で新しい注意が既存の正しい条件の注意を押し出さない優先順位も要る。 [別worldでの共通化](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_check.c#L22827-L22840) · [通常ループの再試行](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_check.c#L16660-L16758) · [通知上限](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_internal.h#L203-L216)

この案は採用した試行に既存の到達不能通知が残る箇所に効く。`h1` の注意を復元できるかを決めるには、最後に採用した本文で `/` を訪問したかと、その判定の根拠を同じ試行に結び付ける。通常の計算・区間・除外で前提を証明した場合は静かに保つ。`nl_integer_unentered` または `logical_right_not_evaluated` で先に通った場合は、確定した到達不能の根拠を同じ保留通知に載せる余地がある。既存の線形通知が出る場合も同様。ブロックが先に終了して `/` を検査しなかった場合、前提の証明を省いたとは言わず、未評価の位置を示すかを別に裁定する。 [通常評価と算術判定](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_check.c#L5629-L5662) · [ブロック終了](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_check.c#L9054-L9066)

最終試行で既に得られた根拠を伝える範囲なら、追加の証明問合せは要らない。位置の受渡し、保存、再試行時の破棄、表示が変更点。別の診断コードを割り当てるか、二項算術の外（shift、数値変換、範囲）に広げるか、定義内の複数回の検査をどの単位でまとめるかはCの裁定待ち。未訪問のソースまで示す費用は別に見積もる。時間と注意の増減は候補ができてから、固定した同じ入力で測る。

### 通常の対照と受入れ

| 入力 | 対照で確認するもの |
| --- | --- |
| 公開 `h1` と `export(c)` 追加版 | CHECKとC17で、最終試行の到達不能による前提免除が確認できた場合だけ `/` の注意を1件。旧試行の通知と `j == 0` 条件への帰属は空。O0/O2の実値 `h1(0) = h1(5) = 1` と生成Cを基点と比較する。 |
| `tests/p2567/facts.py` の `arm`、`proved`、`empty` | 矛盾に頼る `arm` の条件の注意を維持。演算自体で証明できる場合と計算が無い場合は静かに通る。 |
| 同ファイルの `endless` | 外側条件は真になり得るので指さない。到達不能通知が確定した計算に限り `k - usize(9)` の位置を候補にする。 |
| 到達する除算で先に `a == 0` を処理する正常対照 | 分岐で除算の前提を示す経路には新しい注意が出ず、安全な引数で結果が一致することを、ループの別反復にも及ぶ形で確認する。 |

既存のFの未証明 `continue` 対照の先頭診断 `USIZE-DIVISION-NONZERO` を両入口で比較する。新候補の通知はまだ未測定。 [恒久対照](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/tests/p2567/facts.py#L94-L114) · [Fの両入口](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8175148290)

## #2628 · 通常ループ経路の代替が確認できた範囲

Cの通常経路を選ぶ測定は、固定16本（`p1123` の15本とS30）で12本のCHECK／C17／native成功と4本の先頭拒否が一致した。生成Cが変わる正例8本中6本は終了時の値を観測し、両経路・O0/O2の24実行で一致した。単一 `break` と一段中継の2本も両経路で通った。実験で変更したのはCLIの読みの選択。`may_specialize` は定義群の事前判定、`all->specialized` は通常の要約試行で特殊経路が実際に選ばれたときの取消しを守る。事前判定を抜けて後者の取消しが発動する通常対照は未確認。 [Cの実測](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8182441816) · [特殊経路の記録](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_check.c#L16481-L16509) · [事前判定と取消し](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/src/semantic_check.c#L23493-L23608)

退役の判断は、両方の守りを維持して、3つの経路ごとの対応入力、通常CHECKとC17の実発行、出口の所有権とframe、正常値と確保失敗時の後始末、拒否と出力保全、時間・メモリを独立に照合できたときに行う。取消しについては通常入口で観測できる対照か、適用範囲から到達可能性を説明できる根拠を記録する。今回の有限な機能一致からは退役を決められない。 [#2628の解消条件](https://github.com/wakairo/NewLang_Compiler/issues/2628)

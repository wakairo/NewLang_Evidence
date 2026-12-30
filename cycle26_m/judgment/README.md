# 第26回 M の裁定

基線は Compiler `569d7452c85284e4d437b567eda9417f9938abb8`、正本 blob `f0aef1cd96619c6018316813dfb664e0e3ec7f3d`。現在の Pank Minus 0.7、E1〜E7、公開済み追加を該当行ごとに区別した。以下の意味判断と、通常 CHECK、C17、native、意図的に本体を使えなくした試行の観測を分けた。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8206357284) · [CURRENT_SPEC](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference/CURRENT_SPEC.md) · [実測の固定資料](https://github.com/wakairo/NewLang_Evidence/tree/3d4b801bbbb5e1e46d486e55a5b5a5dc641ab279/cycle26_m/controls)

## 所有者を含む名義直和

**同じ規則で扱う。** 完成した各 variant の payload の型と配置を検査する。構築・引数・正常結果・消費 MATCH は実値の通常の全体移転を適用し、到達した辺の actual payload と元の権限を追う。各正常出口で、その世界に実在する責務を消費、移転又は返却する。借用を伴う §18.1c の更新では固定の保管先の一回の置換と実旧値の返却に、旧 occurrence の終了、貸出し、競合、権限の非逃避を照合する。独立定義には必要な条件を記録し、全実呼出しが各 actual を当てて照合する。非 Copy の値を将来使うという型の宣言だけでは実権限を発行しない。 [§§16.3.7、18.1a–e](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference/NewLang_v0_spec.md#L4541-L4606) · [§§26.1、26.12、26.26](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference/NewLang_v0_spec.md#L6546-L6578)

| 固定対照 | 版の裁定 | 固定基線での停止 |
| --- | --- | --- |
| **確保が失敗し得る producer** `09_open_function` | 版内。 §3.2a の実成功 grant だけから ordinary 完成 carrier を作り、貸出し終了後、正常 `Sealed` に運ぶ。 `Vacant` には新しい責務がない。二つの live origin を一つの結果へ選択する処理は無い。caller は `Sealed` の actual を §§18.1a、26.12 で取り出して処理する。 | `P8-SIGNATURE-PRECISION`。 |
| **受け取れない時に返す** `11_refused_gives_back`、`13_refused_by_value_flag` | 版内。claim は値で callee へ移る。拒否辺では、まだ終了も解放もしていない同じ package を `Refused` へ移す。受理辺では本体が消費し、`Done` の責務はなくなる。両辺で外側の正式束縛の availability は Consumed。 `13` の `Done(u8)` と `Refused(Claim)` はそれぞれ適格。両実 bool と元の確保失敗の対照を固定できる。 | `11` は署名、`13` は型宣言で停止。 |
| **包んで返す**、**別の Copy 引数を足す** | §26.1 の通常位置。 `Owner -> Holding` の constructor は同一具体型を再配置する transparent relay とも違う ordinary value-use。 `g3` の u8 引数・結果を §18.1a と §26.12 に重ねられる。 | 助言側 `d_wrap`、M `g3` は署名精度。 |
| **複数の payload 付き variant** `01_third_copy_variant`、`03_two_owner_variants` | 版内。各 variant の payload は一個。直和全体の payload-bearing variant 数を一個に絞る文は無い。 §26.28 は同じ payload 型でも occurrence が別であることを明示している。non-Discardable の payload がどれか一個あれば直和全体は non-Discardable で、`Broken(u8)` や `Vacant` が既知の時も静的責務は続く。 | `SUM-PAYLOAD-PROFILE`。 |
| **同じ普通の保管先から空で取る** `06_helper_take` | §18.1c＋E4 の役割内。唯一の対象を `Vacant` に一回置換し実旧値を返す。新しい owner を引数に受け取る必要は無く、実貸出しを閉じて旧値を処理する。 | `P8-SIGNATURE-PRECISION`。 |
| **同じ LifetimeDomain 型を二つの variant が持つ** `e2` | 実行されるのは確定 `Held(life)` の腕。 §26.9–12 の静的な腕・型・網羅性には `Spare` も含むが、実 storage と Domain は選ばれた payload だけに属する。空の実 Domain を §14.6 で一度終了する。既知と証明できない場合は各到達 variant の実 payload を条件付きに検査する。 | 非実行 `Spare` の引数位置で意味エラー `P3-DEAD-DOMAIN`。実際の死を示せない誤診断。 |
| **旧98行の §18.1c 正例** | `put` が返した `No` と、更新先の `Held` は別の実値。旧値の非実行 `Held` の分解は §§16.1、26.10–12 で型検査でき、存在しない payload の実 package を要求しない。更新後に実在する `Own` は通常どおり分解・終了する。 | 旧値の腕の分解で `P5-AGGREGATE-VALUE-UNSUPPORTED`。旧98行の修復に残す。 |

[正負と診断](https://github.com/wakairo/NewLang_Evidence/blob/3d4b801bbbb5e1e46d486e55a5b5a5dc641ab279/cycle26_m/controls/observed/checks.json) · [fixed e2](https://github.com/wakairo/NewLang_Evidence/blob/670e20b610de4e2890e234fa75a28b5d4037e07c/advisor-probes/compiler-569d7452/controls/e2.nl) · [§26.28](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference/NewLang_v0_spec.md#L7314-L7325)

§26.1 の「別の閉じた profile にあるより広いリレー」を踏まえ、既にある issuer と普通の名義直和の組合せを採る。別 origin の live owner を任意の MATCH／loop から返したり、終端後の責務を復活させたり、保管先 helper の一回の更新を任意の副作用／貸出しへ広げたりする根拠はない。 §18.1e はその有限な既選択位置で適用する。 §26.29 は選択済みの `Option`／`Result` を各適用規則へ戻し、§16.3.7 の `Option` への参照先 §26.26a は HeapArray 系を選ぶ。したがって `Option<Claim>` の対照から今回の named-sum の適合条件は広げない。 §18.1c は ordinary local の全体 write loan を選び、非 Copy 直和への一般の ref formal を導入しない。 [§§18.1c–e](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference/NewLang_v0_spec.md#L4558-L4606) · [§§26.26a、26.29](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference/NewLang_v0_spec.md#L7244-L7330)

この範囲では狭める errata の必要を示す証拠は出ていない。コストで変更を裁定するなら、最初の失敗辺、伝播できない実元／効果、必要工数、既に使える `letter_case` への影響を示す。恒久的に fallible producer を外す場合は caller に確保の本体を露出させ、返却側を外す場合は失敗後の責務を関数境界で表せなくする。それぞれ利用側と既存の §26.1 に影響するため別の裁定が要る。

## §34 と19定義の行き先

§28.7 は同じ意味的コンパイル単位の source／本体を利用できると明記する。 §34.8 の非循環部分が要求するのは、選択された有限の操作と効果を実引数・現在値・正常 post-state に適用できること。利用可能なソースを使う compilation で下限を満たせる。循環の選択範囲は、実型と保守的な結果・write・別名条件で成立する場合の §34.8 A17 のまま。明示した型の例外を一般の再帰解析へ広げない。 §28.9 の将来の包装形で同じ意味の判定を維持する責務も残る。 [§§28.7–9](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference/NewLang_v0_spec.md#L8343-L8422) · [§34.8](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference/NewLang_v0_spec.md#L8952-L8957)

**§34.8 に明文化する文（Cの採用案と整合）。**

> 非循環で既知の Pank の直接呼出しについては、同じ意味的コンパイル単位で本体が利用可能な通常のコンパイルを適合判定の対象とし、その本体又は同じ判定に十分な情報を用いて下限を満たしてよい。

置き場所は §34.8 の表の直後と errata の対応行。表の実行・検査・適格性に変更は生じない旨を記録できる。選択済みの source、各定義の独立検査、全 actual の照合、確認できなければ拒否する安全条件に影響しない。公開契約文法、別コンパイル、要約の逐語的形式は別の判断。要約だけで全例を使えることを版の要求にする選択は、現行 §28.7 と別の証拠供給、表現・検査、費用の条件を要するためこの明文化には含めない。

| 19定義の要点 | 件数 | 完成判定と別の作業 |
| --- | ---: | --- |
| G07/V07 の `reserve_saved/reserve_lines/reserve_text/count_matches/replace_all` | 10 | §§34.7–8 の既選択。元の両版は通常検査済み。定数 `largest_text` を一般の不変条件なしで伝えられる要約は改善候補。 |
| L3 `compile/parse_primary/parse_product/parse_sum` | 4 | A17 の結果・write・重なりを保守的に許す狭い循環。元の通常入口は成功。再帰の具体的な結果の導出、通常入口で使った証明経路の自動識別、測定器との一致は別の照合対象。 |
| S24 `decode/encode/main` | 3 | §§25.6–7、25.11、34.8 の実 byte span と受渡し・固定長条件。元の通常入口は成功。要約採集では mode、scope、実範囲と Change を扱う候補。 |
| C01 `go_byte` | 1 | §§31.1–2、34.6/8 の ordinary Pank 中継と C の不透明結果。元の通常入口は成功。値型と実 call の回数・順を維持する要約の対象。 |
| S20 `linked_pair` | 1 | §§3.2a、10.1、18.1a、34.3–5 の実 checked ref と固定 field。元の通常入口は成功。任意リンクの推定を加えず、実 origin と失効を追える限りの要約対象。 |

19定義は通常 CHECK で「仕様が要求し、実装済み」。同じ元の6入力を固定基線で再実行して6/6を確認した。19の本体遮断時の未完結は要約の精度・実用性欄に保存する。公表された本体なし計数は411/421、残りは30観測／24定義。旧40との照合で16減った行はすべて `HeapArray` 値渡しのB群で、残りは19必須、3自動、1作者、1本体。入力版別の10件を数え、L3/G12の同じ定義の再記録6件は除いた。この19件について C17/native は再測定していない。 [19件の個票](lower-bound-19.tsv) · [助言側の残り](advisor-needs-body.txt) · [前回の分類](https://github.com/wakairo/NewLang_Evidence/blob/f433519809f2aeaf5e3044ab77cc46a537c64c4e/cycle25_m/classification/classified-definitions.tsv) · [通常の診断ログ](https://github.com/wakairo/NewLang_Evidence/blob/3d4b801bbbb5e1e46d486e55a5b5a5dc641ab279/cycle26_m/controls/observed/checks.json)

## 位置の入替えと終了判定

`continue(b,a,...)` は普通の型・availability・scope・責務の保存を満たせば §27.5–6 の source 形として合法。可用性と元の責務を持ち回り、必要な位置と origin の循環相関が証明できない場合、§34.9 は精度拒否を許す。状態が未知でも各辺で一つずつ終えられる狭い置換は追加解析の余地がある。任意の位置相関を既定の下限にする根拠はない。HeapArray の loop parameter と nested-loop production は別の Deferred 行。 [§§27.5–6](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference/NewLang_v0_spec.md#L7652-L7936) · [§34.9](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference/NewLang_v0_spec.md#L8958-L8962)

- **ptr の実 owner 二つ。** 物理位置を固定し、Copy flag で読書きの役割を選ぶ。実 root に各 mode で再貸出し、反復内で閉じ、元の Grant をそれぞれ終了する対照を通常 CHECK／C17／native で確認。GCC strict O0/O2で、通常の目印8と第1・第2確保失敗を含む6件。 [ソース](https://github.com/wakairo/NewLang_Evidence/blob/3d4b801bbbb5e1e46d486e55a5b5a5dc641ab279/cycle26_m/controls/cases/ptr_roles.pank)
- **HeapArray。** 位置を固定する旗方式に加え、外置きの field と予備の配列の実 `replace` で書ける。公開c2は第3〜5の予備の確保が失敗する時も末尾の奇数回交換を仮定する。公開実行にはこれらの失敗が無かった。改良対照は成功した時だけ旗を変え、元の2回と予備の3回の失敗をそれぞれ一つ注入した。通常と計12実行が成功し、予備失敗時の4確保・4解放も一致した。 [元のc2](https://github.com/wakairo/NewLang_Evidence/blob/670e20b610de4e2890e234fa75a28b5d4037e07c/advisor-probes/compiler-569d7452/swaps/c2.nl) · [改良対照](https://github.com/wakairo/NewLang_Evidence/blob/3d4b801bbbb5e1e46d486e55a5b5a5dc641ab279/cycle26_m/controls/cases/heap_spare_guarded.pank) · [18実行](https://github.com/wakairo/NewLang_Evidence/blob/3d4b801bbbb5e1e46d486e55a5b5a5dc641ab279/cycle26_m/controls/observed/native.json)
- **§5.3 の補足。** M が追加したもう一つの拒否は unary 自体を合法な m8 にした上で、u8 仮引数との型不一致を確認した。対応する m8 仮引数と元の良例は strict C17 O2で255。元のu8単項minusは構文の記録に残す。 [4ソースと実測](https://github.com/wakairo/NewLang_Evidence/tree/3d4b801bbbb5e1e46d486e55a5b5a5dc641ab279/cycle26_m/controls/modular) · [診断個票](https://github.com/wakairo/NewLang_Evidence/blob/3d4b801bbbb5e1e46d486e55a5b5a5dc641ab279/cycle26_m/controls/observed/checks.json)

完成条件の表では、普通の source で書ける owner sum の追加形と旧正例は修復対象、上の位置循環は許容される精度拒否として利用経路付き、HeapArray loop 引数などは Deferred に置く。19定義は通常の適合欄に置き、無本体試行に関する方針は明文化行として扱う。公開採用候補は実物二本に通常成功／確保失敗／返却を含めて検証し、保証根拠が不足する場合は実測又は独立審査を待つ。 [完成判定の設計](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/NewLang_v0_Completion_Design.md)

## 設計履歴と復元

DI-011 の独立定義＋全実引数、DI-013 の以前の限定保管、DI-036/038/039 の whole transport・各 concrete variant・実元に基づく保管、DI-044 の locator と旧値を返す replace、DI-049 の span、DI-057 の C の作用、DI-058–059 の実 owner と入替え、DI-062 の循環解析を KEEP。名義の variant・field・関数の形で実責務を発行する既定規則を今回の裁定から作らない。負担を理由に将来狭める場合は規範変更の手順と利用者への波及を評価する。 [Compass](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/NewLang_Project_Compass.md) · [開発運用方針](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/NewLang_Project_Development_Process.md) · [設計台帳](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/NewLang_Design_Intent_Ledger.md) · [設計判断手順](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/NewLang_Design_Decision_Procedure.md)

[archive-inputs.tsv](archive-inputs.tsv) の6本を固定 commit の `remote_path` から取得し、`blob` と `sha256` を照合して、固定対照フォルダーの `local_path_under_controls` に置く。対照フォルダーの `observe.py` は所有者直和の拒否、19件を含む通常入口、位置代替と§5.3の新旧を検査する。 `replay_native.py` は生成Cから位置代替の18件を照合する。19行と助言計数の照合には [reconcile.py](reconcile.py) を使う。 [固定対照・復元](https://github.com/wakairo/NewLang_Evidence/tree/3d4b801bbbb5e1e46d486e55a5b5a5dc641ab279/cycle26_m/controls)

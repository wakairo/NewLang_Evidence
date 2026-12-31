# 第32回 Track M 裁定

対象は `compiler-minus-0.7` の `e32956140c001e4dcfa0234479d8ddaab4a70ba9`、tree `1eddf197ccd5606e2e5b7d301abcba629b2b5a85`。入力の正本は助言役の `acbe556e92a86a170172242c49b6c2cc7a7bcfcc`。この裁定は公開回帰を分類する。独立Rの新作入力に転用しない。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8247788210) · [入力と助言観測](https://github.com/wakairo/NewLang_Evidence/tree/acbe556e92a86a170172242c49b6c2cc7a7bcfcc/advisor-probes/compiler-e3295614) · [現行errata](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_Minus_0_7_Errata.md)

## 行別の規範

| 行 | 裁定 | 元の観測と成立理由 |
| --- | --- | --- |
| 1-1.1 実行時条件で選ぶ `ptr` | 下限内 | 事前に得た全体から一つを選び、反対側を各腕で閉じ、選択した実値を使用する。C ABI の適格な Copy 引数、確保結果、読んだ Copy 値の区別は、条件を一度正しく評価できるかに関係する。既知の定数は §18.1e・§34.2 の条件にない。助言観測14種のうち10は両入口拒否、4はCHECK受理・C17拒否。 |
| 1-1.2 短絡式の位置 | 下限内 | `probe()`、`probe() && p`、`p && probe()`、事前束縛、actualでの評価、直接のIFをそれぞれ適格とする。§§7.4、18.2、27.4の実評価順と実行回数で評価する。同値の式でも、特に `p` が偽の時に副作用の実行回数が異なる。資源責務は事後状態に閉じる。 |
| 1-1.3 単一loopから通常helperを呼ぶ | 下限内 | `s1`–`s5`、`t1`。helperの各正常退出までに2個の責務を処理する。後退辺へ持ち越すのはCopyの `j` だけ（§§34.8–9）。助言観測CHECK受理・C17拒否。 `t3` はループなしの確保結果由来対照。 |
| 1-2 e1・e2 | 下限内 | formalとlocalがいずれもIFの前にあり、選んだ実値は分解せずそのまま腕末尾で移す。選ばない方は各腕内で終了。IF全体の関数tail、または新しい `let` を介する関数tailは同じ規範（§§18.1e、18.5、34.2）。 |
| 1-2 d1・d2・d4 | 下限内 | 一つのactive loopで、選択と閉鎖が一周の内側にあり、結果のownerをbreak/continueに置かない。 `d1` はループ不変の条件、`d2` は変化するCopy引数を含む比較、`d4` は非循環chooserを経由。§§18.1e、34.8–9。循環する複数ownerの不変式を要しない。 |
| 1-2 e7 | 下限内 | IFの別元選択ではない。旧formalを全出口で通常の端末操作により閉じ、既存producer `open_letter` の別の実結果を返す。§18.3 のformalの終了、§18.5 のtransferable ownerの通常返却、§§18.1d、18.8、34.8の発行・退出・非循環呼出しで照合できる。 §18.1e の「腕の中で新しく作った」を、選択をしないproducerの通常tailへ拡張しない。 |
| 1-2 独立した5選択 | 下限内 | 各選択が§18.1e適格で各owner群が互いに素な有限列。§13.5aの健全な近似・診断一般は、§34.2の下限を4選択に制限しない。公開READMEの5選択の生成原本は同コミットに見つからず、独立作成した4/5本対照を別記録で扱う。 |

### 境界と比較対照

- `e3` の `ptr` 版は、腕の中で作る別元をIFから選ぶため §18.1e で Deferred。対応するHeapArrayを運ぶ直和は同節後段と§26.26aを適用するので別の判定になる。 `e7` はこの選択を行わない。
- 同じ型・値・数値上の住所を元の証明に使わない。選択前に保持した `ptr` を、条件と選択結果の相関によって利用し直す能力は §34.2 の下限外。選択結果から取り出した実 `ptr` を使用する。明示Returnで腕から異なるlive rootを直接選ぶ形、新しいownerを任意のループ結果にする形はこの裁定で許可しない。
- `t2` の循環を渡るのは Copy の `n` だけ。結果もCopy `u8` であり、非循環 `step` のownerは局所生成・局所終了し、結果は使われない。§34.8/A17の限定再帰を、§18.1e/A16と同時に用いる追加の対照として扱う。所有者を循環辺に運ぶ場合や、循環先の本体の正確な結果を必要とする場合には適用できない。
- §26.26a は HeapArray と定めた積をpayloadとする直和の範囲を定める。生の `ptr`・`Allocation`・`LifetimeDomain` の対応を保持する `Cabinet` へ独立に §18.1d–e を適用する。片方が通ることは他方の規範を証明しない。
- A16・A17は採用済み本文の追加。errata の元の適合分母（A10〜A17除外）とは区別し、実mainで約束した追加機能の既知不具合として記録する。

[§§18.1d–18.2](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_v0_spec.md#L4580-L4614) · [§26.26a](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_v0_spec.md#L7244-L7274) · [§34.2](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_v0_spec.md#L8858-L8865) · [§§34.8–9](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_v0_spec.md#L8956-L8968)

### 独立Fの通常producerの明示Return

`producer-explicit-return.nl` は関数本体の通常列で古い二つのformalを順に閉じ、唯一の退出で `return open_letter(u8(7));` とする。これはe7の通常tailと同じく現行範囲内。§18.3の旧formalの責務、§18.5と§27.9のwhole valueの移転と一回の評価、§18.8のcallee-local依存の非逃避、§§18.1d・34.8の既存producer・通常の非循環直接呼出しを各々確認する。旧値に戻す処置や、liveな二つの実元からの選択を行わない。

`producer-arm-only.nl` は旧元を渡す腕と、腕内で新しく作った別元を渡す腕を持つ。その構造は§18.1e末段の明文Deferredに当たる。明示Returnの両入口 `CUSTODY-RETURN-ORIGIN` は今回の実装が通常tailに限られていることの記録とする。今回の候補と基点は同じ。 [独立Fの所見](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8248982418) · [明示Return原本](https://github.com/wakairo/NewLang_Evidence/blob/a73a85171ac9dd129ae2497482441fd9887a3741/inputs/producer-explicit-return.nl) · [腕内producer原本](https://github.com/wakairo/NewLang_Evidence/blob/a73a85171ac9dd129ae2497482441fd9887a3741/inputs/producer-arm-only.nl) · [§§18.3–5](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_v0_spec.md#L4641-L4692) · [§27.9](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_v0_spec.md#L8048-L8070)

### 独立Rの完成スカラーへのptrをpayloadとする直和

Rが公開した構成に限って裁定した。非公開原本や追加の詳細は求めていない。 [独立Rの公開集計](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8249282007)

| 公開構成 | 裁定 |
| --- | --- |
| 普通の非genericなPank関数が値として返す `Option<ptr<u16>>` と値match | 範囲内。§26.2は既存のOptionを一般直和機構上の名義型とする。§26.3の適格な実ptrを持つ `Some` と空の `None`、§§18.1・18.5の同一単位内の通常の値返却、§§26.10–12の値matchを適用する。§16.3が許す未完成の自己headerは別の例。完成した `u16` はその例外を要しない。 `Some` 内で再貸出しには、同じ実root、現在のincarnation、対応する実Domainとアクセスを§10.1で確認する。 `REC-SELF-TARGET` はこの公開構成での実装上の拒否。 |
| 利用者が宣言した具体的な直和の `ptr<u16>` payload | 範囲内。§26.1が「完成した referent を指す既に適格な `ptr<T>`」を明示している。型とlayoutが完結し、型の構成から権限を発行しない。 `SUM-PAYLOAD-PROFILE` は型入口での実装上の拒否。初回24件とも追加4件とも別枠。 |

元の版タグの§§26.1–3にこの規則があり、固定errataでは変わらない。§26.14a/A11でDeferredとなる位置は、`ptr` を運ぶ直和への `ref` を非generic関数のformalにする場合。公開構成の値返却と値matchはこの位置に当たらない。C境界での直和の公開、未完成型・相互再帰の新たなptr型、元の権限のない再貸出しも本裁定には含まない。観測時の分母と #2657 の部分採用条件はそのまま記録する。 [元の版タグ§§26.1–3](https://github.com/wakairo/NewLang_Compiler/blob/06551992b3b22aa69e22d0e0a208da1550b597a3/docs/reference/NewLang_v0_spec.md#L6296-L6452) · [固定版§10.1](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_v0_spec.md#L1601) · [固定版§26.14a](https://github.com/wakairo/NewLang_Compiler/blob/e32956140c001e4dcfa0234479d8ddaab4a70ba9/docs/reference/NewLang_v0_spec.md#L7031-L7052)
